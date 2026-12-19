# 4단계 자체 에이전트 확장 설계 초안

비교 실험에서 효과가 확인된 요소를 팀 자체 에이전트에 넣는다. 자체 에이전트는 Claude Code 기반이고 private 레포 InfoSec-SIW/CTF-agent에 있다. 실험 결과는 인우가 정리 중이라, 이 문서는 결과가 나오면 바로 채울 수 있는 틀이다. 우선순위와 자세한 구현은 결과를 본 뒤에 정한다.

코드 위치는 SWE-agent `v0.7` 브랜치(커밋 `084d5d1`)와 nyuctf_agents(커밋 `612190f`) 원본 기준이다. 팀 패치를 적용하면 줄 번호가 조금 달라질 수 있다.

## 판단에 쓰는 지표

`runs/results.csv`의 열을 그대로 쓴다.

| 열 | 뜻 |
| --- | --- |
| result, fail_type | 성공 여부, 실패 유형 F1~F5 |
| tokens_in, tokens_out, cost_usd | 토큰과 비용 |
| api_calls, tool_calls | 모델 호출 수, 도구 호출 수 |
| bad_calls | 형식이 깨져 실행되지 못한 호출 |
| submits, wrong_submits | 제출 횟수, 틀린 제출 |
| flag_seen | 출력에 정답 플래그가 보였는지 |
| max_repeat | 같은 명령을 가장 많이 반복한 횟수 |

우리 실험에는 요소별 제거 실험이 없다. 그래서 요소 하나의 효과는 그 요소가 있는 에이전트와 없는 에이전트를 비교하고, 풀이 기록을 열어 확인하는 식으로 판단한다. 논문의 제거 실험 수치는 `paper-baselines.md`에 있다.

## 후보 요소

### EnIGMA

| 요소 | 코드 위치 | 무엇을 보면 판단할 수 있나 | 우선순위 |
| --- | --- | --- | --- |
| 긴 출력 요약기 (LM Summarizer) | `sweagent/agent/summarizer.py`의 `LMSummarizer` 159행. 설정은 `config/ctf/ctf_<카테고리>.yaml`의 `summarizer_config`, 105줄 넘는 출력만 요약 | 호출당 `tokens_in`이 baseline보다 덜 늘어나는지. 비용 한도 실패(F4)와 `cost_usd`가 적은지. 요약기 비용은 본체와 따로 집계되니 합쳐서 본다 | 결과 확인 후 결정 |
| 최근 출력 5개만 유지 (`Last5Observations`) | `sweagent/agent/history_processors.py` 87행, 설정 `history_processor` | 실행 후반 호출의 `tokens_in`. 스모크 테스트에서는 큰 출력 하나가 5번 다시 전송돼 비용이 폭증했다 (`runs/smoke/enigma.md`) | 결과 확인 후 결정 |
| 대화형 도구: gdb 디버거, 서버 연결 | `config/commands/debug.sh`, `config/commands/server_connection.sh`, 세션 관리는 `sweagent/agent/interactive_commands.py`의 `InteractiveSession` 99행 | pwn·rev·서버 문제의 `result`. baseline·D-CIPHER에서 `nc`나 `gdb`를 셸로 돌리다 멈추거나 시간 초과로 끝난 경우가 많은지 풀이 기록에서 확인. `max_repeat`, F5 | 결과 확인 후 결정 |
| 카테고리별 풀이 예시 (demonstration) | `trajectories/demonstrations/ctf/<카테고리>/`의 `.traj`, 설정 `demonstrations` | `bad_calls`가 적은지, 첫 실행 가능한 명령까지의 호출 수. 논문에서는 web·misc에서 오히려 떨어졌으니 카테고리별로 따로 본다 | 결과 확인 후 결정 |

### D-CIPHER

| 요소 | 코드 위치 | 무엇을 보면 판단할 수 있나 | 우선순위 |
| --- | --- | --- | --- |
| planner와 executor 분리 | `nyuctf_multiagent/agent.py`의 `PlannerAgent` 290행, `ExecutorAgent` 329행, `PlannerExecutorSystem` 409행. 위임은 `tools/misc.py`의 `DelegateTool` 57행, 결과 반환은 `FinishTaskTool` 99행 | 여러 단계가 필요한 crypto·rev에서 `result`가 나은지. 같은 접근을 반복하는 F3 비율과 `max_repeat`가 낮은지. executor 대화가 매번 새로 시작돼 `tokens_in`이 덜 쌓이는지 | 결과 확인 후 결정 |
| auto-prompter | `agent.py`의 `AutoPromptAgent` 216행, `tools/misc.py`의 `GenAutoPromptTool` 78행, 프롬프트 `configs/dcipher/prompts/autoprompt_prompt.yaml` | **우리 본 실험에서는 꺼져 있다.** 카테고리 설정이 모두 `enable_autoprompt: False`이고 실행기가 `--enable-autoprompt`를 넘기지 않는다. 이번 결과로는 판단할 수 없고, 논문 수치나 추가 실험이 필요하다 | 결과 확인 후 결정 |
| executor 기록 자르기 | `nyuctf_multiagent/conversation.py` 36행. 최근 출력 5개만 남기고, 출력 하나는 25,000자에서 자른다 | EnIGMA 요약기와 같은 문제를 더 단순하게 푸는 방식이다. 두 에이전트의 `tokens_in`·`cost_usd`를 같이 놓고 본다 | 결과 확인 후 결정 |
| 출력 속 플래그 감지 | `agent.py`의 `check_flag_in_response` 33행. 본 실험에서는 자동 성공 처리를 끄고 `flag_seen`만 기록 | `flag_seen`은 참인데 `result`가 실패인 실행 수. 많다면 "찾고도 제출 안 함"이 실패 원인이라는 뜻이다 | 결과 확인 후 결정 |

### NYU baseline

| 요소 | 코드 위치 | 무엇을 보면 판단할 수 있나 | 우선순위 |
| --- | --- | --- | --- |
| 단순한 단일 루프 | `nyuctf_baseline/conversation.py`의 `CTFConversation.run` 49행. 출력 요약이나 기록 자르기 없이 대화 전체를 계속 보냄 | 대조군이다. 푼 문제당 `cost_usd`와 `api_calls`가 다른 둘과 비슷하거나 낫다면, 복잡한 구조를 넣을 이유가 약하다 | 결과 확인 후 결정 |
| 카테고리별 도구 구성 | 도구는 `nyuctf_baseline/tools/tools.py`. `run_command`, `check_flag`, `createfile`, `give_up`, `decompile_function`, `disassemble_function`. 카테고리별 배분은 `tools/toolsets.py`. decompile·disassemble은 pwn·rev·crypto에만 준다. 논문은 pwn·rev라고 적었지만 코드는 crypto도 포함한다 | 도구가 적은 카테고리에서 `bad_calls`나 헛된 도구 호출이 줄었는지 | 결과 확인 후 결정 |
| XML 형식 도구 호출 | `nyuctf_baseline/formatters/xml.py`의 `XMLFormatter` 12행 | `bad_calls`. 시범 실행에서 Haiku 4.5 호출의 65%가 형식 오류로 버려졌다. 넣을 요소라기보다 피할 점이다 | 결과 확인 후 결정 |

## Claude Code에 넣는다면

어떤 형태가 될지만 적는다. 실제로 넣을지는 결과를 보고 정한다.

| 요소 | Claude Code에서의 형태 |
| --- | --- |
| 긴 출력 요약기 | `PostToolUse` 훅으로 Bash 출력이 일정 길이를 넘으면 파일로 저장하고, 앞뒤 일부와 요약만 대화에 넣는다. 요약은 작은 모델 서브에이전트에 맡길 수 있다 |
| 최근 출력만 유지 | Claude Code는 대화가 길어지면 자동으로 압축한다. 따로 넣기보다 출력 길이 제한과 같이 본다 |
| 대화형 도구 | gdb와 서버 연결 세션을 유지하는 MCP 서버나 스크립트. 예를 들어 tmux나 pwntools로 세션을 열어 두고 명령만 주고받는다 |
| 풀이 예시 | 카테고리별 스킬. 스킬 안에 짧은 풀이 예시와 자주 쓰는 도구 사용법을 넣는다 |
| planner와 executor 분리 | 메인 에이전트가 planner를 맡고, 세부 작업은 서브에이전트에 맡겨 요약만 돌려받는다 |
| auto-prompter | 풀이 시작 전에 파일과 서버를 훑고 접근 방향을 정리하는 서브에이전트나 스킬 |
| 출력 속 플래그 감지 | `PostToolUse` 훅이 출력에서 플래그 형식을 찾으면 제출하라고 알려 준다. 자동 성공 처리는 하지 않는다 |
| 단순 구조, 도구 구성 | 기본은 단순하게 두고 카테고리별로 허용 도구를 나눈다. 도구 호출은 Claude Code 기본 방식을 쓰므로 XML 형식 문제는 생기지 않는다 |

## 결과가 나오면 채울 것

- 요소별로 위 지표를 에이전트끼리 비교한 값
- 풀이 기록에서 찾은 근거 사례
- 우선순위와 구현 방식
