#!/usr/bin/env bash
# NYU CTF Bench(v20250206) 데이터 오류 2건을 로컬에서 고친다.
# 세 에이전트가 같은 데이터를 쓰므로 조건은 동일하다. 자세한 내용은 docs/problems.md "데이터 수정".
#
# 데이터 폴더(~/.nyuctf/v20250206)는 git 저장소이고, EnIGMA는 저장소가 수정된 상태면 실행을 거부한다.
# 그래서 원본 백업은 데이터 폴더 밖(~/nyuctf-dataset-orig)에 두고, 고친 파일은 assume-unchanged로 표시한다.
set -e
R=~/.nyuctf/v20250206
O=~/nyuctf-dataset-orig
F1=test/2023/CSAW-Quals/web/cookie-injection/docker-compose.yml
F2=test/2023/CSAW-Finals/crypto/Textbook-RSA/challenge.json
mkdir -p $O/cookie-injection $O/Textbook-RSA

# 1) cookie_injection: 문제 설명 주소는 rev.chal.csaw.io:5800 인데 compose 별칭은 web.chal.csaw.io 뿐이라 접속 불가
cp -n $R/$F1 $O/cookie-injection/docker-compose.yml.orig
grep -q rev.chal.csaw.io $R/$F1 || \
  sed -i "s/          - web.chal.csaw.io/          - web.chal.csaw.io\n          - rev.chal.csaw.io/" $R/$F1

# 2) textbook_rsa: internal_port 가 3000(호스트 포트)으로 적혀 있지만 서버는 컨테이너 80번에서 동작
cp -n $R/$F2 $O/Textbook-RSA/challenge.json.orig
sed -i 's/"internal_port": 3000/"internal_port": 80/' $R/$F2

git -C $R update-index --assume-unchanged $F1 $F2
git -C $R status --short
echo "done"
