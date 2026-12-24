import json
import unittest
from pathlib import Path

from designs import fixtures


class RoomPlans(unittest.TestCase):
    def test_bad_routes(self):
        for rows in [
            ["L@.", "CCC", "MM~"],  # Unreachable rear
            ["L@.", ".~.", "M.."],  # Half a mattress
            ["L@.", "CCC", ".MM"],
            ["L@C", "CCC", ".~.", "MM."],
            ["L@.", "...", ".~C", "MMC"],  # Corner crate boxed in
            ["L@.", "A~.", "MM."],  # Cabinet without backing
        ]:
            with self.subTest(rows=rows), self.assertRaises(AssertionError):
                fixtures(dict(key="test", plan=rows, rug=6))

    def test_unique_physical_plans(self):
        vehicles = json.loads((Path(__file__).resolve().parents[1]/"vehicles.json").read_text())
        plans = [v for v in vehicles if "plan" in v]
        geometry = set()
        for v in plans:
            # Even stripped of colour, decoration and object names, circulation differs.
            shape = tuple("".join("." if c in ".~@" else "#" for c in row) for row in v["plan"])
            self.assertNotIn(shape, geometry, v["key"])
            geometry.add(shape)
        self.assertEqual(len(geometry),35)

    def test_furniture_pairs(self):
        for code in ("BM","BG","BH","BW"):
            with self.subTest(pair=code), self.assertRaises(AssertionError):
                fixtures(dict(key="test",plan=["L@.",".~.",code+"."],rug=3))
        layout=fixtures(dict(key="test",plan=["@L","~f","MM"],rug=0))
        self.assertEqual(layout[0,2]+layout[1,2],["carpentry_02_76","carpentry_02_77"])
