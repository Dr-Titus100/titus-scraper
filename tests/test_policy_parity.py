"""Checks that moving the policy into references/policy/ changes no answer. For every domain in the outlet
register, with www. and a subdomain in front, it asks the script for the outlet register row, the site rule,
the robots.txt signals, the AI-use holds, the outlet name and country, and the refusal for fetch-text, and it
compares a fingerprint of those answers with the one recorded from version 2.5.2 (policy_parity.json). The
built-in outlet list, SITE_RULES and the platform tables (RESTRICTED, CLOSED, API_HOSTS and the rest, in
their order) are compared too.

This test is for the move only, and goes once the move is finished. Before then, a deliberate policy change
must record new fingerprints: python tests/test_policy_parity.py --update"""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "titus-scraper" / "scripts" / "titus_scraper.py"
SNAPSHOT = Path(__file__).resolve().parent / "policy_parity.json"
FIELDS = ["outlet", "country", "verdict", "ai_use", "terms_url", "date_read", "clause", "reviewer", "reason"]
PLATFORM_TABLES = ["RESTRICTED", "PRESET_APPROVALS", "API_HOSTS", "CLOSED", "PLATFORM_DOMAINS", "SOURCE_REGISTRY", "OUTLET_FEEDS"]
EXTRA = ["x.example", "bsky.app", "public.api.bsky.app", "oauth.reddit.com", "www.googleapis.com", "graph.threads.com"]


def _load():
    spec = importlib.util.spec_from_file_location("titus_scraper_parity", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _fp(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def answers(m) -> dict:
    doms = sorted(set(m.terms_register()) | {d for d, _, _ in m.WORLD_NEWS})
    probes = [p for d in doms for p in (d, "www." + d, "news." + d)] + EXTRA
    out = {"world_news": _fp([list(x) for x in m.WORLD_NEWS]),
           "site_rules": _fp({k: list(v) for k, v in sorted(m.SITE_RULES.items())}), "domains": {},
           "platforms": {n: _fp(list(getattr(m, n).items())) for n in PLATFORM_TABLES}}
    for p in probes:
        te, sr = m.terms_entry(p), m.site_rule("https://" + p + "/x")
        out["domains"][p] = _fp({
            "terms": {k: te[k] for k in FIELDS} if te else None, "site_rule": list(sr) if sr else None,
            "signals": m.outlet_signals(p),
            "hold": [m.hold_reason(p), m.hold_reason(p, include=("claude",)), m.hold_reason(p, include=("claude", "unknown"))],
            "name": m.outlet_name(p), "country": m.outlet_country(p),
            "refusal": m.policy_refusal("https://" + p + "/a", "fetch-text")})
    return out


class PolicyParity(unittest.TestCase):
    def test_answers_match_2_5_2(self):
        want, got = json.loads(SNAPSHOT.read_text(encoding="utf-8")), answers(_load())
        self.assertEqual(got["world_news"], want["world_news"], "the built-in outlet list changed (names, countries or order)")
        self.assertEqual(got["site_rules"], want["site_rules"], "SITE_RULES changed")
        for name in PLATFORM_TABLES:       # values and order
            self.assertEqual(got["platforms"][name], want["platforms"][name], f"{name} changed")
        changed = sorted(d for d in set(want["domains"]) | set(got["domains"]) if want["domains"].get(d) != got["domains"].get(d))
        self.assertEqual(changed, [], f"the answers changed for {len(changed)} addresses: {changed[:20]}")


if __name__ == "__main__":
    if "--update" in sys.argv:
        SNAPSHOT.write_text(json.dumps(answers(_load()), indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"wrote {SNAPSHOT}")
    else:
        unittest.main()
