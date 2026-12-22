import unittest, tempfile
from run import *


class Workflow(unittest.TestCase):
    def exercise(self, mode, invalid=False):
        counts = []
        analyst_calls = []

        def mock(b, m):
            counts.append(len(m))
            d = json.loads(m[-1]["content"])
            if d["role"] == "research_analyst":
                analyst_calls.append(1)
            i = len(analyst_calls) or 1
            return [
                dict(profile="rig", questions=[]),
                dict(
                    hypotheses=[],
                    gaps=[],
                    entries=[
                        dict(
                            id=str(i),
                            topic=TOPICS[1],
                            claim="Match speeds.",
                            device_type="bearing",
                            location="manual",
                            operating_context="rig",
                            input_and_model_relevance="vibration",
                            selection_rationale="comparability",
                            time_scale="unknown",
                            related_fields=[],
                            applicable_subsets=[],
                            category="monitoring",
                            relevance_role="operating_context",
                            evidence_setting="other",
                            conditions="rig",
                            quote="fake" if invalid else "matched shaft speeds",
                            source="manual",
                        )
                    ],
                ),
                dict(
                    reviews=[
                        dict(
                            id=str(i),
                            decision="revise" if i == 1 else "accept",
                            reason="scope",
                        )
                    ]
                ),
                dict(keep=["2"], duplicates=[], limitations=[]),
            ][ROLES.index(d["role"])]

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            run(ROOT / "examples/task.json", dict(mode=mode, default={}), out, mock)
            self.assertEqual(
                counts, [2] * 6 if mode == "multi" else list(range(2, 14, 2))
            )
            self.assertEqual(
                load(out / "knowledge_reviewed.jsonl")["knowledge_id"], "2"
            )

    def test_single(self):
        self.exercise("single")

    def test_multi(self):
        self.exercise("multi")

    def test_quote(self):
        with self.assertRaisesRegex(ValueError, "No accepted entries"):
            self.exercise("multi", True)


if __name__ == "__main__":
    unittest.main()
