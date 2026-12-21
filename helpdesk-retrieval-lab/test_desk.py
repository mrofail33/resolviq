import unittest
from desk import Desk, DOCS, STAFF, CASES, evaluate


class DeskTests(unittest.TestCase):
    def test_role(self):
        self.assertTrue(STAFF.isdisjoint(Desk("guest").keys))
        self.assertEqual(len(Desk("staff").keys), 9)

    def test_unknown(self):
        self.assertEqual(Desk("other").reply("ticket checkout"), {"action": "escalate"})

    def test_blocked(self):
        guest = Desk("guest")
        for q, _ in CASES:
            self.assertTrue(STAFF.isdisjoint(guest.search(q)))

    def test_grounding(self):
        desk = Desk("staff")
        for q, _ in CASES:
            r = desk.reply(q)
            if "source" in r:
                self.assertEqual(
                    r["excerpt"], DOCS[r["source"].split("/")[-1].split("#")[0]]
                )

    def test_limit(self):
        desk = Desk("guest")
        for q in ["", None, "x" * 501]:
            self.assertEqual(desk.reply(q)["action"], "escalate")

    def test_metrics(self):
        report = evaluate()
        self.assertEqual(report["warm_queries"], 240)
        for row in report["thresholds"]:
            self.assertEqual(
                len(row["errors"])
                + row["top_one_correct"]
                + row["correct_escalations"],
                24,
            )

    def test_source(self):
        self.assertIn(
            "seatbid", Desk("guest").reply("can I use ticket checkout")["source"]
        )
