# baram-pcb-kit

BARAM 보드를 만들면서 배운 것을 모은 저장소입니다. 회로도와 PCB 를 그릴 때의 규칙, 마음에 안 들었던 패턴과 고친 모양, 그것을 잡아내는 검사 도구, 확인된 회로와 부품이 있습니다. 새 보드는 여기서 시작하고, 새로 배운 것은 여기로 돌아옵니다.

EasyEDA Pro 와 JLCPCB(부품 조립 포함)를 기준으로 합니다. 2층과 4층은 만든 보드에서 나온 것이고, 6층은 JLCPCB 사양을 보고 넣은 기본값입니다.

## 쓰는 법

Claude Code 에게 이렇게 말하면 됩니다.

> baram-pcb-kit 저장소 참조해서 작업해줘

새 보드의 `CLAUDE.md` 에 아래 한 줄이 있으면 이 말도 필요 없습니다. `kit.py new` 로 시작하면 자동으로 들어갑니다.

> 회로도·PCB 작업 전에 `../baram-pcb-kit/CLAUDE.md` 를 읽고 따른다. 없으면 https://github.com/chcbaram/baram-pcb-kit 를 받는다.

## 무엇이 어디에 있나

| 할 일 | 볼 것 |
|---|---|
| 새 보드 시작 | [checklists](checklists/README.md) 1단계, `python3 kit.py new <보드 저장소>` |
| 층 수 정하기 | [rules/layers.md](rules/layers.md) |
| 회로도 | [rules/schematic.md](rules/schematic.md), [circuits](circuits/README.md) |
| 부품 배치 | [rules/placement.md](rules/placement.md), [lessons](lessons/README.md) |
| 배선 | [rules/routing.md](rules/routing.md), [lessons](lessons/README.md) |
| 배선기 고르기와 개선 | [docs/router.md](docs/router.md), [tests/route](tests/route) |
| 실크 | [rules/silk.md](rules/silk.md) |
| 부품 고르기 | [rules/parts.md](rules/parts.md), [circuits](circuits/README.md) |
| 비용이 늘 것 미리 보기 | [도구의 비용 절](tools/easyeda/README.md#비용), [docs/jlcpcb.md](docs/jlcpcb.md) |
| 발주 | [checklists](checklists/README.md) 4단계, [docs/jlcpcb.md](docs/jlcpcb.md) |
| 도구 쓰는 법 | [tools/easyeda/README.md](tools/easyeda/README.md), [docs/easyeda-api.md](docs/easyeda-api.md) |
| 예제 | [tests/baram-dac](tests/baram-dac) (4층, 부품 172개). 2층과 6층은 부품 3개짜리 [mini-2layer](tests/mini-2layer), [mini-6layer](tests/mini-6layer) |

## 공용 저장소를 고치면 다른 보드가 깨지지 않나

깨지지 않습니다. 문서와 도구를 다르게 다룹니다.

- **규칙·사례·점검표**는 읽기만 하므로 항상 최신 것을 봅니다.
- **도구**는 보드를 시작할 때 그 보드 저장소로 복사합니다. 복사한 버전은 `tools/easyeda/kit.lock.json` 에 남습니다. 여기를 고쳐도 이미 만든 보드는 그대로입니다.
- 새 도구가 필요한 보드만 `kit.py diff` 로 차이를 보고 `kit.py update` 로 가져옵니다. 그 보드에서 고친 파일은 덮어쓰지 않습니다.

## 보드마다 다른 점은 어디에 두나

| 차이 | 두는 곳 |
|---|---|
| 값만 다름(크기, 이름, 전원 영역, 전류) | 보드의 `board.json`, `layout.py`, `plan.py`, `expect.py` |
| 그 보드에만 있는 검사 | `layout.py`, `plan.py` 의 `CHECKS` 에 함수로. 공용 도구가 불러 준다 |
| 도구 자체를 고쳐야 함 | 먼저 그 보드의 복사본에서 고친다. 두 번째 보드에도 필요하면 기본값이 꺼진 항목으로 여기에 넣는다 |

여기의 도구를 고치면 `python3 tests/run.py` 를 돌립니다. 예제 보드의 결과가 전과 달라지면 알려 줍니다.

## 배운 것이 쌓이는 방식

1. 보드를 하는 동안 지적받은 것과 손으로 고친 선을 그 보드의 `docs/changes.md` 에 적는다.
2. 보드가 끝나면 다른 보드에도 맞는 것만 고른다. 검사할 수 있으면 도구에, 눈으로 볼 것은 사례에, 나머지는 규칙에 넣는다.
3. 보드를 받아 본 뒤 조립 불량과 측정 결과를 더한다.

규칙은 짧게 둡니다. 한 보드에서만 맞는 결정은 그 보드의 `docs/` 에 남깁니다.

## 만든 보드

[baram-dac](https://github.com/chcbaram/baram-dac), [baram-hpm-jtag](https://github.com/chcbaram/baram-hpm-jtag), [baram-ecat-h6e](https://github.com/chcbaram/baram-ecat-h6e), [baram-ftdi-jtag](https://github.com/chcbaram/baram-ftdi-jtag)

## 라이선스

[MIT](LICENSE)
