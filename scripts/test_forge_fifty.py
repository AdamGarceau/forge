"""Tests for the 50-thumbnail gate. Synthetic images in a temp folder, nothing real."""
import contextlib, hashlib, io, json, random, shutil, tempfile, unittest
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # the gate itself needs Pillow
    Image = None

import forge_fifty


def make_folder(root, count=50, near_duplicate=False):
    """A video folder with `count` noisy 16:9 renders and a matching review.json."""
    video = Path(root) / "video-one"
    cand = video / "THUMBS" / "candidates"
    cand.mkdir(parents=True)
    rng = random.Random(7)
    rows = []
    for i in range(count):
        ident = "c%03d" % i
        raw = bytes(rng.randrange(256) for _ in range(160 * 90))
        im = Image.frombytes("L", (160, 90), raw).resize((640, 360)).convert("RGB")
        if near_duplicate and i == 1:   # same picture as candidate 0, re-brightened
            first = random.Random(7)
            raw0 = bytes(first.randrange(256) for _ in range(160 * 90))
            base = Image.frombytes("L", (160, 90), raw0).resize((640, 360))
            im = base.point([min(255, v + 12) for v in range(256)]).convert("RGB")
        path = cand / (ident + ".png")
        im.save(path)
        rows.append({
            "id": ident, "file": ident + ".png",
            "title": "Candidate title number %d" % i,
            "premise": "A distinct premise written for candidate number %d" % i,
            "origin": "own idea", "source": "sketch %d" % i,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": 120, "reviewed": "2027-01-04", "reviewer": "reviewer one",
            "review": "Read at small size, the face and the three word text are clear (candidate %d)." % i,
        })
    (cand / "review.json").write_text(json.dumps({"video": video.name, "items": rows}))
    return video


@unittest.skipIf(Image is None, "Pillow not installed")
class FiftyGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_pass_with_fifty_distinct_reviewed_files(self):
        video = make_folder(self.tmp)
        ok, detail = forge_fifty.verify50(video)
        self.assertTrue(ok, detail)
        self.assertIn("50 reviewed files", detail)

    def test_fail_with_forty_nine(self):
        video = make_folder(self.tmp, count=49)
        ok, detail = forge_fifty.verify50(video)
        self.assertFalse(ok)
        self.assertIn("50", detail)

    def test_fail_when_a_file_changed_after_review(self):
        video = make_folder(self.tmp)
        target = video / "THUMBS" / "candidates" / "c003.png"
        Image.new("RGB", (640, 360), (200, 10, 10)).save(target)
        ok, detail = forge_fifty.verify50(video)
        self.assertFalse(ok)

    def test_fail_on_near_duplicate(self):
        video = make_folder(self.tmp, near_duplicate=True)
        ok, detail = forge_fifty.verify50(video)
        self.assertFalse(ok)
        self.assertIn("near duplicate", detail)

    def test_fail_on_placeholder_text(self):
        video = make_folder(self.tmp)
        path = video / "THUMBS" / "candidates" / "review.json"
        doc = json.loads(path.read_text())
        doc["items"][5]["title"] = "TODO fill in a real title"
        path.write_text(json.dumps(doc))
        ok, detail = forge_fifty.verify50(video)
        self.assertFalse(ok)

    def test_cli_exit_codes(self):
        video = make_folder(self.tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(forge_fifty.main([str(video)]), 0)
            self.assertEqual(forge_fifty.main([str(video) + "-missing"]), 1)
            self.assertEqual(forge_fifty.main([]), 2)


if __name__ == "__main__":
    unittest.main()
