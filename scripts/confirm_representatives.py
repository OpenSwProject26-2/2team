"""구마다 대표안(기본: 균형)을 골라 확정 묶음을 만든다. 곡선은 그 구의 가장 최근 끝난 실행(새로 돌린 결과)을 먼저 쓰고,
없으면 미리 계산된 결과(요인 실험)를 연다.

대시보드 "전체" 설정(미리 계산된 결과 열기) → 곡선 대표안 → 확정과 같은 코드(RunManager·ParetoStore·ConfirmStore)를 쓴다.
확정마다 시민 반영을 부르지 않고(구마다 빌드하면 오래 걸림), 끝에 --apply면 시민 서버에 반영을 한 번만 요청한다.
시민 쪽이 서울 전체 반영(apply-config scope = "seoul")이면 이 한 번에 모든 구의 셔틀이 들어간다.

  PYTHONPATH=src python3 scripts/confirm_representatives.py --local-paths config/local_paths.toml [--role 균형] [--gu guro ...] [--apply]
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import urllib.request
from pathlib import Path

from busstrike.api.d_confirm import ConfirmStore
from busstrike.api.d_geo import DataError
from busstrike.api.d_pareto import ParetoStore, representative_roles
from busstrike.api.d_runs import ALL_GU, RunManager
from busstrike.data.paths import load_paths

FALLBACK = ("균형", "탑승 우선", "형평 우선")


def pick(plans: list[dict], role: str) -> tuple[str, str] | None:
    roles = representative_roles(plans)
    for want in (role,) + tuple(r for r in FALLBACK if r != role):
        for pid, names in roles.items():
            if want in names.split("·"):
                return pid, want
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="구별 대표안 확정(미리 계산된 결과)")
    ap.add_argument("--local-paths", type=Path, default=Path("config/local_paths.toml"))
    ap.add_argument("--role", default="균형", choices=FALLBACK)
    ap.add_argument("--gu", nargs="*", default=list(ALL_GU))
    ap.add_argument("--force", action="store_true", help="같은 안이 이미 확정(CURRENT)돼 있어도 다시 확정")
    ap.add_argument("--apply", action="store_true", help="끝에 시민 서버 반영을 한 번 요청")
    args = ap.parse_args()
    paths = load_paths(args.local_paths)
    quiet = dataclasses.replace(paths, citizen_api="")           # 확정마다 반영 요청하지 않음
    runs = RunManager(paths, start_worker=False)
    pareto = ParetoStore(paths.pareto_root, runs=runs)
    cs = ConfirmStore(quiet, pareto, runs)
    done, last = [], None
    for gu in args.gu:
        try:
            done_runs = [r for r in runs.list(gu)["runs"] if r.get("state") == "done" and not r.get("precomputed")]
            if done_runs:
                run = done_runs[0]["run_id"]                     # 가장 최근에 끝난 새 실행
            else:
                pre = Path(paths.precomputed_root or "") / gu / "pareto.json"
                if not pre.is_file():
                    print(f"{gu}: 끝난 실행도, 미리 계산된 결과도 없음 — 건너뜀", flush=True)
                    continue
                doc = json.loads(pre.read_text(encoding="utf-8"))
                strike = float(doc.get("strike", 1.0))
                req = {"gu": gu, "fleet": doc["fleet"], "setting": "full", "source": "precomputed",
                       "eval_days": doc["eval_days"],
                       "strike": {"mode": "full"} if strike == 1.0 else {"mode": "ratio", "ratio": strike, "seed": 20261121}}
                run = runs.submit(req)["run_id"]
            curve = pareto.pareto(gu, run)
            chosen = pick(curve.get("plans") or [], args.role)
            if not chosen:
                print(f"{gu}: 대표안 없음 — 건너뜀", flush=True)
                continue
            plan_ref, role = chosen
            cur = cs.current(gu)
            if not args.force and cur.get("status") == "available" and cur.get("plan_ref") == plan_ref \
                    and cur.get("run_id") == run:
                print(f"{gu}: 이미 확정됨 {cur.get('confirm_id')} ({role} {plan_ref})", flush=True)
                done.append(gu)
                last = gu
                continue
            r = cs.confirm(gu, run, plan_ref)
            print(f"{gu}: 확정 {r['confirm_id']} ({role} {plan_ref})", flush=True)
            done.append(gu)
            last = gu
        except DataError as e:
            print(f"{gu}: 실패 — {e}", flush=True)
    print(f"확정 {len(done)}/{len(args.gu)}개 구", flush=True)
    if args.apply and paths.citizen_api and last:
        body = json.dumps({"gu": last, "confirm_id": cs.current(last).get("confirm_id")}).encode("utf-8")
        req = urllib.request.Request(f"{paths.citizen_api}/api/citizen-routing/apply", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            print("시민 반영 요청:", resp.status, resp.read().decode("utf-8")[:200], flush=True)
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())
