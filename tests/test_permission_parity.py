"""Moving the per-item rules into the permission table (references/policy/permissions.csv) must not change
what any step may do with any item. This test asks the script, for every site in the outlet register (and its
www. form) on every platform, why the item stays out of what Claude reads under each set of digest switches,
and why it skips the models with and without analyze --include-unknown-ai. It compares a fingerprint of the
answers with one recorded from 2.6.0, before the move (tests/permission_parity.json).

It exists for the move only and goes once per-step permissions are finished.
Run with --update to record the fingerprints again, but only from code whose answers are known to be right."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "titus-scraper" / "scripts" / "titus_scraper.py"
SNAPSHOT = Path(__file__).resolve().parent / "permission_parity.json"
PLATFORMS = ["", "news", "feeds", "sitemaps", "blogs", "gdelt", "bluesky", "mastodon", "youtube", "reddit",
             "guardian", "nytimes", "threads", "instagram"]
INCLUDES = [(), ("claude",), ("unknown",), ("mastodon",), ("claude", "unknown"), ("claude", "unknown", "mastodon")]
EXTRA = ["x.example", "fosstodon.org", "mastodon.social", "mastodon.online", "journa.host", "news.citinewsroom.com",
         "bsky.app", "youtube.com", "reddit.com", "threads.com", "instagram.com", ""]


def _load():
    spec = importlib.util.spec_from_file_location("titus_scraper_parity2", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def _fp(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:16]


def answers() -> dict:
    m = _load()
    pd = m.pd
    doms = sorted(set(m.terms_register()) | {d for d, _, _ in m.WORLD_NEWS})
    probes = sorted({p for d in doms for p in (d, "www." + d)} | set(EXTRA))
    out = {"hold": {}, "model": {}}
    for d in probes:
        out["hold"][d] = _fp([[m.hold_reason(d, p, None, inc) for inc in INCLUDES] for p in PLATFORMS])
    rows = [{"url": f"https://{d}/a" if d else "", "platform": p} for d in probes for p in PLATFORMS]
    df = pd.DataFrame(rows)
    for inc in INCLUDES:
        out["hold"]["frame " + ",".join(inc)] = _fp(m.hold_reasons(df, None, inc).tolist())
    for unknown in (False, True):
        out["model"][str(unknown)] = _fp(m.model_skip(df, None, unknown).tolist())
    return out


class PermissionParity(unittest.TestCase):
    def test_same_answers_as_before(self):
        want = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        got = answers()
        for part in ("hold", "model"):
            changed = sorted(k for k in want[part] if got[part].get(k) != want[part][k])
            self.assertEqual(changed, [], f"{part}: these answers changed")
            self.assertEqual(sorted(set(got[part]) - set(want[part])), [], f"{part}: new probes without a recorded answer")


if __name__ == "__main__":
    if "--update" in sys.argv:
        SNAPSHOT.write_text(json.dumps(answers(), indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print("wrote", SNAPSHOT)
    else:
        unittest.main()
