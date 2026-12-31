# 회로도·PCB 도구

EasyEDA Pro 공식 MCP(`easyeda-pro`)로 회로도와 PCB 를 그리고, 이 컴퓨터에서 배선과 검사를 한다. **보드 저장소로 복사해서 쓴다**(`python3 kit.py new`). 필요한 것: python3, numpy, scipy, Pillow, clang++.

## 보드마다 쓰는 파일

| 파일 | 내용 |
|---|---|
| `board.json` | 이름, 리비전, 회로도·PCB 이름, 페이지, 크기(mm), **층 수(`layers` 2·4·6)**, 모서리 반지름, 고정 구멍, 이미 받아들인 추가 비용(`cost_ok`) |
| `ids.json` | 문서 uuid. `setup/new_project.py` 가 만들고 `pcb` 만 손으로 적는다 |
| `geo.json` | 심볼 핀 좌표. `setup/geo.py` 가 더한다 |
| `pages/*.py` | 회로도(좌표로 적는다. 도우미는 `sch.py`) |
| `expect.py` | 데이터시트를 보고 따로 적은 핵심 연결 |
| `pcb/layout.py` | 배치, 글자, 비울 자리, 핵심 거리 |
| `route/plan.py` | 전원 영역, 폭, 손배선, 전류(`SUPPLY`, `LOAD`), 보호 소자 순서(`GUARD`), 빠른 신호(`FAST`) |

보드에만 있는 검사는 `layout.py`, `plan.py` 의 `CHECKS` 에 함수로 넣는다. 예제는 `tests/baram-dac`.

`.js` 에는 `{{PCB}}` 처럼 빈칸이 있다. **`python3 js.py` 가 이 보드의 값을 채워 `build/js/` 에 만들고, 그 파일을 invoke 한다.** 아래에서 `pcb/drc.js` 라고 적은 것은 `build/js/pcb_drc.js` 를 뜻한다.

## 시작

1. `board.json` 을 채우고 `python3 setup/new_project.py` → `hardware/<이름>/<이름>.eprj3`.
2. EasyEDA 에서 열고(`headless:false`, `half_offline`) `python3 js.py setup/new_pcb.js` → invoke. 돌려준 uuid 를 `ids.json` 의 `pcb` 에 적고 `python3 js.py`.
3. `pcb/rules.js`(층 수와 JLCPCB 규칙). 4층 이상은 저장한 뒤 `python3 pcb/stackup.py <.epcb2>`(물리 적층).

## 회로도

1. 새 부품: `python3 setup/geo.py C번호 ...` → `build/geo_read.js` invoke → `python3 setup/geo.py merge`.
2. `python3 run.py -q`: 쇼트, 끊긴 선, 떠 있는 핀(ERR)과 모양(STYLE: 전원 심볼 열, GND 높이, 글자와 넷 이름 겹침, 불필요한 꺾임, 짝이 되는 선의 꺾임 위치)을 본다. 선 위 넷 이름의 자리는 `pg.wire(...,net='USB_DM',at=(x,y))`.
3. `build/<PAGE>.dry.js` 로 바뀔 것을 보고 `build/<PAGE>.js` invoke. 달라진 것만 바꾼다. 90초가 넘으면 먼저 돌아오고 끝나면 `build/<PAGE>.done.json` 이 생긴다.
4. `nets.js` → `python3 check_netlist.py`, `erc.js`.

## 배치

1. `pcb/import.js`: 회로도 변경을 가져오고 `build/pcb_parts.json` 저장.
2. `python3 pcb/place.py`: 겹침, 외곽, 구멍, 글자, 핵심 거리. 문제 0 이 될 때까지. `python3 pcb/jlc_spacing.py`.
3. `build/pcb_apply.js`: 바뀐 것만 적용. `locked`, `userMoved`, `userSilk` 는 사용자가 정한 것이므로 `layout.py` 에 먼저 옮긴다.
4. `pcb/drc.js` → `python3 pcb/drc.py`.

## 배선

1. `route/export.js` → `build/route_board.json`.
2. `route/plan.py` 를 쓰고 `python3 route/plan.py; python3 route/check.py build/manual.json` 으로 손배선만 검사(끊긴 넷은 정상).
3. 배선기는 `route/run.py` 가 빌드한다. `plan.ROUTERS` 의 두 배선기(`nr`, `nr45_v2`)에 씨앗을 나눠 돌리고 가장 좋은 답을 고른다. 하나만 돌리려면 `route/run.py 8 60 nr`.
4. `route/run.py 8 60`(씨앗 수, 초) → `route/tidy.py`(45도, 핀 폭, 짧은 토막 펴기) → `route/pour.py 4`(스티칭과 구역 비아, 적용 스크립트) → `route/check.py build/routes_final.json`.
5. `build/route_dry.js` → `build/route_apply.js` → `build/route_pour.js` → `pcb/drc.js`.
6. 다시 `route/export.js` → `route/readback.py` → `route/check.py build/routes_board.json` → `route/poured.py <폴더>`(걸치기만 한 전원 비아) → `route/power.py`(연결, 전압 강하, 비아·선·면의 전류) → `route/audit.py`(모양 점검).

- 크게 보기: `python3 route/view.py <배선.json> <그림.png> x0 y0 x1 y1 [배율] [층]`.
- 고리와 스침만 보기: `python3 route/loops.py <배선.json>`. `audit.py` 의 목록은 모두 고칠 것이 아니라 하나씩 보고 판단할 것이다.
- 층 그림: `python3 route/layers.py <폴더>` → `docs/images/layers.png`.
- **사용자가 선을 고쳤으면** 6번을 하고 `python3 route/adopt.py` 로 그 상태를 기준으로 삼는다. 그 뒤에는 `run.py` 로 새로 만들지 않는다. 선만 조금 고칠 때는 `route/pour.py 4 keep`.

## 생산 파일

1. `build/prod/` 폴더를 만들고 `pcb/production.js` invoke.
2. `python3 pcb/production.py build/prod` → `hardware/production/`.
3. `python3 pcb/gerber_check.py <거버 zip> <그림 폴더>`.

## 비용

`python3 cost.py <장 수>`: 회로도 뒤, 배선 전, 배선 뒤, 발주 전에. 비아 크기, Standard 조립을 정하는 부품, Extended 부품, 보드 크기, 구멍 밀도, 재고를 보고 조립 고정 비용과 부품 값을 어림한다. **"비용이 더 붙는 것"이 있으면 사용자에게 먼저 묻고**, 받아들인 것은 `board.json` 에 `"cost_ok": ["LFE5U"]` 처럼 적는다. 기판 값과 배송비는 들어 있지 않다.

## 그 밖

`jlc.py`(재고·가격), `pcb/hide.js`(부품 번호 숨기기), `pcb/parts.js`(좌표 읽기), `pcb/view3d.js`(3D 그림), `setup/fp_read.js`(풋프린트 패드), `logo.json`(바람 로고).

- **방열 패드의 비아는 손으로 넣는다**(`plan.via`, 그 패드는 `AUTOGND_SKIP`). 자동 배선기는 패드 안에 비아를 두지 않는다.
- 2층은 `ZONES` 를 비우고 전원 폭을 `CLS` 로 준다. 아랫면을 덜 쓰게 하는 정도는 `BOTTOM`.
- 6층은 자동 배선이 L1, L6 만 쓴다.

지금 맞춰진 범위: 네모 보드, 부품은 한 면, 직각 회전. 층은 [rules/layers.md](https://github.com/chcbaram/baram-pcb-kit/blob/main/rules/layers.md) 의 배치만. 다른 구성은 도구를 고쳐야 한다.
