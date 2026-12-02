# 대체로

**수요 기반 버스 파업 대체교통 최적화 서비스**

버스 파업 때 자치구가 투입하는 대체 셔틀의 노선과 배차를 교통카드 수요로 설계하고, 운행 전에 시뮬레이션과 독립 검증으로 평가한 뒤, 확정한 안을 시민 길찾기까지 연결하는 서비스입니다.

2026-2 공개SW프로젝트 2팀 · 이기호(팀장), 류도형, 오병찬, 정회윤

> 이 저장소의 수치와 운행안은 **시뮬레이션 결과**입니다. 실제 운행 성과나 안전성을 검증한 것이 아닙니다. 자세한 내용은 [결과를 읽을 때](#결과를-읽을-때)를 봅니다.

## 왜 만들었나

서울 시내버스 파업 때 자치구는 전세버스로 무료 셔틀을 운행합니다. 그러나 노선은 짧은 시간에 담당자가 정해 왔고, 배차가 20분을 넘는 노선이 많았으며, 그 안이 몇 명을 태우고 어느 동네를 놓치는지 운행 전에 알 방법이 없었습니다. 시민은 셔틀이 있는지, 어디로 가는지 알기 어려웠습니다.

<대체로>는 다음을 한 흐름으로 묶습니다.

1. **노선 설계**: 교통카드 기록으로 파업 노선 승객 중 남은 버스로 갈 수 없는 수요를 추정하고, 같은 셔틀 대수로 후보 운행안을 여러 개 만듭니다.
2. **운행 전 평가**: 승객 단위 시뮬레이터로 운행해 보고, 결과를 별도의 독립 검증기로 다시 계산합니다.
3. **운영자 선택**: 충족률과 형평성의 파레토 곡선 위에서 담당자가 안을 고르고 확정합니다.
4. **시민 안내**: 확정한 셔틀을 GTFS로 바꿔 길찾기에 반영하고, 평소 · 파업(셔틀 없음) · 파업(셔틀 투입) 세 경우의 경로를 나란히 보여 줍니다.

## 화면

**운영자 대시보드** · 충족률–형평성 곡선에서 안을 고르고 확정

![운영자 대시보드](docs/images/operator-dashboard.png)

**시민 길찾기** · 첫 화면과 상황별 경로 비교(항동우남퍼스트빌 → 온수역: 평소 14분, 파업 때 셔틀 없음 32분, <대체로> 셔틀 18분)

![시민 길찾기](docs/images/citizen-routing.png)

| 서비스 | 주소 |
| --- | --- |
| 운영자 대시보드 | https://op-52-78-139-112.sslip.io/simulation (로그인 필요, 평가용 계정은 eClass 제출본에 기재) |
| 시민 길찾기 | https://map-52-78-139-112.sslip.io/ |
| 시연 영상 | [Google Drive](https://drive.google.com/file/d/1cj6a3I3ILfnRf9A8SDwhRDoPNSqg-J_t/view?usp=sharing) · [Doc/시연영상.mp4](Doc/시연영상.mp4) |

최종 보고서와 발표자료는 [Doc/](Doc/)에 있습니다.

## 주요 결과

서울 25개 구에서 지자체 발표안, 범용 AI안(구마다 5회), <대체로>를 **같은 셔틀 대수**, **같은 채점기**, **설계에 쓰지 않은 검증 기간(2026-11-02~06) 수요**로 채점했습니다.

| 지표 | 결과 |
| --- | --- |
| 수요 충족률 | 25개 구 모두 지자체안보다 높음. 구별 중앙값 15.1% → 36.8% (2.1배, +17.4%p) |
| 형평성(역 800m 밖 연결) | 23개 구에서 높고 강북 · 중구는 동률. 중앙값 +6.7%p |
| 배차 20분 초과 노선 | <대체로> 0개 / 지자체안 17개 구 61개 노선 |
| 범용 AI 자체 추정 | 125개 안 모두 독립 채점보다 높게 추정(중앙값 1.30배) |

불리한 결과도 있습니다. 만차로 인한 탑승 거절률은 <대체로> 평균 10.0%로 지자체안(7.7%)보다 높습니다. 형평성은 20개 구에서 범용 AI안(5회 평균)이 더 높았습니다. 그래서 한 가지 안이 아니라 곡선을 보여 주고 담당자가 목표에 맞게 고르게 했습니다.

## 구조

```text
교통카드 · GTFS · OSM
        │
        ▼
 수요 추정 ─▶ 노선 생성(12종) ─▶ 차량 배분(형평성 하한) ─▶ 시뮬레이터(M05) ─▶ 독립 검증기(M07)
                                                                                │
                                              파레토 곡선 · 운행안 비교 ◀─────────┘
                                                        │ 운영자 확정
                                                        ▼
                                      셔틀 GTFS ─▶ OpenTripPlanner ─▶ 시민 길찾기
```

| 폴더 | 내용 |
| --- | --- |
| `src/busstrike/planning` | 노선 후보 생성과 차량 배분 |
| `src/busstrike/sim` | 승객 단위 운행 시뮬레이터(M05) |
| `src/busstrike/evaluation` | 지표 계산과 독립 검증기(M07) |
| `src/busstrike/pipeline` | 수요 → 생성 → 배분 → 평가 → 곡선 → 내보내기 진입점 |
| `src/busstrike/api` | 운영자 대시보드 서버 API, 실행 대기열 |
| `src/busstrike/routing` · `citizen-routing/` | 시민 길찾기(GTFS 변환, OTP 연동, 화면) |
| `web/operator` | 운영자 대시보드 화면 |
| `web/lab` | 노선 실험실 화면 |
| `experiments/` | 구로구 실험, 25개 구 지역 빌드, 실험 보고서([안내](experiments/README.md)) |
| `tests/` | 모듈별 테스트 |
| `docs/` | 데이터 계약, 설계 결정 기록, 설계 문서([목록](docs/design/README.md)), 개발 기록(`docs/archive`) |
| `config/` | 로컬 데이터 경로 설정 예시([안내](config/README.md)) |
| `Doc/` | 최종 보고서(공개본), 최종 발표자료, 시연 영상 |

## 빠른 시작

Python 3.10 이상. 핵심 패키지는 표준 라이브러리만 씁니다.

```bash
pip install -e .
python3 -m unittest discover -s tests -t .
python3 -m unittest discover -s citizen-routing/tests -p "test_*.py"
```

저장소의 합성 fixture만으로 테스트를 돌릴 수 있습니다. 실제 서울 데이터로 노선을 만들고 화면을 띄우려면 저장소 밖에 데이터를 준비해야 합니다([데이터](#데이터)).

| 하려는 일 | 명령 | 안내 |
| --- | --- | --- |
| 파이프라인 실행 | `PYTHONPATH=src python3 -m busstrike.pipeline --gu guro --fleet 11 --algos all ...` | [docs/design/pipeline.md](docs/design/pipeline.md) |
| 독립 검증 | `python3 -m busstrike.evaluation.verify <실행 결과 폴더>` | [src/busstrike/evaluation/README.md](src/busstrike/evaluation/README.md) |
| 운영자 대시보드 | `PYTHONPATH=src python3 web/operator/serve.py --local-paths config/local_paths.toml` | [docs/design/e2e-operator.md](docs/design/e2e-operator.md), [web/README.md](web/README.md) |
| 시민 길찾기 | OTP 그래프 빌드 후 시민 API 실행 | [citizen-routing/README.md](citizen-routing/README.md) |

## 데이터

| 자료 | 출처 | 저장소 |
| --- | --- | --- |
| 교통카드 이용 기록 | 서울 열린데이터광장 교통카드이용정보, T Data(티머니) | **넣지 않음**(개인 이동 내역) |
| 정류장별 노선별 승차 인원, 구간 평균 운행시간 | 서울 열린데이터광장 | 넣지 않음 |
| 경기버스 노선 · 선형, 이용객 수 | 경기도 버스노선 조회 API, 경기도교통정보센터 | 넣지 않음 |
| 병의원 · 전통시장 위치 | 건강보험심사평가원, 행정안전부(공공데이터포털) | 넣지 않음 |
| 도로망 · 자치구 경계 | OpenStreetMap | 넣지 않음 |

원시 교통카드 자료(`VW_KSCC_*.csv`), 카드 식별자, 인증키, `raw/` · `data/processed/` · `*.zip`은 커밋하지 않습니다. 자세한 규칙은 [data/README.md](data/README.md)에 있습니다.

## 사용한 공개SW

| 이름 | 라이선스 | 쓴 곳 | 사용 방식 |
| --- | --- | --- | --- |
| MapLibre GL JS 6.18.0 | BSD-3-Clause | 대시보드 · 시민 화면 지도 | `vendor/`에 포함, 라이선스 파일 동봉 |
| OpenFreeMap | MIT(코드), ODbL(지도 데이터) | 배경 지도 | 외부 타일 서비스 호출, 출처 표시 |
| OpenStreetMap | ODbL 1.0 | 도로망, 자치구 경계 | 데이터를 받아 가공, 화면에 출처 표시 |
| OpenTripPlanner 2.10.0 | LGPL-3.0 | 시민 길찾기 경로 탐색 | 수정하지 않고 별도 서버(Docker)로 실행 |
| OSRM | BSD-2-Clause | 서울 버스 노선 선형 추정 | 경로 탐색 서버에 요청 |
| Overpass API | AGPL-3.0 | OSM 도로망 수집 | 공개 서버에 질의 |

## 결과를 읽을 때

- 수요는 평상시 교통카드 기록입니다. 파업 날 재택이나 택시 전환은 반영하지 않았습니다.
- 대기 한도와 배차 상한 20분은 공식 기준이 아니라 팀이 정한 기준입니다. 8개 구를 30분으로 다시 채점해도 지자체안 순위는 바뀌지 않았습니다.
- 범용 AI는 구마다 5회만 실행했습니다.
- 비교에는 독립 검증기를 통과한 실행만 썼습니다.

## 함께 작업하기

브랜치 · 커밋 · PR 형식은 [CONTRIBUTING.md](CONTRIBUTING.md), 행동 강령은 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)를 따릅니다.

| 이름 | 역할 |
| --- | --- |
| 이기호 | 팀장 · 알고리즘 검증과 비교 평가 |
| 오병찬 | 알고리즘 설계와 실험 |
| 정회윤 | 데이터 가공과 분석 · 회의록 |
| 류도형 | 운영자 대시보드와 시민 화면 |

## 라이선스

코드는 [MIT License](LICENSE)를 따릅니다. 포함한 공개SW와 지도 데이터는 각자의 라이선스를 따릅니다(위 표).
