"""서울 전체 반영(scope = "seoul"): 파업 그래프 하나에 25개 구를 함께 넣는다.

- 파업 노선: 25개 구 시나리오 틀(apply-config `strike_templates`, `{gu}` 자리표시)의 strike_route_ids 합
  + 확정 묶음 시나리오의 strike_route_ids. A GTFS route_id와 정확히 같은 것만 뺀다.
- 셔틀: 확정(CURRENT)이 있는 모든 구의 셔틀 GTFS를 구 이름을 붙여(guro-r01) 하나로 합친다.
  새 안을 확정하면 그 구 묶음만 바뀌고 다른 구는 그대로 다시 들어간다.
- 확정이 하나도 없으면 셔틀 없이 서울 전체 파업 노선만 뺀 그래프를 만든다("미리 반영").
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

from .gtfs_adapter import ID_FIELDS, encode, read_feed, rows

ALL_GUS = ("dobong", "dongdaemun", "dongjak", "eunpyeong", "gangbuk", "gangdong", "gangnam", "gangseo", "geumcheon",
           "guro", "gwanak", "gwangjin", "jongno", "jung", "jungnang", "mapo", "nowon", "seocho", "seodaemun",
           "seongbuk", "seongdong", "songpa", "yangcheon", "yeongdeungpo", "yongsan")
GU_NAMES = {"dobong": "도봉", "dongdaemun": "동대문", "dongjak": "동작", "eunpyeong": "은평", "gangbuk": "강북",
            "gangdong": "강동", "gangnam": "강남", "gangseo": "강서", "geumcheon": "금천", "guro": "구로", "gwanak": "관악",
            "gwangjin": "광진", "jongno": "종로", "jung": "중", "jungnang": "중랑", "mapo": "마포", "nowon": "노원",
            "seocho": "서초", "seodaemun": "서대문", "seongbuk": "성북", "seongdong": "성동", "songpa": "송파",
            "yangcheon": "양천", "yeongdeungpo": "영등포", "yongsan": "용산"}
PLAN_ID = "seoul-shuttles"
REVISION = 1
# 구 이름을 붙일 ID(정류장 ID는 서울 공통이라 그대로 둔다)
PREFIXED = {"route_id", "trip_id", "service_id", "shape_id", "block_id", "agency_id"}


def template_strike_ids(pattern: str | None, gu: str) -> set[str]:
    """그 구 시나리오 틀의 파업 노선(틀이 여럿이면 첫 파일 — 대수만 다르고 파업 노선은 같다)."""
    if not pattern:
        return set()
    files = sorted(glob.glob(pattern.replace("{gu}", gu)))
    if not files:
        return set()
    return set(json.loads(Path(files[0]).read_text(encoding="utf-8-sig")).get("strike_route_ids") or [])


def _fill_missing_shapes(merged: dict) -> None:
    """어떤 구는 모양이 있고 어떤 구는 없으면, 모양 없는 운행에 정류장을 잇는 모양을 넣는다
    (shapes.txt가 있으면 모든 운행에 shape_id가 있어야 GTFS 검사를 통과한다)."""
    if "shapes.txt" not in merged:
        return
    trip_fields, trips = merged["trips.txt"]
    missing = [t for t in trips if not t.get("shape_id")]
    if not missing:
        return
    if "shape_id" not in trip_fields:
        trip_fields.append("shape_id")
    coords = {r["stop_id"]: (r["stop_lat"], r["stop_lon"]) for r in merged["stops.txt"][1]}
    calls: dict[str, list] = {}
    for r in merged["stop_times.txt"][1]:
        calls.setdefault(r["trip_id"], []).append((int(r["stop_sequence"]), r["stop_id"]))
    shape_fields, shapes = merged["shapes.txt"]
    made: dict[tuple, str] = {}
    for t in missing:
        pattern = tuple(s for _, s in sorted(calls.get(t["trip_id"], [])))
        if pattern not in made:
            made[pattern] = f"{t['route_id']}-stops-{len(made) + 1}"
            for n, stop in enumerate(pattern):
                lat, lon = coords[stop]
                shapes.append({"shape_id": made[pattern], "shape_pt_lat": lat, "shape_pt_lon": lon, "shape_pt_sequence": str(n)})
        t["shape_id"] = made[pattern]


def merge_exports(parts: dict[str, Path], output: Path) -> dict:
    """구별 셔틀 GTFS 폴더를 ID에 구 이름을 붙여 하나로 합친다. 정류장은 stop_id로 합친다."""
    merged: dict[str, tuple[list[str], list[dict]]] = {}
    seen_stops: set[str] = set()
    for gu, folder in sorted(parts.items()):
        tables = read_feed(folder)
        for name, blob in tables.items():
            if name == "feed_info.txt":
                continue
            fields, values = rows(tables, name)
            mapping = ID_FIELDS.get(name, {})
            out = []
            for row in values:
                row = dict(row)
                for field, id_type in mapping.items():
                    if id_type in PREFIXED and row.get(field):
                        row[field] = f"{gu}-{row[field]}"
                if name == "stops.txt":
                    if row["stop_id"] in seen_stops:
                        continue
                    seen_stops.add(row["stop_id"])
                if name == "routes.txt":
                    row["route_short_name"] = f"{GU_NAMES.get(gu, gu)} {row.get('route_short_name') or ''}".strip()
                    if "route_long_name" in row:
                        row["route_long_name"] = f"{GU_NAMES.get(gu, gu)}구 {row['route_long_name']}".strip()
                out.append(row)
            if name in merged:
                old_fields, old_values = merged[name]
                for f in fields:
                    if f not in old_fields:
                        old_fields.append(f)
                old_values.extend(out)
            else:
                merged[name] = (list(fields), out)
    _fill_missing_shapes(merged)
    tables = {name: encode(fields, values) for name, (fields, values) in merged.items()}
    tables["feed_info.txt"] = encode(["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_version"],
                                     [{"feed_publisher_name": "busstrike operator confirms",
                                       "feed_publisher_url": "https://github.com/OpenSwProject26-2/2team",
                                       "feed_lang": "ko", "feed_version": f"{PLAN_ID}@{REVISION}"}])
    output.mkdir(parents=True, exist_ok=True)
    for name, blob in tables.items():
        (output / name).write_bytes(blob)
    return {"gus": sorted(parts), "routes": len(merged.get("routes.txt", ([], []))[1]),
            "trips": len(merged.get("trips.txt", ([], []))[1])}
