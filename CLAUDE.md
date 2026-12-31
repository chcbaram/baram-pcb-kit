# baram-pcb-kit

BARAM 보드들이 함께 쓰는 규칙·사례·도구다. 이 저장소를 참조하라는 말을 들으면 아래 순서로 한다.

## 보드 작업 전에

1. 지금 할 일의 규칙을 읽는다. 회로도 `rules/schematic.md`, 배치 `rules/placement.md`, 배선 `rules/routing.md` 와 `rules/layers.md`(2·4·6층), 실크 `rules/silk.md`, 부품 `rules/parts.md`.
2. 배치·배선 전에는 `lessons/README.md` 의 그림도 본다. 같은 모양을 다시 만들지 않는다.
3. 회로를 새로 그리기 전에 `circuits/README.md` 에 확인된 것이 있는지 본다.
4. 단계가 바뀔 때 `checklists/README.md` 의 그 단계를 확인한다.
5. EasyEDA 를 다룰 때는 `docs/easyeda-api.md` 와 `tools/easyeda/README.md`.
6. 배선기를 고르거나 고칠 때는 `docs/router.md`. 버전마다의 점수, 이미 해 본 것, 다음에 할 일이 있다.
7. **비용은 미리 본다.** 회로도 뒤, 배선 전, 배선 뒤, 발주 전에 `cost.py` 를 돌린다. 새로 비용이 붙는 것이 나오면 진행하기 전에 무엇이, 왜, 얼마쯤인지와 피하는 방법을 사용자에게 묻는다. 받아들인 것은 `board.json` 의 `cost_ok` 에 적는다.

보드 저장소의 `CLAUDE.md` 와 사용자의 말이 여기 규칙보다 우선한다. 다르면 보드 쪽을 따르고 무엇이 다른지 알려 준다.

## 새 보드

`python3 kit.py new <보드 저장소>` 로 도구와 문서 양식을 복사하고 `board.json` 을 채운다. 도구는 보드의 복사본을 쓴다. 이 저장소의 도구를 보드에서 바로 실행하지 않는다.

## 배운 것을 더할 때

- 보드를 하는 동안 사용자의 지적, 손으로 고친 선의 전후를 그 보드의 `docs/changes.md` 에 적어 둔다.
- 보드가 끝나면 여기 넣을 것을 골라 **사용자에게 확인받고** 넣는다. 검사할 수 있는 것은 도구, 그림이 있어야 아는 것은 `lessons/`, 나머지는 `rules/` 한 줄.
- 규칙 파일은 한 화면을 넘기지 않는다. 늘어나면 합치거나 뺀다. 한 보드에서만 맞는 결정은 넣지 않는다.
- 도구를 고치면 `python3 tests/run.py`. 결과가 달라지면 이유를 확인한 뒤에만 `--save`.
- 배선기를 고치면 새 버전 파일로 두고 `tests/route/bench.py` 로 전후를 재고 `tests/route/full.py` 를 통과시킨 뒤 `docs/router.md` 에 적는다. 한 보드라도 나빠지면 기본값으로 삼지 않는다.
- 이미 만든 보드의 도구를 마음대로 갱신하지 않는다. `kit.py diff` 로 보여 주고 물어본다.

## 주의

- 공개 저장소다. 집 폴더 경로, 메일, EasyEDA 계정 uuid, 공개하지 않은 보드의 내용을 넣지 않는다.
- 커밋·푸시는 요청이 있을 때만. 커밋 메시지와 PR 에 Claude 서명을 넣지 않는다.
