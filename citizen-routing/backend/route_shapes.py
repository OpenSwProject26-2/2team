"""A GTFS(서울 버스)에 실제 도로 노선 모양(shapes.txt)을 붙인다.

1) fetch: 서울시 버스노선 경로 API(getRoutePath)로 노선별 경로를 받아 <raw>/<route_id>.json([[lon, lat], ...])에 둔다.
   키는 환경변수 SEOUL_BUS_API_KEY에서만 읽고 파일·출력에 남기지 않는다(이 API는 http로만 응답한다).
     py -3 -B -m backend.route_shapes fetch <A gtfs.zip> <raw 폴더>
2) add: 운행 패턴(정류장 순서)마다 모든 정류장이 경로에서 80m 안에 있고 경로를 따라 앞으로만 맞으면
   shape_id = route_id. 못 맞추면 정류장을 잇는 모양을 넣는다(shapes.txt가 있으면 모든 운행에 shape_id가 필요).
   순환 노선은 경로를 두 바퀴 이어 시작점이 어디든 맞춘다. 원래 표는 그대로 두고 trips.txt에 shape_id만 더한다.
     py -3 -B -m backend.route_shapes add <A gtfs.zip> <raw 폴더> <새 gtfs.zip> <보고 json>
새 zip을 prepare_modes --existing에 넣고 일반·파업 그래프를 다시 빌드하면 시민 화면의 버스 선이 도로를 따른다.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

API = "http://ws.bus.go.kr/api/rest/busRouteInfo/getRoutePath"
TOL_M = 80.0


def _read(z: zipfile.ZipFile, name: str) -> list[dict]:
    return list(csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8-sig")))


def fetch(gtfs: Path, out: Path, key: str, pause_s: float = 0.1) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(gtfs) as z:
        routes = _read(z, "routes.txt")
    ok, missing = 0, []
    for r in routes:
        rid = r["route_id"]
        target = out / f"{rid}.json"
        if target.exists():
            ok += 1
            continue
        url = API + "?" + urllib.parse.urlencode({"serviceKey": key, "busRouteId": rid})
        root = None
        for attempt in range(3):
            try:
                body = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "citizen-route-shapes"}),
                                              timeout=30).read()
                root = ET.fromstring(body)
                break
            except Exception:  # noqa: BLE001 — 재시도 후 없음으로 남긴다(키가 들어간 주소는 출력하지 않음)
                time.sleep(2 + 3 * attempt)
        pts = [[float(i.findtext("gpsX")), float(i.findtext("gpsY"))] for i in (root.findall(".//itemList") if root is not None else [])]
        if len(pts) >= 2:
            target.write_text(json.dumps(pts), encoding="utf-8")
            ok += 1
        else:
            missing.append(rid)
        time.sleep(pause_s)
    return {"routes": len(routes), "fetched": ok, "missing": missing}


def _xy(lon: float, lat: float) -> tuple[float, float]:
    return lon * 111320 * math.cos(math.radians(37.55)), lat * 110574


def _match(points: list[tuple[float, float]], line: list[tuple[float, float]], tol: float) -> bool:
    """정류장들을 경로 위에서 앞으로만 나아가며 tol 안에 맞춘다."""
    pos = 0.0
    for px, py in points:
        found = None
        for i in range(int(pos), len(line) - 1):
            (ax, ay), (bx, by) = line[i], line[i + 1]
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
            if i + t < pos - 1e-9:
                continue
            if math.hypot(px - ax - t * dx, py - ay - t * dy) <= tol:
                found = i + t
                break
        if found is None:
            return False
        pos = found
    return True


def add(gtfs: Path, raw: Path, dst: Path, tol: float = TOL_M) -> dict:
    with zipfile.ZipFile(gtfs) as z:
        stop_rows = _read(z, "stops.txt")
        trips = _read(z, "trips.txt")
        calls = defaultdict(list)
        for r in _read(z, "stop_times.txt"):
            calls[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"]))
        other = {n: z.read(n) for n in z.namelist() if n not in ("trips.txt", "shapes.txt")}
    lonlat = {r["stop_id"]: (float(r["stop_lon"]), float(r["stop_lat"])) for r in stop_rows}
    xy = {k: _xy(*v) for k, v in lonlat.items()}
    paths = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in raw.glob("*.json")}
    lines = {rid: [_xy(lon, lat) for lon, lat in pts] for rid, pts in paths.items()}
    ok_pattern: dict[tuple, bool] = {}
    fallback: dict[tuple, str] = {}
    fb_lines: dict[str, list] = {}
    shaped = 0
    for t in trips:
        rid = t["route_id"]
        pat = tuple(s for _, s in sorted(calls[t["trip_id"]]))
        key = (rid, pat)
        if key not in ok_pattern:
            line = lines.get(rid)
            pts = [xy[s] for s in pat]
            ok_pattern[key] = bool(line and len(pat) >= 2 and (_match(pts, line, tol) or _match(pts, line + line[1:], tol)))
        if ok_pattern[key]:
            t["shape_id"] = rid
            shaped += 1
        else:
            if key not in fallback:
                fallback[key] = f"{rid}-stops-{len(fallback) + 1}"
                fb_lines[fallback[key]] = [lonlat[s] for s in pat]
            t["shape_id"] = fallback[key]
    used = sorted({t["shape_id"] for t in trips if t["shape_id"] in paths})
    sh = io.StringIO()
    w = csv.writer(sh, lineterminator="\n")
    w.writerow(["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence"])
    for rid in used:
        pts = paths[rid]
        for n, (lon, lat) in enumerate(pts + pts[1:]):      # 두 바퀴(순환 노선 시작점 맞춤용)
            w.writerow([rid, f"{lat:.6f}", f"{lon:.6f}", n])
    for sid in sorted(fb_lines):
        for n, (lon, lat) in enumerate(fb_lines[sid]):
            w.writerow([sid, f"{lat:.6f}", f"{lon:.6f}", n])
    tr = io.StringIO()
    dw = csv.DictWriter(tr, fieldnames=list(trips[0].keys()), lineterminator="\n")
    dw.writeheader()
    dw.writerows(trips)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in other.items():
            z.writestr(name, data)
        z.writestr("trips.txt", tr.getvalue())
        z.writestr("shapes.txt", sh.getvalue())
    return {"routes": len({t["route_id"] for t in trips}), "routes_with_path": len(paths),
            "routes_shaped": len(used), "patterns": len(ok_pattern), "patterns_ok": sum(ok_pattern.values()),
            "trips": len(trips), "trips_shaped": shaped, "fallback_shapes": len(fb_lines)}


def main() -> None:
    parser = argparse.ArgumentParser(description="A GTFS에 실제 도로 노선 모양 붙이기")
    sub = parser.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("gtfs", type=Path)
    f.add_argument("raw", type=Path)
    a = sub.add_parser("add")
    a.add_argument("gtfs", type=Path)
    a.add_argument("raw", type=Path)
    a.add_argument("out", type=Path)
    a.add_argument("report", type=Path)
    args = parser.parse_args()
    if args.cmd == "fetch":
        key = os.environ.get("SEOUL_BUS_API_KEY")
        if not key:
            parser.error("환경변수 SEOUL_BUS_API_KEY가 필요합니다.")
        print(json.dumps(fetch(args.gtfs, args.raw, key), ensure_ascii=False))
    else:
        result = add(args.gtfs, args.raw, args.out)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
