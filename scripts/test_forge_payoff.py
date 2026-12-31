"""Tests for the viewer payoff gate. Synthetic files in a temp folder, nothing real."""
import contextlib, hashlib, io, json, shutil, tempfile, unittest
from pathlib import Path

import forge_payoff

VID = "abcDEF12345"
CONTROL = "https://youtu.be/ZYXwvu98765"


def write(root, name, text):
    p = Path(root) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def make_folder(root, **over):
    """A complete, valid payoff folder named video-one."""
    v = Path(root) / "video-one"
    write(v, "BRIEF.md", "Brief for the test video, written by the maker.")
    write(v, "source/SOURCE.json", json.dumps({"video_id": VID, "published": "2026-12-01"}))
    comments = [{"text": "I tried this and the second step always fails for me"},
                {"text": "Does anyone know how to fix the battery drain after this"},
                {"text": "Wish someone would show the setup on a real small budget"}]
    write(v, "beats/comments.json", json.dumps(comments))
    write(v, "bend/ANGLE.md", "Our angle on the idea, written plainly.")
    write(v, "bend/DEMAND.md", "Why viewers want this, with links.")
    inputs = {k: hashlib.sha256((v / k).read_bytes()).hexdigest()
              for k in ("BRIEF.md", "source/SOURCE.json", "beats/comments.json", "bend/ANGLE.md", "bend/DEMAND.md")}
    doc = {
        "decision": "accepted", "project": "video-one", "inputs": inputs, "source": VID,
        "control": CONTROL, "reviewed": "2026-12-20",
        "viewer": "Someone repairing a small device at home for the first time",
        "question": "Why does the second step keep failing for me",
        "fit": "Our version shows the failing step slowly with the real part",
        "control_read": "The control video skips that step and viewers complained below it",
        "objection": "Viewers may think a repair video is too long to follow",
        "before": "The part is cracked and the device will not charge at all",
        "after": "The device charges and the cost came to under ten dollars",
        "failure": "If the part is not sold locally then the plan stops here",
        "asks": [
            {"index": 0, "expectation": "Show the second step working on camera", "proof": "Clip of the step completing with a charge reading"},
            {"index": 1, "expectation": "Explain the battery drain afterwards", "proof": "Graph of the battery level over one full day"},
            {"index": 2, "expectation": "Keep the whole repair on a small budget", "proof": "Receipt total shown next to the finished repair"},
        ],
    }
    doc.update(over)
    write(v, "bend/PAYOFF.json", json.dumps(doc))
    return v


class PayoffGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_pass_with_full_evidence(self):
        v = make_folder(self.tmp)
        line = forge_payoff.review(v)
        self.assertTrue(line.startswith("Viewer PAYOFF sha256 "))

    def test_fail_when_control_is_the_source(self):
        v = make_folder(self.tmp, control="https://youtu.be/" + VID)
        with self.assertRaises(ValueError):
            forge_payoff.review(v)

    def test_fail_when_only_two_distinct_asks(self):
        v = make_folder(self.tmp)
        doc = json.loads((v / "bend/PAYOFF.json").read_text())
        doc["asks"][2] = dict(doc["asks"][1])
        write(v, "bend/PAYOFF.json", json.dumps(doc))
        with self.assertRaises(ValueError):
            forge_payoff.review(v)

    def test_fail_when_an_input_changed_after_review(self):
        v = make_folder(self.tmp)
        write(v, "bend/DEMAND.md", "Changed after the review was signed off.")
        with self.assertRaises(ValueError) as cm:
            forge_payoff.review(v)
        self.assertIn("input changed", str(cm.exception))

    def test_fail_on_placeholder_and_repeated_answers(self):
        v = make_folder(self.tmp, failure="TBD to be decided later by the team")
        with self.assertRaises(ValueError):
            forge_payoff.review(v)
        v2 = make_folder(self.tmp, after="The part is cracked and the device will not charge at all")
        with self.assertRaises(ValueError):
            forge_payoff.review(v2)

    def test_fail_when_held(self):
        v = make_folder(self.tmp, decision="held")
        with self.assertRaises(ValueError):
            forge_payoff.review(v)

    def test_cli_pass_fail_and_recorded_line(self):
        v = make_folder(self.tmp)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(forge_payoff.main([str(v)]), 0)
        line = out.getvalue().strip().split("PASS: ", 1)[1]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(forge_payoff.main([str(v), "--recorded", line]), 0)
            self.assertEqual(forge_payoff.main([str(v), "--recorded", "Viewer PAYOFF sha256 0000"]), 1)
            self.assertEqual(forge_payoff.main([str(v), "--source", "https://example.com/other"]), 1)
            self.assertEqual(forge_payoff.main([str(v), "--project", "other-video"]), 1)
            self.assertEqual(forge_payoff.main([]), 2)


if __name__ == "__main__":
    unittest.main()
