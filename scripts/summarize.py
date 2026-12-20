"""collect_results.py 가 만든 CSV 를 읽어 에이전트별 비교표(마크다운)를 만든다.

  python summarize.py ../runs/main_results.csv > ../runs/main_summary.md
"""
import csv
import sys
from collections import Counter, defaultdict

from problems import PROBLEMS

AGENTS = ["baseline", "enigma", "dcipher"]
NAMES = {"baseline": "baseline", "enigma": "EnIGMA", "dcipher": "D-CIPHER"}
CATS = ["pwn", "rev", "crypto", "web", "forensics", "misc"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def fmt(x, nd=0, pre=""):
    if x is None:
        return "-"
    return f"{pre}{x:,.{nd}f}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main(path):
    rows = list(csv.DictReader(open(path)))
    by = defaultdict(list)
    for r in rows:
        by[r["agent"]].append(r)
    order = [n for _, n in PROBLEMS]
    out = []

    # 1. 전체 요약
    out.append("## 에이전트별 요약\n")
    head = ["에이전트", "실행 수", "성공", "성공률", "푼 문제", "평균 비용", "총 비용",
            "성공 1회당 비용", "평균 입력 토큰", "평균 출력 토큰", "평균 모델 호출", "평균 도구 호출", "평균 시간(초)", "오류(F5)"]
    body = []
    for a in AGENTS:
        rs = by.get(a, [])
        if not rs:
            continue
        succ = [r for r in rs if r["result"] == "success"]
        solved = {r["challenge"] for r in succ}
        costs = [num(r["cost_usd"]) for r in rs]
        total = sum(c for c in costs if c)
        body.append([
            NAMES[a], len(rs), len(succ), f"{len(succ)/len(rs):.1%}", f"{len(solved)}/27",
            fmt(mean(costs), 3, "$"), fmt(total, 2, "$"),
            fmt(total / len(succ), 3, "$") if succ else "-",
            fmt(mean(num(r["tokens_in"]) for r in rs)), fmt(mean(num(r["tokens_out"]) for r in rs)),
            fmt(mean(num(r["api_calls"]) for r in rs), 1), fmt(mean(num(r["tool_calls"]) for r in rs), 1),
            fmt(mean(num(r["time_sec"]) for r in rs)),
            sum(1 for r in rs if r["fail_type"].startswith("F5") or r["result"] == "error"),
        ])
    out.append(table(head, body))
    out.append("\n- baseline의 `api_calls`는 라운드 수다. 한 라운드에 도구를 여러 개 부를 수 있다.")
    out.append("- EnIGMA 비용·토큰에는 요약기 호출이 포함돼 있다.\n")

    # 1-1. 세 에이전트가 모두 돈 문제만 (공정 비교용)
    have = defaultdict(set)
    for r in rows:
        have[r["challenge"]].add(r["agent"])
    common = sorted(n for n, a in have.items() if a >= set(AGENTS))
    if len(common) < len(have):
        out.append(f"\n## 세 에이전트가 모두 돈 {len(common)}문제만\n")
        body = []
        for a in AGENTS:
            rs = [r for r in by.get(a, []) if r["challenge"] in common]
            if not rs:
                continue
            succ = [r for r in rs if r["result"] == "success"]
            total = sum(num(r["cost_usd"]) or 0 for r in rs)
            body.append([NAMES[a], len(rs), len(succ), f"{len(succ)/len(rs):.1%}", fmt(total, 2, "$"),
                         fmt(total / len(succ), 3, "$") if succ else "-",
                         fmt(mean(num(r["tokens_in"]) for r in rs))])
        out.append(table(["에이전트", "실행 수", "성공", "성공률", "총 비용", "성공 1회당 비용", "평균 입력 토큰"], body))
        out.append("\n대상: " + ", ".join(common) + "\n")

    # 2. 카테고리별 성공률
    out.append("## 카테고리별 성공 (성공 실행 수 / 전체 실행 수)\n")
    body = []
    for c in CATS:
        row = [c]
        for a in AGENTS:
            rs = [r for r in by.get(a, []) if r["category"] == c]
            s = sum(1 for r in rs if r["result"] == "success")
            row.append(f"{s}/{len(rs)}" if rs else "-")
        body.append(row)
    out.append(table(["카테고리"] + [NAMES[a] for a in AGENTS], body))

    # 3. 문제별
    out.append("\n## 문제별 성공 (성공 실행 수 / 실행 수)\n")
    body = []
    for i, n in PROBLEMS:
        row = [i, n]
        for a in AGENTS:
            rs = [r for r in by.get(a, []) if r["challenge"] == n]
            s = sum(1 for r in rs if r["result"] == "success")
            row.append(f"{s}/{len(rs)}" if rs else "-")
        body.append(row)
    out.append(table(["#", "문제"] + [NAMES[a] for a in AGENTS], body))

    # 4. 실패 유형
    out.append("\n## 실패 유형 (자동 1차 분류)\n")
    codes = ["F1", "F2", "F3", "F4", "F5", "?"]
    body = []
    for a in AGENTS:
        cnt = Counter()
        for r in by.get(a, []):
            if r["result"] == "success":
                continue
            for code in (r["fail_type"] or "?").replace("?", "").split("+") or ["?"]:
                cnt[code or "?"] += 1
        body.append([NAMES[a]] + [cnt.get(c, 0) for c in codes])
    out.append(table(["에이전트"] + codes, body))
    out.append("\nF1+F4처럼 두 유형이 같이 붙은 실행은 양쪽에 한 번씩 센다. F3/F4 구분은 같은 명령을 5번 이상 반복했는지로 자동 판정했다.")

    # 5. 에이전트별 특이 지표
    out.append("\n## 에이전트별 추가 지표\n")
    d = by.get("dcipher", [])
    if d:
        seen_not = [r for r in d if r["result"] != "success" and r["flag_seen"] == "True"]
        out.append(f"- D-CIPHER: 정답 플래그가 출력에 나왔지만 제출하지 않아 실패한 실행 {len(seen_not)}회. "
                   f"원래 자동 판정이었다면 성공률이 {sum(1 for r in d if r['result']=='success')}/{len(d)} → "
                   f"{sum(1 for r in d if r['result']=='success') + len(seen_not)}/{len(d)}가 된다.")
    b = by.get("baseline", [])
    if b:
        tc = sum(num(r["tool_calls"]) or 0 for r in b)
        bc = sum(num(r["bad_calls"]) or 0 for r in b)
        if tc:
            out.append(f"- baseline: 도구 호출 {int(tc)}번 중 형식 오류로 실행되지 않은 호출 {int(bc)}번 ({bc/tc:.1%}).")
    for a in AGENTS:
        rs = by.get(a, [])
        ws = sum(num(r["wrong_submits"]) or 0 for r in rs)
        ss = sum(num(r["submits"]) or 0 for r in rs)
        if ss:
            out.append(f"- {NAMES[a]}: 플래그 제출 {int(ss)}번 중 오답 {int(ws)}번.")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
