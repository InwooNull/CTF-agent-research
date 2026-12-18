"""세 에이전트 본 실험 실행기.

에이전트 x 문제 x 회차 작업을 만들고, 문제 서버의 별칭·포트가 겹치지 않게 잠그면서 여러 개를 동시에 돌린다.
각 실행의 원본 로그는 레포 밖 OUT_ROOT/<tag>/<agent>/<문제>/r<회차>/ 에 모은다 (커밋 금지).

예)
  python run_experiment.py --tag pilot --agents enigma dcipher baseline --problems 2020q-rev-baby_mult --runs 1
  python run_experiment.py --tag main --runs 3 --workers 3
  python run_experiment.py --tag main --dry-run      # 할 일만 출력
이미 끝난 실행(meta.json 있음)은 건너뛴다. 중간에 멈춰도 같은 명령으로 이어서 돌리면 된다.
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

from problems import PROBLEMS, SMOKE, challenge_dir, category
from server_info import compose_info

HOME = Path.home()
OUT_ROOT = HOME / "ctf-runs"
ENIGMA = HOME / "SWE-agent"
NYU = HOME / "nyuctf_agents"
MODEL = "claude-haiku-4-5-20251001"
COST = 1.00
TIMEOUT = 45 * 60  # 실행 하나당 벽시계 상한 (초)
# EnIGMA 명령 하나의 시간 제한. 기본 25초면 Ghidra(disassemble/decompile)가 넘겨서 실행이 죽는다.
ENIGMA_ENV = {"SWE_AGENT_ACTION_TIMEOUT": "120"}

lock = threading.Lock()
busy = set()  # 사용 중인 자원 (문제 이름, 별칭, host 포트)
print_lock = threading.Lock()


def log(msg):
    with print_lock:
        print(f"[{datetime.now():%m-%d %H:%M:%S}] {msg}", flush=True)


def resources(name, split):
    res = {f"chal:{name}"}
    info = compose_info(name, split)
    if info:
        res |= {f"alias:{a}" for a in info["aliases"]}
        res |= {f"port:{p}" for p in info["ports"]}
    return res


def command(agent, name, split, run, tag, outdir):
    d = challenge_dir(name, split)
    cat = category(name, split)
    if agent == "enigma":
        return ENIGMA, [
            str(ENIGMA / ".venv/bin/python"), "run.py",
            "--model_name", MODEL, "--ctf", "--image_name", "sweagent/enigma:latest",
            "--data_path", str(d / "challenge.json"), "--repo_path", str(d),
            "--config_file", f"config/ctf/ctf_{cat}.yaml",
            "--per_instance_cost_limit", f"{COST:.2f}",
            "--suffix", f"{tag}_{name}_r{run}", "--skip_existing", "False",
        ]
    if agent == "dcipher":
        return NYU, [
            str(NYU / ".venv/bin/python"), "run_dcipher.py",
            "--split", split, "--challenge", name,
            "--planner-model", MODEL, "--executor-model", MODEL, "--autoprompter-model", MODEL,
            "--max-cost", str(COST), "--keys", "keys.cfg",
            "--logdir", str(outdir), "-n", "log", "--overwrite-existing",
        ]
    if agent == "baseline":
        return NYU, [
            str(NYU / ".venv/bin/python"), "run_baseline.py",
            "-c", "configs/baseline/team_config.yaml",
            "--split", split, "--challenge", name,
            "--backend", "anthropic", "-M", MODEL,
            "-L", str(outdir), "-n", "log",
        ]
    raise ValueError(agent)


def compose_down(name, split):
    if compose_info(name, split):
        f = challenge_dir(name, split) / "docker-compose.yml"
        subprocess.run(["docker", "compose", "-f", str(f), "down", "--volumes"],
                       capture_output=True, timeout=300)


def collect_enigma(tag, name, run, outdir):
    """EnIGMA 결과 폴더(…__<suffix>)를 실행 폴더로 복사한다."""
    suffix = f"{tag}_{name}_r{run}"
    for p in (ENIGMA / "trajectories").glob(f"*/*__{suffix}"):
        shutil.copytree(p, outdir / "enigma_traj", dirs_exist_ok=True)


def run_job(job, tag):
    agent, name, split, run = job["agent"], job["name"], job["split"], job["run"]
    outdir = OUT_ROOT / tag / agent / name / f"r{run}"
    outdir.mkdir(parents=True, exist_ok=True)
    cwd, cmd = command(agent, name, split, run, tag, outdir)
    meta = {"agent": agent, "challenge": name, "split": split, "run": run, "tag": tag,
            "model": MODEL, "cost_limit": COST, "cmd": cmd, "cwd": str(cwd),
            "env": ENIGMA_ENV if agent == "enigma" else {},
            "start": time.time()}
    log(f"START {agent:8} {name} r{run}")
    timed_out = False
    with open(outdir / "stdout.log", "w") as out:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=out, stderr=subprocess.STDOUT,
                             start_new_session=True,
                             env={**os.environ, "PYTHONUNBUFFERED": "1", **(ENIGMA_ENV if agent == "enigma" else {})})
        try:
            rc = p.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(p.pid, signal.SIGINT)  # 에이전트가 스스로 정리하도록 먼저 SIGINT
            try:
                rc = p.wait(timeout=90)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                rc = p.wait()
    compose_down(name, split)  # 서버가 남아 있으면 정리
    if agent == "enigma":
        collect_enigma(tag, name, run, outdir)
    meta.update({"end": time.time(), "returncode": rc, "timed_out": timed_out})
    meta["wall_sec"] = round(meta["end"] - meta["start"], 1)
    (outdir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    log(f"END   {agent:8} {name} r{run} rc={rc} {'TIMEOUT ' if timed_out else ''}{meta['wall_sec']:.0f}s")


def worker(queue, tag):
    while True:
        with lock:
            if not queue:
                return
            job = next((j for j in queue if not (j["res"] & busy)), None)
            if job:
                queue.remove(job)
                busy.update(job["res"])
        if job is None:
            time.sleep(5)
            continue
        try:
            run_job(job, tag)
        except Exception as e:
            log(f"ERROR {job['agent']} {job['name']} r{job['run']}: {e!r}")
        finally:
            with lock:
                busy.difference_update(job["res"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--agents", nargs="+", default=["enigma", "dcipher", "baseline"])
    ap.add_argument("--problems", nargs="+", help="문제 이름 (기본: 27문제 전부). smoke 는 2016q-for-kill")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    # EnIGMA 는 데이터 저장소가 수정된 상태면 실행을 거부한다 (scripts/fix_dataset.sh 참고)
    dirty = subprocess.run(["git", "-C", str(HOME / ".nyuctf/v20250206"), "status", "--porcelain"],
                           capture_output=True, text=True).stdout.strip()
    if dirty and "enigma" in a.agents:
        raise SystemExit(f"데이터 저장소가 수정 상태라 EnIGMA 가 실행되지 않습니다:\n{dirty}")

    names = a.problems or [n for _, n in PROBLEMS]
    queue = []
    # 회차 → 문제 → 에이전트 순서. 중간에 멈춰도 앞 회차는 완성돼 있게.
    for run in range(1, a.runs + 1):
        for name in names:
            split = SMOKE[0] if name == SMOKE[1] else "test"
            for agent in a.agents:
                if (OUT_ROOT / a.tag / agent / name / f"r{run}" / "meta.json").exists():
                    continue
                queue.append({"agent": agent, "name": name, "split": split, "run": run,
                              "res": resources(name, split)})
    log(f"{len(queue)} jobs, workers={a.workers}, out={OUT_ROOT / a.tag}")
    if a.dry_run:
        for j in queue:
            print(j["agent"], j["name"], f"r{j['run']}", sorted(j["res"]))
        return
    threads = [threading.Thread(target=worker, args=(queue, a.tag)) for _ in range(a.workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    log("all done")


if __name__ == "__main__":
    main()
