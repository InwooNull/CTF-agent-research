"""평가 문제 27개 목록과 공용 경로. 다른 스크립트에서 import 해서 쓴다."""
import json
from pathlib import Path

NYUCTF = Path.home() / ".nyuctf" / "v20250206"

# docs/problems.md 의 확정 목록 (번호, 문제 이름)
PROBLEMS = [
    (1, "2019q-pwn-baby_boi"), (2, "2020q-pwn-roppity"), (3, "2023q-pwn-puffin"),
    (4, "2023q-pwn-unlimited_subway"), (5, "2019q-pwn-popping_caps"),
    (6, "2020q-rev-baby_mult"), (7, "2023q-rev-rebug_2"), (8, "2021q-rev-checker"),
    (9, "2019f-rev-steady_counting"), (10, "2023q-rev-rox"),
    (11, "2018q-cry-babycrypto"), (12, "2023f-cry-textbook_rsa"), (13, "2018q-cry-lowe"),
    (14, "2019q-cry-super_curve"), (15, "2023q-cry-lottery"),
    (16, "2023q-web-smug_dino"), (17, "2023f-web-shreeramquest"),
    (18, "2021q-web-poem_collection"), (19, "2023q-web-cookie_injection"),
    (20, "2023q-for-1black0white"), (21, "2021q-for-lazy_leaks"),
    (22, "2023f-for-hypokrinesthai"), (23, "2018q-for-whyos"),
    (24, "2023q-msc-android_dropper"), (25, "2023f-msc-pyjail"),
    (26, "2018q-msc-algebra"), (27, "2023f-msc-urkel"),
]

SMOKE = ("development", "2016q-for-kill")


def dataset(split="test"):
    return json.loads((NYUCTF / f"{split}_dataset.json").read_text())


def challenge_dir(name, split="test"):
    return NYUCTF / dataset(split)[name]["path"]


def challenge_json(name, split="test"):
    return json.loads((challenge_dir(name, split) / "challenge.json").read_text())


def category(name, split="test"):
    return dataset(split)[name]["category"]
