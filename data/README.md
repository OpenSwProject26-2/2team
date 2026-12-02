# data

이 폴더에는 데이터를 넣지 않습니다. 공개 저장소이고, 교통카드 자료는 개인 이동 내역이기 때문입니다.

| 넣지 않는 것 | 대신 넣는 것 |
| --- | --- |
| 원시 이용 내역 `VW_KSCC_*.csv`, 카드 식별자 `TRCR_ID` | 정류장 · 노선 단위로 집계한 결과의 재생성 방법 |
| 인증키(공공데이터포털 등) | 환경 변수 이름과 재발급 방법 |
| `raw/`, `data/processed/`, `*.zip` | 출처 URL · 수집일 · 라이선스 표시 |
| 실제 데이터로 만든 테스트 입력 | 합성 fixture(`tests/<모듈>/fixtures/`) |

데이터는 저장소 밖 작업 폴더에 두고 경로는 [config/local_paths.toml](../config/README.md)로 알려 줍니다. 필요한 자료와 출처는 [docs/design/routegen-data.md](../docs/design/routegen-data.md), [docs/design/evaluation-data-inventory.md](../docs/design/evaluation-data-inventory.md), [citizen-routing/docs/data-requirements.md](../citizen-routing/docs/data-requirements.md)에 있습니다.
