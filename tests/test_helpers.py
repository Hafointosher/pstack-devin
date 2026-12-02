#!/usr/bin/env python3
"""Windows smoke tests for pstack-devin helpers. Runs real commands, asserts real behavior."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NODE = ["node", "--disable-warning=ExperimentalWarning"]
failures = []
passed = []

def check(name, cond, detail=""):
    (passed if cond else failures).append(f"{name}{' :: '+detail if detail and not cond else ''}")
    print(("PASS" if cond else "FAIL"), name, detail if detail and not cond else "")

def run(cmd, cwd=None, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env, timeout=60)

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

# --- worktree-audit read-only/network opt-in regression ---
def object_files(repo):
    root = Path(repo) / ".git" / "objects"
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*") if p.is_file()
    }

def ref_state(repo):
    return run(["git", "for-each-ref", "--format=%(refname) %(objectname)"], cwd=repo).stdout

def fake_gh(bin_dir, repo):
    log_path = Path(repo).parent / "gh-invocations.log"
    (Path(repo) / "pr").write_text(
        "require('fs').appendFileSync(process.env.FAKE_GH_LOG, JSON.stringify(process.argv.slice(1)) + '\\n');\n"
        "console.log('[]');\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        node = shutil.which("node")
        target = bin_dir / "gh.exe"
        try:
            os.link(node, target)
        except OSError:
            shutil.copy2(node, target)
    else:
        target = bin_dir / "gh"
        target.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$FAKE_GH_LOG\"\nprintf '[]\\n'\n", encoding="utf-8")
        target.chmod(0o755)
    return log_path

with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    remote = root / "remote.git"
    work = root / "work"
    seed = root / "seed"
    bin_dir = root / "fake-bin"
    bin_dir.mkdir()
    run(["git", "init", "-q", "--bare", "--initial-branch=main", str(remote)])
    run(["git", "init", "-q", "--initial-branch=main", str(work)])
    gh_log = fake_gh(bin_dir, work)
    run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "add", "pr"], cwd=work)
    run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "init"], cwd=work)
    run(["git", "remote", "add", "origin", str(remote)], cwd=work)
    run(["git", "push", "-q", "-u", "origin", "main"], cwd=work)
    run(["git", "clone", "-q", str(remote), str(seed)])
    run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "second"], cwd=seed)
    run(["git", "push", "-q", "origin", "main"], cwd=seed)
    remote_head = run(["git", "rev-parse", "HEAD"], cwd=seed).stdout.strip()

    before_refs = ref_state(work)
    before_objects = object_files(work)
    before_fetch_head = (work / ".git" / "FETCH_HEAD").exists()
    env = os.environ.copy()
    env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
    env["FAKE_GH_LOG"] = str(gh_log)
    audit = ["node", str(REPO/"skills/poteto-mode/scripts/worktree-audit.mjs")]

    r = run(audit + ["-b", "origin/main", str(work)], env=env)
    check("worktree-audit read-only exit 0", r.returncode == 0, r.stderr[:200])
    try:
        readonly_data = json.loads(r.stdout)
    except json.JSONDecodeError:
        readonly_data = {}
    check("worktree-audit default PR lookup is not requested", readonly_data.get("prSource") == "not-requested", str(readonly_data.get("prSource")))
    check("worktree-audit default does not spawn gh", not gh_log.exists() or gh_log.read_text(encoding="utf-8") == "", gh_log.read_text(encoding="utf-8") if gh_log.exists() else "")
    check("worktree-audit leaves origin refs unchanged", ref_state(work) == before_refs)
    check("worktree-audit leaves object files unchanged", object_files(work) == before_objects)
    check("worktree-audit leaves FETCH_HEAD unchanged", (work / ".git" / "FETCH_HEAD").exists() == before_fetch_head)

    if gh_log.exists():
        gh_log.unlink()
    r = run(audit + ["--include-prs", "-b", "origin/main", str(work)], env=env)
    check("worktree-audit explicit PR opt-in exit 0", r.returncode == 0, r.stderr[:200])
    try:
        optin_data = json.loads(r.stdout)
    except json.JSONDecodeError:
        optin_data = {}
    check("worktree-audit explicit PR opt-in uses gh", optin_data.get("prSource") == "gh", str(optin_data.get("prSource")))
    check("worktree-audit explicit PR opt-in spawns gh once", gh_log.exists() and len(gh_log.read_text(encoding="utf-8").splitlines()) == 1, gh_log.read_text(encoding="utf-8") if gh_log.exists() else "missing")

    r = run(audit + ["--fetch", "-b", "origin/main", str(work)], env=env)
    check("worktree-audit explicit fetch opt-in exit 0", r.returncode == 0, r.stderr[:200])
    check("worktree-audit explicit fetch advances origin ref", f"refs/remotes/origin/main {remote_head}" in ref_state(work), ref_state(work))
    check("worktree-audit explicit fetch writes FETCH_HEAD", (work / ".git" / "FETCH_HEAD").exists())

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

# --- statechart usage ---
r = run(NODE + [str(REPO/"skills/statechart/scripts/statechart.ts")])
check("statechart usage nonzero", r.returncode != 0)
check("statechart usage text", "SPEC" in (r.stdout + r.stderr))

print(f"\n{len(passed)} passed, {len(failures)} failed")
sys.exit(1 if failures else 0)
