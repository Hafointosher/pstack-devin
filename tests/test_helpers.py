#!/usr/bin/env python3
"""Windows smoke tests for pstack-devin helpers. Runs real commands, asserts real behavior."""
import json, os, subprocess, sys, tempfile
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

def write_validator_fixture(root):
    root.mkdir(parents=True)
    (root/".devin-plugin").mkdir()
    (root/".devin-plugin/plugin.json").write_text(json.dumps({"name": "validator-fixture", "version": "0"}), encoding="utf-8")
    skill_names = [f"principle-{i:02d}" for i in range(24)] + ["poteto-mode", "show-me-your-work", "statechart"] + [f"skill-{i:02d}" for i in range(32)]
    for name in skill_names:
        skill_dir = root/"skills"/name
        skill_dir.mkdir(parents=True, exist_ok=True)
        (skill_dir/"SKILL.md").write_text(f"---\nname: {name}\ndescription: fixture\n---\n", encoding="utf-8")
    playbooks = root/"skills/poteto-mode/playbooks"
    playbooks.mkdir(parents=True, exist_ok=True)
    for i in range(22):
        (playbooks/f"playbook-{i:02d}.md").write_text("# fixture\n", encoding="utf-8")
    for helper in ("skills/poteto-mode/scripts/watch-pr/watch-pr",
                   "skills/poteto-mode/scripts/watch-pr/watch-pr.cmd",
                   "skills/poteto-mode/scripts/worktree-audit.mjs",
                   "skills/show-me-your-work/scripts/log.mjs",
                   "skills/statechart/scripts/statechart.ts"):
        path = root/helper
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture\n", encoding="utf-8")
    agents = root/"agents"
    agents.mkdir()
    for name in ("poteto-agent.md", "poteto-worker.md", "poteto-runner-fable.md", "poteto-runner-opus.md", "poteto-runner-gemini.md", "poteto-reviewer-opus.md", "poteto-reviewer-gemini.md", "comment-sicko.md"):
        (agents/name).write_text("# fixture\n", encoding="utf-8")
    (root/"tools").mkdir()
    (root/"tools/validate_repo.py").write_bytes((REPO/"tools/validate_repo.py").read_bytes())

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
out = r.stdout
import re as _re
passm = _re.search(r"pass (\d+)$", out, _re.M)
failm = _re.search(r"fail (\d+)$", out, _re.M)
npass = int(passm.group(1)) if passm else 0
nfail = int(failm.group(1)) if failm else -1
check("watch-pr node:test suite 53 pass 0 fail", npass == 53 and nfail == 0, f"pass={npass} fail={nfail}")

# --- validate_repo regression coverage ---
validator_source = (REPO/"tools/validate_repo.py").read_bytes()
check("validate_repo source has no U+0008", b"\x08" not in validator_source)
r = run([sys.executable, str(REPO/"tools/validate_repo.py")])
expected_leftover_files = [
    "skills/poteto-help/SKILL.md",
    "skills/poteto-mode/SKILL.md",
    "skills/poteto-mode/playbooks/autonomous-run.md",
    "skills/poteto-mode/playbooks/autopilot-full.md",
    "skills/poteto-mode/playbooks/bug-fix.md",
    "skills/poteto-mode/playbooks/opening-a-pr.md",
    "skills/poteto-mode/playbooks/visual-parity.md",
]
check("validate_repo actual checkout exit 0", r.returncode == 0, (r.stdout + r.stderr)[:300])
check("validate_repo exact corrected host-leftover inventory", "files-with-host-leftovers=7" in r.stdout and all(f"LEFTOVER: {path} " in r.stdout for path in expected_leftover_files), r.stdout[:500])

with tempfile.TemporaryDirectory() as td:
    fixture = Path(td)/"repo with spaces"
    write_validator_fixture(fixture)
    fixture_validator = fixture/"tools/validate_repo.py"
    r = run([sys.executable, str(fixture_validator)])
    check("validator fixture clean pass", r.returncode == 0 and "files-with-host-leftovers=0" in r.stdout, (r.stdout + r.stderr)[:300])
    target = fixture/"skills/principle-00/SKILL.md"
    target.write_text("---\nname: principle-00\ndescription: fixture\n---\n/loop .mdc Bun bun mise\n", encoding="utf-8")
    r = run([sys.executable, str(fixture_validator)])
    positive_patterns = ("/loop\\b", "\\.mdc\\b", "\\bBun\\b", "\\bbun\\b", "\\bmise\\b")
    check("validator word-boundary positive hits", "files-with-host-leftovers=1" in r.stdout and all(p in r.stdout for p in positive_patterns), r.stdout[:500])
    target.write_text("---\nname: principle-00\ndescription: fixture\n---\n/loopback .mdcache Bunny buns miseman\n", encoding="utf-8")
    r = run([sys.executable, str(fixture_validator)])
    check("validator word-boundary negative misses", r.returncode == 0 and "files-with-host-leftovers=0" in r.stdout, r.stdout[:300])
    orphan = fixture/"skills/poteto-mode/scripts/bun.lock"
    orphan.write_text("{}\n", encoding="utf-8")
    r = run([sys.executable, str(fixture_validator)])
    check("validator orphaned bun.lock fails closed", r.returncode != 0 and "orphaned skills/poteto-mode/scripts/bun.lock present" in r.stdout, (r.stdout + r.stderr)[:500])

# --- statechart usage ---
r = run(NODE + [str(REPO/"skills/statechart/scripts/statechart.ts")])
check("statechart usage nonzero", r.returncode != 0)
check("statechart usage text", "SPEC" in (r.stdout + r.stderr))

print(f"\n{len(passed)} passed, {len(failures)} failed")
sys.exit(1 if failures else 0)
