import csv
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))

from backend import route_shapes as rs  # noqa: E402
from backend.gtfs_adapter import read_feed, validate  # noqa: E402

FEED = REPO / "tests/fixtures/routing/gtfs_preview/normal"


class RouteShapesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.gtfs = self.root / "a.zip"
        with zipfile.ZipFile(self.gtfs, "w") as z:
            for f in FEED.iterdir():
                z.write(f, f.name)
        with zipfile.ZipFile(self.gtfs) as z:
            stops = {r["stop_id"]: r for r in csv.DictReader(io.TextIOWrapper(z.open("stops.txt"), "utf-8-sig"))}
            calls = list(csv.DictReader(io.TextIOWrapper(z.open("stop_times.txt"), "utf-8-sig")))
            trips = list(csv.DictReader(io.TextIOWrapper(z.open("trips.txt"), "utf-8-sig")))
        self.raw = self.root / "raw"
        self.raw.mkdir()
        trip = trips[0]
        seq = [c["stop_id"] for c in sorted((c for c in calls if c["trip_id"] == trip["trip_id"]),
                                            key=lambda c: int(c["stop_sequence"]))]
        # 정류장 사이에 살짝 벗어난 중간점을 끼운 "도로" 경로(첫 노선만)
        pts = []
        for a, b in zip(seq, seq[1:]):
            la, oa = float(stops[a]["stop_lat"]), float(stops[a]["stop_lon"])
            lb, ob = float(stops[b]["stop_lat"]), float(stops[b]["stop_lon"])
            pts += [[oa, la], [(oa + ob) / 2 + 0.0002, (la + lb) / 2]]
        last = stops[seq[-1]]
        pts.append([float(last["stop_lon"]), float(last["stop_lat"])])
        (self.raw / f"{trip['route_id']}.json").write_text(json.dumps(pts))
        self.route = trip["route_id"]

    def tearDown(self):
        self.tmp.cleanup()

    def test_matched_route_gets_road_shape_and_others_stop_lines(self):
        out = self.root / "b.zip"
        res = rs.add(self.gtfs, self.raw, out)
        self.assertGreaterEqual(res["trips_shaped"], 1)
        self.assertEqual(res["routes_shaped"], 1)
        unpacked = self.root / "b"
        with zipfile.ZipFile(out) as z:
            z.extractall(unpacked)
        stats = validate(read_feed(unpacked))          # 모든 운행에 shape_id가 있어야 통과
        self.assertTrue(stats["shapes"])
        trips = list(csv.DictReader((unpacked / "trips.txt").open(encoding="utf-8")))
        self.assertTrue(all(t["shape_id"] for t in trips))
        self.assertTrue(any(t["shape_id"] == self.route for t in trips))

    def test_far_path_is_not_used(self):
        (self.raw / f"{self.route}.json").write_text(json.dumps([[127.2, 37.7], [127.21, 37.71]]))
        res = rs.add(self.gtfs, self.raw, self.root / "c.zip")
        self.assertEqual(res["trips_shaped"], 0)


if __name__ == "__main__":
    unittest.main()
