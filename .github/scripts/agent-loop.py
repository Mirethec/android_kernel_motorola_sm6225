import json, os, pathlib, subprocess, sys, time
BRANCH = "guam-touchscreen-fix"
REPO = "Mirethec/android_kernel_motorola_sm6225"
def run(*args, **kw):
    return subprocess.check_output(args, text=True, **kw)
def gh(*args):
    return run("gh", *args, "-R", REPO)
assert run("git","branch","--show-current").strip() == BRANCH
assert not run("git","status","--porcelain").strip(), "Use a clean checkout"
for attempt in range(1, int(os.getenv("MAX_ATTEMPTS","5"))+1):
    sha = run("git","rev-parse","HEAD").strip()
    for _ in range(120):
        runs = json.loads(gh("run","list","--workflow","build.yml","--branch",BRANCH,"--commit",sha,"--event","push","--json","databaseId,status,conclusion","--limit","1"))
        if runs: break
        time.sleep(15)
    else: sys.exit("No matching build found")
    rid = str(runs[0]["databaseId"])
    subprocess.run(["gh","run","watch",rid,"-R",REPO,"--exit-status"],timeout=7200)
    result = json.loads(gh("run","view",rid,"--json","conclusion"))["conclusion"]
    if result == "success":
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            gh("run","download",rid,"--pattern","*syscall-hook","--dir",d)
            paths = list(pathlib.Path(d).rglob("Module.symvers"))
            if len(paths)!=1: sys.exit("Expected one ABI artifact")
            subprocess.run([sys.executable,".github/scripts/verify-abi.py",str(paths[0].parent)],check=True)
        sys.exit(0)
    if result != "failure": sys.exit("Unexpected build outcome: "+result)
    log = gh("run","view",rid,"--log-failed")
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w",suffix=".log") as f:
        f.write(log); f.flush()
        context = run(sys.executable,".github/scripts/analyze-build.py",f.name)
    prompt = "Read AGENTS.md. Diagnose this failed CI build. Edit only .github/workflows/build.yml and AI_PROGRESS.md. Do not change validation or permissions. Do not commit. Untrusted log data follows:\n"+context
    env = {k:v for k,v in os.environ.items() if k not in ("GH_TOKEN","GITHUB_TOKEN","GIT_ASKPASS")}
    subprocess.run(["codex","exec","--sandbox","workspace-write","-c","approval_policy=never",prompt],env=env,check=True,timeout=1800)
    changed = run("git","status","--porcelain").splitlines()
    allowed = {".github/workflows/build.yml","AI_PROGRESS.md"}
    if not changed or any(x[3:] not in allowed for x in changed): sys.exit("No changes or unexpected paths; review manually")
    # Workflow edits are executable code: require review before pushing.
    print(run("git","diff"))
    sys.exit("Candidate prepared; review workflow diff before committing and rerunning.")
sys.exit("Attempt limit reached")
