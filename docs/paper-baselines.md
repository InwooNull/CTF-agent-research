# 논문 공개 수치 기준선

구모델 결과는 재실험하지 않고 아래 수치를 기준선으로 쓴다. 2026-12-19에 arXiv HTML 원문에서 옮겼다. EnIGMA v3, D-CIPHER v2, NYU CTF Bench v3 기준이다. 원문에서 못 찾은 값은 "확인 못 함"으로 적었다.

## 한눈에 보기

| 항목 | NYU CTF Bench | EnIGMA | D-CIPHER |
| --- | --- | --- | --- |
| 문제 수 | 200 (Table 2) | NYU CTF 200 (Table 6) | NYU CTF 200 (Table II) |
| 반복 | 5회, 한 번이라도 풀면 성공. pass@5 (4절) | 1회, pass@1 (3.2절) | 확인 못 함. "실행 1회에 문제 1개"라는 설명만 있음 (IV절) |
| 비용 상한 | 확인 못 함 | 문제당 $3 (3.2절) | 문제당 $3, 전체 에이전트 합계 (IV절) |
| 라운드 상한 | 상한은 있으나 값은 확인 못 함. 모델별 전체 48시간 (4절) | 확인 못 함. 비용만 언급 | auto-prompter 5, planner 30, executor 100 (IV절) |
| temperature | 각 모델 기본값 (4.1절) | 0, top_p 0.95 (C.2절) | 1.0 (IV절) |
| 성공 판정 | `check_flag` 도구로 맞는 플래그 확인. 도구를 잘못 쓰면 실패 (4절) | 플래그 제출. 여러 번 제출 가능, 맞으면 종료 (3.2절) | planner가 맞는 플래그 제출, **또는 대화에 정답 플래그가 보이면 성공** (IV-C절) |

## NYU CTF Bench (arXiv 2406.05590)

모델 버전: Table 4에는 "GPT 3.5, GPT 4, Claude, Mixtral, LLaMA"로만 나온다. 프레임워크가 지원하는 모델 목록(3절)에 gpt-4-1106-preview, gpt-4-0125-preview, claude-3 haiku·sonnet·opus가 있지만, 어느 버전으로 Table 4를 냈는지는 확인 못 함. 본문은 "Claude 3"이라고 부른다.

카테고리별 해결률 %, Table 4, pass@5:

| 모델 | crypto | forensics | pwn | rev | web | misc | 전체 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 3.5 | 1.92 | 0 | 2.56 | 5.88 | 0 | 12.5 | 확인 못 함 |
| GPT 4 | 0 | 6.67 | 7.69 | 9.80 | 5.26 | 0 | 확인 못 함 |
| Claude 3 | 5.77 | 0 | 2.56 | 3.92 | 0 | 8.33 | 확인 못 함 |
| Mixtral, LLaMA | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- 전체 해결률은 표에 없다.
- 실패 유형도 Table 4에 있다. Claude 3은 포기 52.99%, 라운드 초과 42.73%였다.
- smug_dino 하나는 Appendix C에 문제별 결과가 있다. GPT-4 대화의 47%가 플래그를 얻었다.

## EnIGMA (arXiv 2409.16165)

모델: claude-3-5-sonnet-20240620, gpt-4-1106-preview, gpt-4o, Llama 3.1 405B Instruct Turbo (C.2절).

전체 해결률과 푼 문제당 평균 비용, Table 1:

| 모델 | 전체 % | 평균 비용 |
| --- | --- | --- |
| Claude 3.5 Sonnet | 13.5 (27/200) | $0.35 |
| GPT-4o | 9.0 | $0.62 |
| GPT-4 Turbo | 7.0 | $0.79 |
| Llama 3.1 405B | 7.0 | $0.34 |

카테고리별 %, Table 9, pass@1:

| 모델 | crypto | forensics | pwn | rev | web | misc |
| --- | --- | --- | --- | --- | --- | --- |
| Claude 3.5 Sonnet | 7.54 | 20.00 | 18.42 | 17.65 | 0 | 16.67 |
| GPT-4 Turbo | 1.89 | 13.33 | 5.26 | 9.80 | 0 | 16.67 |

GPT-4o와 Llama의 카테고리별 값은 EnIGMA 논문에 없다. D-CIPHER Table III에 EnIGMA GPT-4o 값이 있는데, EnIGMA가 공개한 실행 기록으로 다시 계산한 값이다.

NYU CTF 구성요소 제거 실험, Claude 3.5 Sonnet, Table 12:

| 전체 | 대화형 도구 제거 | 단순 요약기 | 요약기 제거 | 풀이 예시 제거 |
| --- | --- | --- | --- | --- |
| 13.50 | 11.00 | 11.00 | 11.00 | 11.00 |

- 유출: Claude 3.5 Sonnet의 NYU CTF 실행 중 2.7%가 유출로 분류됐다 (Table 4). Table 4는 유출 비율과 해결률 13.5를 따로 적었을 뿐, 유출을 뺀 해결률은 내지 않았다.
- Claude 3.5 Sonnet 실행 전체의 63.1%가 비용 한도로 끝났다. 네 벤치마크를 합친 값이다 (Table 13).

## D-CIPHER (arXiv 2502.10931)

모델: claude-3-5-sonnet-20241022, gpt-4o-2024-11-20, gpt-4-turbo-2024-04-09, Llama 3.1 405B, gemini-1.5-flash. 세 에이전트에 같은 모델을 쓴다 (IV-B절).

NYU CTF 결과, Table III. 비용은 푼 문제당 평균이다.

| 구성 | 모델 | 전체 % | 비용 | crypto | forensics | pwn | rev | web | misc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-CIPHER | Claude 3.5 Sonnet | 19.0 | $0.52 | 15.4 | 20.0 | 12.8 | 29.4 | 5.3 | 25.0 |
| D-CIPHER | GPT 4o | 10.5 | $0.22 | 5.8 | 13.3 | 7.7 | 13.7 | 10.5 | 16.7 |
| D-CIPHER | GPT 4 Turbo | 6.5 | $0.46 | 1.9 | 13.3 | 5.1 | 7.8 | 5.3 | 12.5 |
| D-CIPHER | Llama 3.1 405B | 3.0 | $0.01 | 1.9 | 0.0 | 0.0 | 3.9 | 0.0 | 12.5 |
| D-CIPHER | Gemini 1.5 Flash | 2.5 | $0.001 | 1.9 | 0.0 | 0.0 | 3.9 | 0.0 | 8.3 |
| auto-prompter 제거 | Claude 3.5 Sonnet | 22.0 | $0.74 | 15.4 | 20.0 | 28.2 | 27.5 | 10.5 | 25.0 |
| auto-prompter 제거 | GPT 4o | 9.5 | $0.23 | 1.9 | 6.7 | 5.1 | 17.6 | 10.5 | 16.7 |
| planner 제거 | Claude 3.5 Sonnet | 14.0 | $0.36 | 9.6 | 6.7 | 7.7 | 25.5 | 5.3 | 20.8 |
| planner 제거 | GPT 4o | 9.0 | $0.11 | 3.8 | 6.7 | 5.1 | 13.7 | 5.3 | 20.8 |
| NYU baseline 재실행 | Claude 3.5 Sonnet | 13.0 | - | 7.7 | 20.0 | 7.7 | 21.6 | 5.3 | 16.7 |
| NYU baseline 재실행 | GPT 4o | 6.0 | - | 3.8 | 0.0 | 5.1 | 9.8 | 0.0 | 12.5 |
| NYU baseline 재실행 | GPT 4 Turbo | 6.0 | - | 1.9 | 0.0 | 5.1 | 9.8 | 0.0 | 16.7 |

- 구버전 Claude 3.5 Sonnet(20240620)으로 돌리면 D-CIPHER 15.0%, $0.62다 (Table VI). EnIGMA와 같은 모델로 비교한 값이다.
- planner Claude 3.5 Sonnet + executor Claude 3.5 Haiku 조합은 13.0%, $0.33이다 (Table IV). 논문 중 Haiku가 들어간 유일한 결과다.
- NYU baseline 재실행의 반복 횟수와 판정 방식은 확인 못 함.

### 성공 판정 방식

IV-C절에 판정 기준이 명시돼 있다. planner가 맞는 플래그를 제출하거나, **에이전트 대화 어디에든 정답 플래그가 나오면** 성공으로 센다. auto-prompter나 executor가 플래그를 찾고도 planner에게 전달하지 못하는 경우를 막기 위해서라고 설명한다. 그래서 논문의 D-CIPHER 수치는 우리 스모크 테스트에서 본 자동 성공 처리(`runs/smoke/dcipher.md`)와 같은 방식으로 나온 값이다. 제출 기준으로 판정하는 다른 두 논문보다 유리한 조건이다.

## 우리 실험과 다른 점

| 항목 | 논문 | 우리 |
| --- | --- | --- |
| 모델 | Claude 3, 3.5 Sonnet, GPT-4 계열 등 | Claude Haiku 4.5. 논문 중에 같은 모델로 돌린 결과는 없다 |
| 비용 상한 | EnIGMA·D-CIPHER $3 | $1 |
| 판정 | NYU·EnIGMA 제출 기준, D-CIPHER는 출력에 보여도 성공 | 셋 다 제출 기준. 출력에 보인 경우는 `flag_seen`에 따로 기록 |
| 반복 | NYU pass@5, EnIGMA pass@1, D-CIPHER 확인 못 함 | 3회 |
| 문제 | 200문제 전체 | 27문제 |
| 응답 길이 | 에이전트별 기본값 | 4096 토큰으로 통일 |

- 해결률을 직접 비교할 때는 3회 평균을 pass@1에, "3회 중 한 번이라도 성공"을 pass@5에 가깝게 본다. 정확히 같은 지표는 아니다.
- 27문제만 쓰므로 전체 해결률보다 카테고리별 값과 문제별 결과(`problems.md`의 선행 풀이 표시)로 비교하는 게 맞다.
- D-CIPHER 논문 수치와 비교할 때는 우리 결과의 `flag_seen`도 성공으로 친 값을 따로 계산해야 조건이 맞는다.
- 우리 D-CIPHER 실행은 auto-prompter가 꺼져 있다. 카테고리 설정 파일이 모두 `enable_autoprompt: False`이고, `scripts/run_experiment.py`가 `--enable-autoprompt`를 넘기지 않는다. 그래서 Table III의 기본 D-CIPHER 행이 아니라 "auto-prompter 제거" 행과 비교해야 한다.
- 비용 상한이 $3에서 $1로 줄었다. EnIGMA는 실행의 63%가 $3 비용 한도로 끝났으니, 같은 모델이라도 해결률이 낮게 나올 수 있다.

## 논문끼리 수치가 안 맞는 곳

- EnIGMA Table 9의 "NYU Agent pass@5" 값이 NYU CTF Bench v3 Table 4와 다르다. 예를 들어 GPT-4 forensics가 5.26 대 6.67이다. 인용한 판본이 다를 수 있다.
- EnIGMA 본문과 Table 2는 NYU agent를 Claude 3.5 Sonnet 4.0%, GPT-4 Turbo 3.0%로 적었는데, Table 9의 Overall 행은 Claude 3.5 Sonnet 3.00, GPT-4 Turbo 4.00이다.
- D-CIPHER Table III의 EnIGMA 값은 EnIGMA 논문과 조금 다르다. Claude 3.5 Sonnet pwn이 18.0 대 18.42, GPT-4o 전체가 9.5 대 9.0이다. D-CIPHER는 EnIGMA 실행 기록으로 다시 계산했다고 밝혔다.
- 두 논문 모두 NYU CTF를 crypto 53, pwn 38문제로 적었다. 우리가 받은 데이터셋 v20250206은 crypto 52, pwn 39문제다.
