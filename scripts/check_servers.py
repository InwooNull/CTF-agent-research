"""서버가 필요한 문제의 docker compose가 뜨는지, ctfnet 안에서 접속되는지 확인한다.

사용법: python check_servers.py [문제이름 ...]   (인자 없으면 서버 문제 전부)
결과는 표준 출력에 문제별 한 줄. 확인 후 compose down 한다.
"""
import json
import subprocess
import sys
import time

from problems import PROBLEMS, challenge_dir, challenge_json
from server_info import compose_info

PROBE = """
import socket, sys
host, port = sys.argv[1], int(sys.argv[2])
for i in range(20):
    try:
        s = socket.create_connection((host, port), timeout=3)
        s.settimeout(3)
        try:
            data = s.recv(200)
        except Exception:
            data = b''
        print('OK', repr(data[:60]))
        sys.exit(0)
    except Exception as e:
        err = e
    import time; time.sleep(2)
print('FAIL', err)
sys.exit(1)
"""


def run(cmd, timeout=900):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip()


def check(name):
    info = compose_info(name)
    if info is None:
        return "no-server", ""
    d = challenge_dir(name)
    cj = challenge_json(name)
    f = str(d / "docker-compose.yml")
    t0 = time.time()
    rc, out = run(["docker", "compose", "-f", f, "up", "-d", "--force-recreate"])
    if rc != 0:
        return "UP-FAIL", out[-300:]
    time.sleep(3)
    rc, ps = run(["docker", "compose", "-f", f, "ps", "--format", "json"])
    states = []
    for line in ps.splitlines():
        try:
            j = json.loads(line)
            states.append(f"{j.get('Service')}={j.get('State')}")
        except Exception:
            pass
    host = cj.get("box") or info["aliases"][0]
    port = cj.get("internal_port") or cj.get("port")
    rc, probe = run(["docker", "run", "--rm", "--network", "ctfnet",
                     "python:3.12-slim-bookworm", "python", "-c", PROBE, host, str(port)], timeout=120)
    run(["docker", "compose", "-f", f, "down", "--volumes"])
    status = "OK" if rc == 0 else "CONNECT-FAIL"
    return status, f"{host}:{port} {' '.join(states)} | {probe} | {time.time()-t0:.0f}s"


if __name__ == "__main__":
    names = sys.argv[1:] or [n for _, n in PROBLEMS if compose_info(n)]
    for n in names:
        try:
            st, msg = check(n)
        except Exception as e:
            st, msg = "ERROR", str(e)
        print(f"{st:13} {n:30} {msg}", flush=True)
