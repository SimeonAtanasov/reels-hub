"""The added date (2026-12-02): a video's added day is the day it was downloaded, whatever happens to it later.
Every save of a video's state rewrites its note.md (the Favorites section), and a rewritten file gets a new
creation time, so before the fix a star or a category change made a video look added that day (on the laptop:
hundreds of videos showed the days of the category batches). Here the files get times from days back, then a save
rewrites note.md: the added time stays the download's. Also: a video without video.info.json, a New version
(counts from when it was made, not from its original's download, whose video.info.json it shares by a hard link)
and a transcript-only folder in the catalogue."""
import json, os, time
from pathlib import Path
from helpers import run

DAY = 86400


def body(env):
    rh, r2n = env.rh, env.r2n
    start = time.time()
    t0 = int(start - 20 * DAY)              # the download
    t1 = int(start - 12 * DAY)              # note.md as the run left it (later than the download)

    folder = env.make_reel("KitAdded01", "Added date case")
    os.utime(folder / "video.info.json", (t0, t0))
    os.utime(folder / "note.md", (t1, t1))
    env.check("a video's added time is its download (video.info.json)", rh._added(folder) == t0, f"{rh._added(folder)} vs {t0}")
    env.check("the listing carries it", rh.parse_note(folder)["added"] == t0)
    rh.save_state(folder.name, {"category": "", "favorites": []})         # a star or a category: note.md rewritten
    env.check("the save rewrote note.md", (folder / "note.md").stat().st_mtime > start - 60)
    env.check("after a save the added time is still the download's", rh._added(folder) == t0, f"{rh._added(folder)} vs {t0}")
    env.check("and the listing still says so", rh.parse_note(folder)["added"] == t0)

    f2 = env.make_reel("KitAdded02", "No info file")
    (f2 / "video.info.json").unlink()
    t2 = int(start - 9 * DAY)
    os.utime(f2 / "note.md", (t2, t2))
    env.check("without video.info.json: the earliest time of note.md", rh._added(f2) == t2, f"{rh._added(f2)} vs {t2}")

    video = folder / "video.mp4"
    video.write_bytes(b"\x00" * 64)
    info = json.loads((folder / "video.info.json").read_text(encoding="utf-8"))
    v2, _ = r2n.new_version(Path(env.out), folder, video, info)
    r2n.write_note(v2, info["webpage_url"], info, [], ["[00:00] Hello again."], "en", None, "tester")
    env.check("a New version shares video.info.json with its original (the case below)",
              os.path.samefile(v2 / "video.info.json", folder / "video.info.json"))
    a2 = rh._added(v2)
    env.check("a New version counts from when it was made, not from the original's download", a2 >= int(start) - 5, f"{a2} vs {int(start)}")
    env.check("the original keeps its download time", rh._added(folder) == t0, f"{rh._added(folder)} vs {t0}")

    tf = env.make_transcript("kitchan", "KitAddedT1", "Transcript case")
    t3 = int(start - 30 * DAY)
    os.utime(tf / "video.info.json", (t3, t3))
    it = rh.tr_item(tf, "kitchan")
    env.check("a transcript's added time is when it was fetched", bool(it) and it.get("added") == t3,
              f"{(it or {}).get('added')} vs {t3}")


run("added", body)
