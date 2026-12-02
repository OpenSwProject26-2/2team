# 설계 문서

처음 보는 사람은 **핵심 설계**부터 읽으면 됩니다. 모듈 사이의 데이터 형식은 [M00 데이터 계약](../contracts/M00_DATA_CONTRACT.md), 큰 결정은 [ADR](../adr/)에 있습니다.

## 핵심 설계

| 문서 | 내용 |
| --- | --- |
| [pipeline.md](pipeline.md) | 진입점 하나로 수요 → 후보(12종) → 배분(형평 기준) → M05 · M07 → 지표 · 파레토 → 내보내기 |
| [routegen-design.md](routegen-design.md) | 노선 생성기 설계: 목표 · 판정 기준 · 망 · 평가 · 지자체안 처리 · 결정 기록 |
| [routegen-data.md](routegen-data.md) | 노선 생성기 실행에 필요한 데이터와 구하는 법 |
| [simulator.md](simulator.md) | M05 셔틀 시뮬레이터와 독립 검증기 설계 |
| [m07-output-contract.md](m07-output-contract.md) | M05 → M07 출력 계약 |

## 평가와 독립 검증 (M07)

| 문서 | 내용 |
| --- | --- |
| [evaluation-protocol.md](evaluation-protocol.md) | 여러 운행안을 같은 조건에서 비교하는 절차 |
| [evaluation-decisions.md](evaluation-decisions.md) | 평가 · 독립 검증 의사결정 기록 |
| [evaluation-verifier.md](evaluation-verifier.md) | 독립 검증기 구현 기록: 재계산 알고리즘, 변조 검출 |
| [evaluation-data-inventory.md](evaluation-data-inventory.md) | 비교 평가 자료의 출처 · 확보 상태 · 라이선스 |

## 운영자 대시보드와 시민 길찾기

| 문서 | 내용 |
| --- | --- |
| [e2e-operator.md](e2e-operator.md) | 운영자 대시보드 전체 흐름: 입력 → 자동 조립 → 실행 → 곡선 → 확정 |
| [e2e-citizen-handoff.md](e2e-citizen-handoff.md) | 운영자 확정 → 시민 길찾기 반영 |
| [lab-pareto-panel.md](lab-pareto-panel.md) | 충족률 · 형평성 곡선 패널을 대시보드에 넣는 법 |
| [d-opensource-usage.md](d-opensource-usage.md) | 오픈소스 활용과 자체 구현 근거 |
| [d-opensource-map-stack.md](d-opensource-map-stack.md) | 지도 · 공간 분석 오픈소스 기술 검토 |
| [d-simulation-contract.md](d-simulation-contract.md) | 대시보드가 읽는 시뮬레이션 결과 계약 |
| [d-transport-demand-contract.md](d-transport-demand-contract.md) | 교통수단 제외 조건별 정류장 수요 계약 |

## 작업 기록 · 인수인계 (`docs/archive/`)

개발 중에 남긴 기록이라 [docs/archive](../archive/)로 옮겼습니다. 당시 상태를 적은 것이라 지금 코드와 다를 수 있습니다.

| 문서 | 내용 |
| --- | --- |
| [simulator-brief.md](../archive/simulator-brief.md) · [simulator-progress.md](../archive/simulator-progress.md) | M05 시뮬레이터 요약 · 진행 기록 |
| [routegen-v2.md](../archive/routegen-v2.md) | 노선 생성기 v2(통합 설계 문서로 옮김) |
| [d-operator-dashboard-plan.md](../archive/d-operator-dashboard-plan.md) | 운영자 대시보드 · 경로 서비스 개발 계획 |
| [d-operator-dashboard-handoff.md](../archive/d-operator-dashboard-handoff.md) | 운영자 지도 1차 로컬 구현 인수인계 |
| [d-dashboard-pr-handoff.md](../archive/d-dashboard-pr-handoff.md) | 운영자 대시보드 PR 인수인계 |
| [d-pareto-handoff.md](../archive/d-pareto-handoff.md) | 충족률–형평성 경계(파레토 곡선) 인수인계 |
| [d-next-steps-and-pr-plan.md](../archive/d-next-steps-and-pr-plan.md) | 구현 현황 · 후속 개발 및 PR 계획 |
| [d-dashboard-data-inventory.md](../archive/d-dashboard-data-inventory.md) | 운영자 지도 데이터 사용 내역 |
| [d-real-transit-demand.md](../archive/d-real-transit-demand.md) | 실제 교통 수요 연결 |
| [d-transit-data-integration.md](../archive/d-transit-data-integration.md) | 교통 데이터 로컬 연동 |
| [d-observed-time-window.md](../archive/d-observed-time-window.md) | 관측 시간대 07:30~09:00 |
| [d-scenario-reproducibility.md](../archive/d-scenario-reproducibility.md) | 합성 시나리오 재현과 외부 데이터 경계 |
| [d-simulation-service.md](../archive/d-simulation-service.md) | 운영자 · 시민 시뮬레이션 연동 |
| [d-bus-road-geometry-audit.md](../archive/d-bus-road-geometry-audit.md) | 버스 선형 · 파업 · 셔틀 데이터 점검 |
| [d-roadnet-route-geometry.md](../archive/d-roadnet-route-geometry.md) | 운영자 버스 선형에 RoadNet 경로 사용 |
| [d-roadnet-other-districts.md](../archive/d-roadnet-other-districts.md) | 다른 자치구 도로 선형과 역 번호 |
| [d-gbis-official-geometry.md](../archive/d-gbis-official-geometry.md) | 경기버스 공식 선형 연결 |
