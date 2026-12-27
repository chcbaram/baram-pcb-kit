# 점검표

## 1. 새 보드를 시작할 때

- [ ] `python3 kit.py new <보드 저장소>`, `board.json` 채우기(이름, 리비전, 크기, 페이지)
- [ ] 보드 크기, 고정 구멍(M3), 커넥터 방향과 위치, 전원 입력
- [ ] 층 수([rules/layers.md](../rules/layers.md))를 `board.json` 의 `layers` 에
- [ ] 다른 문서의 핀맵은 그대로 베끼지 않는다. 데이터시트와 [circuits](../circuits/README.md) 로 확인
- [ ] 펌웨어 전제(FreeRTOS 를 쓴다)와 핀 배정, 부트·리셋 버튼, 디버그 커넥터
- [ ] 부품 재고와 Basic/Extended, Standard 조립 전용인지(`jlc.py`, 부품 페이지의 PCBA Type)

## 2. 회로도가 끝났을 때

- [ ] `run.py` errors 0, style 0
- [ ] EasyEDA 에서 `nets.js` → `check_netlist.py` 합계 오류 0, `erc.js`
- [ ] 전원을 켜고 끄는 순서, 전원이 없을 때 IO 로 새는 길, 버튼과 다른 출력이 부딪히는 곳
- [ ] USB 입력의 퓨즈, 바깥으로 나가는 신호의 ESD
- [ ] 도면 틀의 프로젝트 이름, 페이지, 리비전
- [ ] `cost.py <장 수>`: 비용이 더 붙는 것이 있으면 부품을 정하기 전에 사용자에게 묻는다

## 3. 배선을 시작하기 전 / 끝난 뒤

- [ ] 전: `place.py` 문제 0, `jlc_spacing.py` 기준 미만 0, [사례](../lessons/README.md) 확인, 사용자에게 배치 확인
- [ ] 전: `plan.py` 에 전류(`SUPPLY`, `LOAD`), 보호 소자 순서(`GUARD`), 빠른 신호(`FAST`)
- [ ] 전: `cost.py`(비아 규칙이 0.2/0.45 이상인지). 뒤: 다시 돌려 실제 비아 크기와 구멍 밀도
- [ ] 뒤: `check.py`(간격, 끊긴 넷, 중심, 핀 폭, 핀 진입, 계단, 고리, 스침, 보호 소자 순서, 회로도와 넷), DRC 0
- [ ] `poured.py`(걸치기만 한 전원 비아 0), `power.py`(끊긴 넷 0, 전류 한도 80 % 넘는 곳)
- [ ] `audit.py` 목록을 보고 돌아가는 선, 남은 비아, 전원 경계를 건너는 빠른 신호를 하나씩 판단
- [ ] IC 둘레, 커넥터, 전원부를 크게 그려 눈으로 확인
- [ ] 실크는 사용자가 손본 뒤 겹침만 확인

## 4. 발주 전

- [ ] 물리 적층(4층 이상, `pcb/stackup.py`), 실크와 틀의 리비전이 같은지
- [ ] `production.js` → `production.py` → `gerber_check.py`(연결, 단락, 구멍 수, 외곽, 마스크, 페이스트)
- [ ] `cost.py <장 수>` 를 다시 조회로: 새로 붙는 비용 0, 전 품목 재고. 금액은 견적 화면과 비교하고 다르면 [docs/jlcpcb.md](../docs/jlcpcb.md) 를 고친다
- [ ] 주문 화면: 층 수, 1.6 mm, 1 oz(안쪽 0.5), Via Covering = Plugged, **Confirm Parts Placement = Yes**
- [ ] 4층 이상은 적층: 4층 JLC04161H-7628, 6층 JLC06161H-3313. 고를 수 없으면 기본값이 같은 것이다
- [ ] 6층은 HASL 이 안 된다(ENIG)
- [ ] 색과 표면 처리의 조합([docs/jlcpcb.md](../docs/jlcpcb.md))
- [ ] 미리보기에서 부품 방향(IC 1번, 다이오드, 커넥터)

## 5. 보드를 받은 뒤

- [ ] 전원만 넣고 전압과 전류, 발열
- [ ] 조립 불량과 방향이 틀린 부품을 적는다
- [ ] 측정값(잡음, 전압 강하, 신호)을 계산값과 비교한다
- [ ] 다른 보드에도 맞는 것을 골라 사용자에게 확인받고 이 저장소에 더한다
