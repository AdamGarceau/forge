# Two checks for video ideas

Both scripts work on a plain video folder. No state file. They never approve a video. They only say whether the evidence on disk holds up. Run them from the Forge folder, for example `python3 ~/.claude/skills/forge/scripts/forge_fifty.py <video-folder>`.

## 50 thumbnail candidates

Before choosing three finalists, make at least 50 different thumbnail ideas. The first idea is rarely the best one.

```bash
python3 scripts/forge_fifty.py <video-folder>      # needs Pillow: pip install pillow
```

The folder needs `THUMBS/candidates/review.json` (`{"video": "<folder name>", "items": [...]}`) and one image per item. Each item has `id`, `file` (named after the id), `title`, `premise`, `origin`, `source`, `sha256`, `size` (the review was done at 120 px wide), `reviewed` (a date), `reviewer` and `review`.

It fails when there are fewer than 50, a file is missing, tiny, blank, transparent, animated or not 16:9, a hash doesn't match the file, a title, premise, id or review repeats, a field is empty or says TODO or placeholder, or two images are the same picture after recoloring or re-saving. Someone must really look at each one and write the review. A script can't do that for you.

## Viewer payoff

Before copying or bending an idea from another video, show that viewers want it and that you can deliver what they asked for.

```bash
python3 scripts/forge_payoff.py <video-folder> [--project NAME] [--source URL] [--recorded "<saved line>"]
```

The folder needs `BRIEF.md`, `source/SOURCE.json` (`video_id`, `published`), `beats/comments.json` (a list of `{"text": ...}` from real viewers), `bend/ANGLE.md`, `bend/DEMAND.md` and `bend/PAYOFF.json`.

`PAYOFF.json` holds `decision` (`accepted`), `project`, `source` (the video id), `control` (a different YouTube video, as a link), `reviewed` (a date after the source was published), the hashes of the five files above under `inputs`, eight distinct written answers (`viewer`, `question`, `fit`, `control_read`, `objection`, `before`, `after`, `failure`), and at least three `asks`. Each ask points at a real comment by `index` and gives an `expectation` and a `proof` that you will show it.

On a pass it prints a line starting `Viewer PAYOFF sha256`. Save that line. Later, pass it back with `--recorded`. It fails if any input file changed since the review, so changed evidence means a new review.

Use only YouTube data you're allowed to collect, through the official API, and read the platform's current terms first.
