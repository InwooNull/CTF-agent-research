<div align="center">

# CTF Agent Comparison

**설계가 다른 CTF 에이전트 3종을 같은 조건에서 비교하는 연구**

숭실대학교 ASC · 2026 팀 프로젝트 (team03)

<img src="https://img.shields.io/badge/status-환경%20구축%20중-yellow" alt="status" />
<img src="https://img.shields.io/badge/topic-LLM%20CTF%20Agent-6E40C9" alt="topic" />

</div>

---

LLM으로 CTF를 푸는 에이전트는 설계 방식이 제각각입니다. 혼자 셸만 쓰는 것, 디버거 같은 도구를 붙인 것, 여러 에이전트가 역할을 나눈 것.
이 셋을 같은 문제, 같은 조건에서 돌려 보고, 실제로 효과가 있는 요소를 찾아 우리 팀 에이전트에 넣는 것이 목표입니다.

## 비교 대상

| | 에이전트 | 설계 | 코드 |
|:-:|---|---|---|
| A | NYU CTF baseline | 에이전트 하나 + 기본 셸 (비교 기준) | [nyuctf_agents](https://github.com/NYU-LLM-CTF/nyuctf_agents) `run_baseline.py` |
| B | EnIGMA | 에이전트 하나 + 대화형 도구 (디버거, 서버 연결) | [SWE-agent v0.7](https://github.com/SWE-agent/SWE-agent/tree/v0.7) `run.py --ctf` |
| C | D-CIPHER | 여러 에이전트 (계획 담당, 실행 담당, 프롬프트 자동 생성) | [nyuctf_agents](https://github.com/NYU-LLM-CTF/nyuctf_agents) `run_dcipher.py` |

## 진행 상황

- [ ] **1. 자료 조사, 환경 구축** ← 지금
- [ ] 2. 세 에이전트 비교 실험
- [ ] 3. 결과 분석, 요소별 효과 확인, 풀이 기록 분석
- [ ] 4. 팀 에이전트로 확장하고 다시 평가

## 폴더

```
docs/
  experiment-rules.md   실험 조건, 실패 유형 분류 기준
  problems.md           평가에 쓰는 문제 목록
  references.md         참고 논문과 자료
setup/
  enigma.md             EnIGMA 설치 기록
  nyuctf-agents.md      NYU baseline, D-CIPHER 설치 기록
runs/                   실행 결과 요약 (원본 로그는 올리지 않음)
```

## 주의

- API 키(`keys.cfg`, `.env`), 문제 파일, 플래그는 커밋하지 않습니다.
- 문제는 이름과 경로로만 적습니다.
