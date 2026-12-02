# config

운영자 대시보드 실행(입력 → 조립 → 파이프라인 → 곡선 → 확정)이 읽는 로컬 경로 설정입니다.

1. `local_paths.example.toml`을 `local_paths.toml`로 복사합니다.
2. 작업 폴더, 실행 결과 폴더, 확정 묶음 폴더를 PC에 맞게 고칩니다.
3. `PYTHONPATH=src python3 web/operator/serve.py --local-paths config/local_paths.toml`로 대시보드를 띄웁니다.

`local_paths.toml`은 PC마다 다르고 데이터 위치가 들어 있어 커밋하지 않습니다(`.gitignore`). 자세한 흐름은 [docs/design/e2e-operator.md](../docs/design/e2e-operator.md)에 있습니다.
