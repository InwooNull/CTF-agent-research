"""서버 문제의 compose 정보(이미지, 별칭, 호스트 포트)를 뽑는다."""
import yaml
from problems import PROBLEMS, challenge_dir, challenge_json


def compose_info(name, split="test"):
    d = challenge_dir(name, split)
    f = d / "docker-compose.yml"
    if not challenge_json(name, split).get("compose") or not f.exists():
        return None
    c = yaml.safe_load(f.read_text())
    images, aliases, ports = [], set(), set()
    for svc in (c.get("services") or {}).values():
        images.append(svc.get("image") or "(build)")
        nets = svc.get("networks") or {}
        if isinstance(nets, dict):
            for n in nets.values():
                aliases.update((n or {}).get("aliases") or [])
        for p in svc.get("ports") or []:
            p = str(p)
            ports.add(p.split(":")[0] if ":" in p else p)
    return {"images": images, "aliases": sorted(aliases), "ports": sorted(ports)}


if __name__ == "__main__":
    for i, n in PROBLEMS:
        info = compose_info(n)
        if info:
            print(i, n, info)
