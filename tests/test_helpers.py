#!/usr/bin/env python3
"""Windows smoke tests for pstack-devin helpers. Runs real commands, asserts real behavior."""
import ast, json, os, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NODE = ["node", "--disable-warning=ExperimentalWarning"]
failures = []
passed = []

def check(name, cond, detail=""):
    (passed if cond else failures).append(f"{name}{' :: '+detail if detail and not cond else ''}")
    print(("PASS" if cond else "FAIL"), name, detail if detail and not cond else "")

def run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=60)

# --- log.mjs ---
with tempfile.TemporaryDirectory() as td:
    logf = os.path.join(td, "sub dir", "decisions.tsv")
    r = run(["node", str(REPO/"skills/show-me-your-work/scripts/log.mjs"), logf, "phase p", "decide x", "because y", "evidence z", "result w"])
    check("log.mjs exit 0", r.returncode == 0, r.stderr[:200])
    content = Path(logf).read_text(encoding="utf-8") if Path(logf).exists() else ""
    lines = content.splitlines()
    check("log.mjs header + row", len(lines) == 2 and lines[0] == "ts\tphase\tdecision\twhy\tevidence\tresult")
    check("log.mjs path with spaces", Path(logf).exists())
    check("log.mjs tab-separated", len(lines[1].split("\t")) == 6 if len(lines) == 2 else False)
    # formula escaping
    r2 = run(["node", str(REPO/"skills/show-me-your-work/scripts/log.mjs"), logf, "p", "=evil", "+x", "-y", "@z"])
    row2 = Path(logf).read_text(encoding="utf-8").splitlines()[2]
    check("log.mjs formula escape", "'=evil" in row2 and "'+x" in row2, row2)
    # arity error
    r3 = run(["node", str(REPO/"skills/show-me-your-work/scripts/log.mjs"), logf, "only", "two"])
    check("log.mjs bad arity nonzero", r3.returncode != 0)
    # tabs/newlines normalized
    run(["node", str(REPO/"skills/show-me-your-work/scripts/log.mjs"), logf, "ph", "a\tb", "c\nd", "e", "f"])
    row3 = Path(logf).read_text(encoding="utf-8").splitlines()[3]
    check("log.mjs tab/newline normalized", len(row3.split("\t")) == 6, row3)

# --- worktree-audit.mjs ---
with tempfile.TemporaryDirectory() as td:
    run(["git", "init", "-q"], cwd=td)
    run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "init"], cwd=td)
    r = run(["node", str(REPO/"skills/poteto-mode/scripts/worktree-audit.mjs"), td])
    check("worktree-audit exit 0", r.returncode == 0, r.stderr[:200])
    try:
        data = json.loads(r.stdout)
        check("worktree-audit valid json", True)
        check("worktree-audit deletionAuthorized false", data.get("deletionAuthorized") is False)
        check("worktree-audit main held", data["worktrees"][0]["bucket"] == "hold-main", str(data["worktrees"][0].get("bucket")))
        check("worktree-audit schema v2", data.get("schemaVersion") == 2)
        check("worktree-audit no transcripts", data.get("chatActivity") == "not-available-on-devin")
        check("worktree-audit dirty column", data["worktrees"][0].get("dirty") == "clean", str(data["worktrees"][0].get("dirty")))
        check("worktree-audit remote column", data["worktrees"][0].get("remote") in ("no-remote", "detached", "pushed") or data["worktrees"][0].get("remote", "").startswith("ahead"), str(data["worktrees"][0].get("remote")))
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        check("worktree-audit valid json", False, str(e) + r.stdout[:200])

# --- watch-pr arg parsing ---
wp = REPO/"skills/poteto-mode/scripts/watch-pr/watch-pr"
r = run(NODE + [str(wp), "--help"])
check("watch-pr --help exit 0", r.returncode == 0, (r.stderr or r.stdout)[:200])
check("watch-pr help text", "queued" in r.stdout)
r = run(NODE + [str(wp), "--pr", "abc"])
check("watch-pr rejects bad pr", r.returncode == 64, f"rc={r.returncode}")
r = run(NODE + [str(wp), "--stack-prs", "1,1", "--queued-stack"])
check("watch-pr rejects duplicate stack", "duplicate" in (r.stderr + r.stdout).lower(), (r.stderr+r.stdout)[:150])
r = run(NODE + [str(wp), "--stack-prs", "1,2"])
check("watch-pr stack-prs requires queued-stack", "requires --queued-stack" in (r.stderr + r.stdout), (r.stderr+r.stdout)[:150])
r = run(NODE + [str(wp), "--interval", "-5"])
check("watch-pr rejects negative interval", r.returncode == 64)
r = run(NODE + [str(wp), "--bogus"])
check("watch-pr unknown option", "unknown option" in (r.stderr+r.stdout), (r.stderr+r.stdout)[:150])

# --- watch-pr behavioral coverage ---
# End-to-end behavior is covered in-process by the upstream test suite ported to node:test
# (cli.test.ts / github.test.ts / policy.test.ts with fake readers). Run it here and count results.
r = run(NODE + ["--test",
    str(REPO/"skills/poteto-mode/scripts/watch-pr/cli.test.ts"),
    str(REPO/"skills/poteto-mode/scripts/watch-pr/github.test.ts"),
    str(REPO/"skills/poteto-mode/scripts/watch-pr/policy.test.ts")])
import re as _re
out = _re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
testm = _re.search(r"tests (\d+)$", out, _re.M)
passm = _re.search(r"pass (\d+)$", out, _re.M)
failm = _re.search(r"fail (\d+)$", out, _re.M)
skipm = _re.search(r"skipped (\d+)$", out, _re.M)
ntests = int(testm.group(1)) if testm else 0
npass = int(passm.group(1)) if passm else 0
nfail = int(failm.group(1)) if failm else -1
nskipped = int(skipm.group(1)) if skipm else -1
expected_pass = 53 if sys.platform == "win32" else 54
expected_skipped = 1 if sys.platform == "win32" else 0
check("watch-pr node:test suite platform pass/skip counts", ntests == 54 and npass == expected_pass and nfail == 0 and nskipped == expected_skipped, f"tests={ntests} pass={npass} fail={nfail} skipped={nskipped}")

# --- validate_repo host-leftover regexes ---
validator_source = (REPO/"tools/validate_repo.py").read_text(encoding="utf-8")
validator_tree = ast.parse(validator_source)
host_patterns = None
for node in validator_tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "patterns" for t in node.targets):
        host_patterns = ast.literal_eval(node.value)
        break
check("validator host-leftover patterns assignment", isinstance(host_patterns, list) and all(isinstance(p, str) for p in host_patterns))
if isinstance(host_patterns, list) and all(isinstance(p, str) for p in host_patterns):
    check("validator host-leftover patterns no control chars", not any(any(ord(c) < 32 or ord(c) == 127 for c in p) for p in host_patterns))
    host_res = [_re.compile(p) for p in host_patterns]
    def matches_any(s): return any(p.search(s) for p in host_res)
    check("validator /loop word boundary", matches_any("/loop") and not matches_any("/loophole"))
    check("validator bun word boundary", matches_any("Bun") and matches_any("bun") and not matches_any("Bunny") and not matches_any("bunny"))
    check("validator mise word boundary", matches_any("mise") and not matches_any("premise"))
    check("validator mdc suffix boundary", matches_any("notes.mdc") and not matches_any("notes.mdcx"))

with tempfile.TemporaryDirectory() as td:
    fixture = Path(td)
    (fixture/"tools").mkdir()
    (fixture/"skills/statechart").mkdir(parents=True)
    (fixture/"skills/other").mkdir(parents=True)
    (fixture/"tools/validate_repo.py").write_bytes((REPO/"tools/validate_repo.py").read_bytes())
    statechart_text = (
        "Bun 1.1.5 or later, or Deno 2.0 or later.\n"
        "A pinned `mise` `http:lean` install for `v4.34.1` is intentional.\n"
    )
    (fixture/"skills/statechart/SKILL.md").write_text(statechart_text, encoding="utf-8")
    (fixture/"skills/other/SKILL.md").write_text("Bun as an ordinary mention.\nmise as an ordinary mention.\n", encoding="utf-8")
    r = run([sys.executable, str(fixture/"tools/validate_repo.py")])
    out = r.stdout + r.stderr
    check("validator fixture scan reaches leftover report", "files-with-host-leftovers=" in out, out[-200:])
    check("validator triaged statechart lines ignored", "LEFTOVER: skills/statechart/SKILL.md" not in out)
    check("validator untriaged skill lines count", "LEFTOVER: skills/other/SKILL.md" in out and "files-with-host-leftovers=1" in out, out[-200:])
    (fixture/"skills/statechart/SKILL.md").write_text(statechart_text + "Bun and mise on unrelated lines.\n", encoding="utf-8")
    r2 = run([sys.executable, str(fixture/"tools/validate_repo.py")])
    out2 = r2.stdout + r2.stderr
    statechart_hits = next((line for line in out2.splitlines() if line.startswith("LEFTOVER: skills/statechart/SKILL.md")), "")
    check("validator untriaged statechart lines count", r"\bBun\b" in statechart_hits and r"\bmise\b" in statechart_hits, statechart_hits)

# --- statechart usage ---
r = run(NODE + [str(REPO/"skills/statechart/scripts/statechart.ts")])
check("statechart usage nonzero", r.returncode != 0)
check("statechart usage text", "SPEC" in (r.stdout + r.stderr))

print(f"\n{len(passed)} passed, {len(failures)} failed")
sys.exit(1 if failures else 0)
