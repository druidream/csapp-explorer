"""Dot v3. Only the test job materializes a release tree. All other jobs use metadata."""
import base64
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO = "druidream/csapp-explorer"
OWNER = 7624568
PUBLISH_WORKFLOW_ID = 456228245
PAGES_WORKFLOW_ID = 456149170
INGRESS_FILE = "dot-ref-ingress.yml"
PUBLISH_FILE = "dot-publish.yml"
PAGES_FILE = "pages.yml"
PREFIX = "dot-publish-v3/"
REF_RE = re.compile(r"dot-publish-v3/[0-9a-f]{40}")
SHA = re.compile(r"[0-9a-f]{40}")
NONCE = re.compile(r"[0-9a-f]{32}")
COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}")
FIXTURE = "docs/dot-publish-v3-fixture.txt"
FIXTURE_BYTES = b"Public Dot publish v3 fixture.\n"
ROOT_FILES = {"AGENTS.md", "README.md"}
FOLDERS = {"docs", "site", "tests"}
HOSTING = {"site/cname", "site/.nojekyll"}
REQUIRED = ("site/index.html", "tests/test_preview.py",
            ".github/workflows/pages.yml", ".github/workflows/dot-publish.yml",
            ".github/workflows/dot-ref-ingress.yml", ".github/scripts/dot_publish.py")
MAX_FILES = 200
MAX_FILE_BYTES = 1_000_000
MAX_TREE_BYTES = 8_000_000
MAX_MANIFEST = 2048
MAX_TTL = 1800
MAX_SUBJECT = 72
MAX_BODY = 720
MAX_BODY_LINES = 10
MAX_BODY_LINE = 88
CONVENTIONAL = re.compile(
    r"(?:feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\([a-z0-9]+(?:[/-][a-z0-9]+)*\))?!?: [A-Za-z0-9].*"
)
MESSAGE_TEXT = re.compile(r"[A-Za-z0-9 .,:;!?()/#_+*=\[\]'\x22%&-]+")
TRAILER = re.compile(r"\s*[A-Za-z][A-Za-z0-9-]*\s*:")
COAUTHOR = "Co-authored-by: OpenAI Dot <noreply@openai.com>"
BOT = {"name": "github-actions[bot]",
       "email": "41898282+github-actions[bot]@users.noreply.github.com"}
BOT_ID = 41898282
MODES = {"dry-run", "probe", "publish"}
BASE_FIELDS = {"repo", "version", "mode", "base", "tree", "subject", "body", "nonce", "expires"}
PUBLISH_FIELDS = BASE_FIELDS | {"probe_manifest", "probe_run", "candidate"}


class ReleaseError(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise ReleaseError(reason)


def unique(pairs):
    result = dict(pairs)
    need(len(result) == len(pairs), "duplicate JSON key")
    return result


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def timestamp(value):
    need(isinstance(value, str) and value.endswith("Z"), "bad time")
    return int(dt.datetime.fromisoformat(value[:-1] + "+00:00").timestamp())


def utc(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GitHub:
    def __init__(self, token):
        need(bool(token), "Missing job token")
        self.token = token
        self.opener = build_opener(NoRedirect())
        self.blobs = set()

    def __call__(self, method, path, data=None, missing_ok=False):
        need(path.startswith("/") and not path.startswith("//"), "Invalid API path")
        need(not path.startswith("/commits/"), "commit patches are not required")
        if path.startswith("/git/blobs/"):
            need(path.split("/")[-1] in self.blobs, "unapproved blob")
        url = "https://api.github.com/repos/" + REPO + path
        request = Request(
            url, method=method, data=None if data is None else json.dumps(data).encode(),
            headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                     "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with self.opener.open(request, timeout=20) as response:
                payload = response.read(20_000_001)
                need(len(payload) <= 20_000_000, "API response too large")
                return json.loads(payload) if payload else {}
        except HTTPError as err:
            if err.code == 404 and missing_ok:
                return None
            raise ReleaseError("GitHub API " + method + " returned HTTP " + str(err.code)) from None


def message_fields(subject, body):
    need(type(subject) is str and 1 <= len(subject) <= MAX_SUBJECT and subject == subject.strip()
         and CONVENTIONAL.fullmatch(subject) and MESSAGE_TEXT.fullmatch(subject), "invalid subject")
    need(type(body) is str and len(body) <= MAX_BODY and body == body.strip(), "invalid body")
    if body:
        lines = body.split("\n")
        need(len(lines) <= MAX_BODY_LINES and "\n\n\n" not in body
             and all(line and len(line) <= MAX_BODY_LINE and line == line.strip()
                     and MESSAGE_TEXT.fullmatch(line) and not TRAILER.match(line)
                     for line in lines), "invalid body lines")


def commit_message(subject, body, manifest_sha, run_id):
    message_fields(subject, body)
    need(SHA.fullmatch(manifest_sha) and type(run_id) is int and 0 < run_id < 10**18, "message binding")
    lines = [subject, ""]
    if body:
        lines.extend([body, ""])
    lines.extend(["Dot-Protocol: v3", "Dot-Manifest: " + manifest_sha,
                  "Dot-Run: " + str(run_id), COAUTHOR])
    return "\n".join(lines)


def parse_manifest(raw, oid, now):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_MANIFEST and raw.isascii(), "manifest size")
    need(blob_sha(raw) == oid, "manifest hash mismatch")
    try:
        data = json.loads(raw, object_pairs_hook=unique)
    except ReleaseError:
        raise
    except ValueError:
        raise ReleaseError("manifest must be plain JSON") from None
    need(type(data) is dict, "manifest object")
    mode = data.get("mode")
    need(type(mode) is str and mode in MODES, "unsupported mode")
    need(set(data) == (PUBLISH_FIELDS if mode == "publish" else BASE_FIELDS),
         "unexpected or missing manifest fields")
    need(data.get("repo") == REPO and data.get("version") == "v3", "repo or version")
    for key in ("base", "tree"):
        need(type(data[key]) is str and SHA.fullmatch(data[key]), "invalid SHA")
    if mode == "publish":
        need(type(data["candidate"]) is str and SHA.fullmatch(data["candidate"])
             and data["candidate"] != data["base"], "invalid candidate")
        need(type(data["probe_manifest"]) is str and SHA.fullmatch(data["probe_manifest"])
             and data["probe_manifest"] != oid, "invalid probe manifest")
        need(type(data["probe_run"]) is int and 0 < data["probe_run"] < 10**18, "invalid probe run")
    need(type(data["nonce"]) is str and NONCE.fullmatch(data["nonce"]), "invalid nonce")
    need(type(data["expires"]) is int and now < data["expires"] <= now + MAX_TTL, "expired or excessive TTL")
    message_fields(data.get("subject"), data.get("body"))
    data["manifest"] = oid
    return data


def decode_blob(raw, oid, limit):
    need(isinstance(raw, dict) and raw.get("sha") == oid and raw.get("encoding") == "base64",
         "unexpected Git blob response")
    need(type(raw.get("size")) is int and 0 <= raw["size"] <= limit, "invalid blob metadata")
    content = base64.b64decode("".join(str(raw.get("content", "")).split()), validate=True)
    need(len(content) == raw["size"] and blob_sha(content) == oid, "blob byte verification failed")
    return content


def read_blob(api, oid, limit):
    need(SHA.fullmatch(oid), "invalid blob id")
    return decode_blob(api("GET", "/git/blobs/" + oid), oid, limit)


def tip(api, name, missing=False):
    data = api("GET", "/git/ref/heads/" + name, missing_ok=missing)
    if data is None:
        return None
    value = data.get("object") or {}
    need(data.get("ref") == "refs/heads/" + name and value.get("type") == "commit"
         and SHA.fullmatch(value.get("sha", "")), "unexpected branch reference")
    return value["sha"]


def tree_files(api, oid):
    data = api("GET", "/git/trees/" + oid + "?recursive=1")
    need(data.get("sha") == oid and data.get("truncated") is False, "invalid or truncated tree")
    files = {}
    for row in data.get("tree", []):
        path = row.get("path", "")
        parts = path.split("/")
        need(all(COMPONENT.fullmatch(bit) or (bit in {".github", ".gitignore"} and i == 0)
                 for i, bit in enumerate(parts)), "unsafe Git path")
        typ, mode = row.get("type"), row.get("mode")
        if typ == "tree":
            need(mode == "040000", "unexpected tree mode")
            continue
        need(typ == "blob" and mode == "100644", "only regular files are accepted")
        ident, size = row.get("sha"), row.get("size")
        need(SHA.fullmatch(ident or "") and type(size) is int and 0 <= size <= MAX_FILE_BYTES,
             "invalid blob metadata")
        need(path not in files, "duplicate blob path")
        files[path] = (ident, size)
    need(0 < len(files) <= MAX_FILES and sum(item[1] for item in files.values()) <= MAX_TREE_BYTES,
         "source tree exceeds configured limits")
    return files


def tree_plan(api, cfg):
    commit = api("GET", "/git/commits/" + cfg["base"])
    need(commit.get("sha") == cfg["base"] and SHA.fullmatch((commit.get("tree") or {}).get("sha", "")),
         "could not verify base commit")
    before = tree_files(api, commit["tree"]["sha"])
    after = tree_files(api, cfg["tree"])
    changes = [path for path in sorted(before.keys() | after.keys()) if before.get(path) != after.get(path)]
    need(changes, "no changes to publish")
    for path in REQUIRED:
        need(path in after, "required file missing: " + path)
    if cfg["mode"] == "dry-run":
        need(changes == [FIXTURE] and FIXTURE not in before, "dry-run fixture allowlist")
        api.blobs.add(after[FIXTURE][0])
        content = read_blob(api, after[FIXTURE][0], 128)
        need(content == FIXTURE_BYTES, "unexpected fixture bytes")
        return after
    for path in changes:
        parts = path.split("/")
        need(path in ROOT_FILES or (len(parts) > 1 and parts[0] in FOLDERS),
             "path is outside the release allowlist: " + path)
        need(path.lower() not in HOSTING, "hosting controls are protected")
    return after


def materialize(api, files, root):
    root.mkdir(parents=True, exist_ok=False)
    api.blobs.update(oid for oid, _ in files.values())
    base = root.resolve()
    for path, (oid, size) in files.items():
        relative = Path(path)
        need(not relative.is_absolute() and ".." not in relative.parts, "unsafe Git path")
        out = root / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        need(base == out.resolve() or base in out.resolve().parents, "path escape")
        out.write_bytes(read_blob(api, oid, MAX_FILE_BYTES))
        need(out.stat().st_size == size, "blob byte verification failed")


def commit_view(api, oid):
    rows = api("GET", "/commits?sha=" + oid + "&per_page=1")
    need(type(rows) is list and len(rows) == 1 and rows[0].get("sha") == oid, "commit identity missing")
    return rows[0]


def verify_commit(api, oid, cfg, message):
    row = commit_view(api, oid)
    inner = row.get("commit") or {}
    need([item.get("sha") for item in row.get("parents") or []] == [cfg["base"]], "unexpected parent")
    need((inner.get("tree") or {}).get("sha") == cfg["tree"], "unexpected tree")
    need(inner.get("message") == message, "commit message differs from request")
    for role in ("author", "committer"):
        user = row.get(role) or {}
        git = inner.get(role) or {}
        need(user.get("id") == BOT_ID and user.get("login") == "github-actions[bot]"
             and user.get("type") == "Bot" and git.get("name") == BOT["name"]
             and git.get("email") == BOT["email"], "bot attribution not verified")
    return row


def manifest(api, oid, now):
    api.blobs.add(oid)
    return parse_manifest(read_blob(api, oid, MAX_MANIFEST), oid, now)


def owner(user):
    return user.get("id") == OWNER and user.get("login") == "druidream" and user.get("type") == "User"


def runtime(env, event):
    need(env["GITHUB_REPOSITORY"] == REPO and env["GITHUB_EVENT_NAME"] == event
         and env["GITHUB_RUN_ATTEMPT"] == "1" and SHA.fullmatch(env["GITHUB_SHA"]), "wrong runtime")
    if event != "create":
        need(env["GITHUB_REF"] == "refs/heads/main", "default branch only")
    if event != "schedule":
        need(env["GITHUB_ACTOR"] == env["GITHUB_TRIGGERING_ACTOR"] == "druidream"
             and env["GITHUB_ACTOR_ID"] == str(OWNER), "unexpected actor")


def ingress(api, event, env, now):
    repo, branch = event["repository"], event["ref"]
    need(repo["full_name"] == REPO and repo["private"] is False and repo["fork"] is False
         and repo["default_branch"] == "main" and owner(event["sender"]), "invalid create identity")
    need(event["ref_type"] == "branch" and REF_RE.fullmatch(branch)
         and env["GITHUB_REF"] == "refs/heads/" + branch, "invalid create ref")
    cfg = manifest(api, branch[len(PREFIX):], now)
    need(tip(api, branch) == cfg["base"] == env["GITHUB_SHA"] == tip(api, "main"), "stale baseline")
    print(json.dumps({"result": "identity_accepted", "manifest": cfg["manifest"],
                      "mode": cfg["mode"], "actor_id": OWNER, "base": cfg["base"]}))


def workflow(api, name, pinned=None):
    row = api("GET", "/actions/workflows/" + name)
    need(row["path"] == ".github/workflows/" + name and row["state"] == "active"
         and type(row["id"]) is int and (pinned is None or row["id"] == pinned), "wrong workflow")
    return row["id"]


def same_repo(run):
    repo, head = run["repository"], run["head_repository"]
    return (type(repo["id"]) is int and repo["id"] == head["id"] and repo["full_name"] == head["full_name"] == REPO
            and repo["private"] is False and head["private"] is False
            and repo["fork"] is False and head["fork"] is False)


def verified_run(api, run_id, name, wf_id, event):
    need(type(run_id) is int and 0 < run_id < 10**18, "invalid run id")
    run = api("GET", f"/actions/runs/{run_id}")
    need(run["id"] == run_id and same_repo(run) and owner(run["actor"]) and owner(run["triggering_actor"])
         and run["run_attempt"] == 1 and run["event"] == event and run["workflow_id"] == wf_id
         and run["path"] == ".github/workflows/" + name and SHA.fullmatch(run["head_sha"]),
         "unexpected workflow run")
    return run


def jobs(api, run):
    result = api("GET", f"/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs?per_page=100")
    rows = result["jobs"]
    found = {job["name"]: job["conclusion"] for job in rows}
    need(0 < result["total_count"] == len(rows) == len(found) <= 100
         and all(j["run_id"] == run["id"] and j["head_sha"] == run["head_sha"]
                 and j["status"] == "completed" for j in rows), "ambiguous job evidence")
    return found


def runs(api, name, **filters):
    # Only bounded searches. Never use truncated results as proof of absence.
    rows, total = [], None
    for page in range(1, 11):
        query = urlencode(dict(filters, per_page=100, page=page))
        data = api("GET", f"/actions/workflows/{name}/runs?{query}")
        if total is None:
            total = data["total_count"]
        need(0 <= total < 1000 and data["total_count"] == total, "ambiguous run count")
        rows.extend(data["workflow_runs"])
        if len(rows) >= total:
            break
        need(len(data["workflow_runs"]) == 100, "incomplete run page")
    need(total == len(rows) == len({r["id"] for r in rows}), "incomplete run query")
    return rows


def transport(api, branch, upstream_id=None):
    need(REF_RE.fullmatch(branch), "bad transport branch")
    rows = runs(api, INGRESS_FILE, event="create", branch=branch)
    need(len(rows) == 1 and (upstream_id is None or rows[0]["id"] == upstream_id),
         "missing or replayed transport")
    run = verified_run(api, rows[0]["id"], INGRESS_FILE, workflow(api, INGRESS_FILE), "create")
    need(run["head_branch"] == branch and run["status"] == "completed", "wrong transport")
    return run


def publisher(api, run_id, up, cfg, live):
    run = verified_run(api, run_id, PUBLISH_FILE, PUBLISH_WORKFLOW_ID, "workflow_run")
    need(up["conclusion"] == "success" and jobs(api, up) == {"admit": "success"}, "ingress rejected")
    need(run["head_branch"] == "main" and run["head_sha"] == cfg["base"] == up["head_sha"]
         and run["display_title"] == f"{up['head_branch']}@{up['id']}", "publisher binding")
    started = timestamp(run["created_at"])
    need(cfg["expires"] - MAX_TTL <= timestamp(up["created_at"]) <= started < cfg["expires"],
         "invalid request lifetime")
    if live:
        need(run["status"] == "in_progress" and run["conclusion"] is None, "inactive publisher")
    else:
        need(run["status"] == "completed" and run["conclusion"] == "success", "probe failed")
        evidence = jobs(api, run)
        need(all(evidence.get(key) == "success" for key in ("admit", "test", "probe", "cleanup"))
             and all(evidence.get(key) == "skipped" for key in ("promote", "deploy")),
             "probe job evidence mismatch")
    # Duplicate deliveries fail closed. Unrelated pending runs do not block admission.
    rows = runs(api, PUBLISH_FILE, event="workflow_run", head_sha=cfg["base"],
                created=">=" + utc(cfg["expires"] - MAX_TTL))
    need([r["id"] for r in rows if r["display_title"] == run["display_title"]] == [run_id],
         "missing or duplicate publisher")
    return started


def candidate(cfg, run_id, started):
    # Identical bytes to Git's single-parent commit format. No trailing newline in the message.
    message = commit_message(cfg["subject"], cfg["body"], cfg["manifest"], run_id)
    person = f"{BOT['name']} <{BOT['email']}> {started} +0000"
    raw = (f"tree {cfg['tree']}\nparent {cfg['base']}\nauthor {person}\n"
           f"committer {person}\n\n{message}").encode("ascii")
    digest = hashlib.sha1(b"commit " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    identity = dict(BOT, date=utc(started))
    return digest, dict(message=message, tree=cfg["tree"], parents=[cfg["base"]],
                        author=identity, committer=identity)


def probe_binding(api, cfg, now):
    old = manifest(api, cfg["probe_manifest"], now)
    need(old["mode"] == "probe" and old["nonce"] != cfg["nonce"]
         and all(old[k] == cfg[k] for k in ("base", "tree", "subject", "body")), "probe mismatch")
    return old


def output(key, value):
    need(re.fullmatch(r"[a-z_]+", key) and re.fullmatch(r"[a-z0-9-]{1,40}", str(value)), "unsafe output")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="ascii") as stream:
        print(f"{key}={value}", file=stream)


def admit(api, event, env, now):
    need(event["action"] == "completed", "unexpected event action")
    incoming = event["workflow_run"]
    branch = incoming["head_branch"]
    up = transport(api, branch, incoming["id"])
    need(all(up[k] == incoming[k] for k in ("head_sha", "event", "workflow_id", "run_attempt", "conclusion"))
         and up["head_sha"] == env["GITHUB_SHA"], "wrong upstream event")
    # Transport ownership is independent of manifest validity. Never pass the branch as shell code.
    oid = branch[len(PREFIX):]
    output("transport", oid)
    cfg = manifest(api, oid, now)
    need(tip(api, branch) == cfg["base"] == tip(api, "main"), "stale baseline")
    workflow(api, PUBLISH_FILE, PUBLISH_WORKFLOW_ID)
    run_id = int(env["GITHUB_RUN_ID"])
    started = publisher(api, run_id, up, cfg, live=True)
    if cfg["mode"] == "publish":
        old = probe_binding(api, cfg, now)
        prior = transport(api, PREFIX + old["manifest"])
        started = publisher(api, cfg["probe_run"], prior, old, live=False)
        need(candidate(old, cfg["probe_run"], started)[0] == cfg["candidate"], "candidate mismatch")
        output("started", started)
    elif cfg["mode"] == "probe":
        output("candidate", candidate(cfg, run_id, started)[0])
    tree_plan(api, cfg)
    output("mode", cfg["mode"])


def load_request(api, event, env, now):
    oid = env["MANIFEST"]
    branch = PREFIX + oid
    need(SHA.fullmatch(oid) and event["workflow_run"]["head_branch"] == branch, "pointer mismatch")
    cfg = manifest(api, oid, now)
    need(cfg["base"] == env["GITHUB_SHA"] == tip(api, branch) == tip(api, "main"), "stale request")
    return cfg


def promote(api, cfg, started, clock=None):
    clock = clock or time.time
    need(cfg["mode"] == "publish", "publish only")
    old = probe_binding(api, cfg, int(clock()))
    oid, payload = candidate(old, cfg["probe_run"], started)
    need(oid == cfg["candidate"], "candidate mismatch")
    tree_plan(api, cfg)
    need(tip(api, "main") == cfg["base"], "main changed")
    created = api("POST", "/git/commits", payload)
    need(created["sha"] == oid, "GitHub returned a different commit")
    verify_commit(api, oid, cfg, payload["message"])
    need(tip(api, PREFIX + cfg["manifest"]) == cfg["base"] == tip(api, "main"), "ref moved")
    need(int(clock()) < min(cfg["expires"], old["expires"]), "expired before promotion")
    api("PATCH", "/git/refs/heads/main", {"sha": oid, "force": False})
    need(tip(api, "main") == oid, "promotion could not be verified")
    output("promoted", oid)


def pages_state(api, oid):
    rows = runs(api, PAGES_FILE, head_sha=oid, branch="main")
    if not rows:
        return "absent"
    need(len(rows) == 1, "multiple Pages runs, inspect manually")
    run = rows[0]
    need(same_repo(run) and run["workflow_id"] == PAGES_WORKFLOW_ID
         and run["path"] == ".github/workflows/pages.yml" and run["head_sha"] == oid
         and run["head_branch"] == "main" and run["event"] in ("push", "workflow_dispatch"),
         "unexpected Pages run")
    if run["status"] != "completed":
        return "pending"
    need(run["conclusion"] == "success", "Pages run failed")
    result = jobs(api, run)
    need(result.get("test") == "success", "Pages test not verified")
    need(result.get("deploy") == "success", "Pages deployment skipped or failed")
    return "verified"


def dispatch(api, oid, sleep=time.sleep):
    # Input comes only from the trusted promotion job in this attempt, never from the build.
    need(SHA.fullmatch(oid) and tip(api, "main") == oid, "stale deployment")
    workflow(api, PAGES_FILE, PAGES_WORKFLOW_ID)
    state = pages_state(api, oid)
    if state == "absent":
        sleep(5)
        state = pages_state(api, oid)
        if state == "absent":
            need(tip(api, "main") == oid, "stale dispatch")
            api("POST", "/actions/workflows/pages.yml/dispatches",
                {"ref": "main", "inputs": {"expected_sha": oid}})
    for _ in range(84):
        if state != "verified":
            sleep(15)
            state = pages_state(api, oid)
        if state == "verified":
            need(tip(api, "main") == oid, "main moved during deployment")
            print("deployment_verified", oid)
            return
    raise ReleaseError("Pages result unknown, inspect existing runs before manual recovery")


def delete_transport(api, branch, expected):
    need(REF_RE.fullmatch(branch) and SHA.fullmatch(expected), "invalid cleanup target")
    current = tip(api, branch, missing=True)
    if current is None:
        return
    need(current == expected, "transport moved, manual inspection required")
    # REST DELETE cannot compare the old tip. A bare repo and an explicit lease need no checkout.
    ref = "refs/heads/" + branch
    auth = base64.b64encode(("x-access-token:" + api.token).encode()).decode()
    with tempfile.TemporaryDirectory() as root:
        subprocess.run(["git", "init", "--bare", "--quiet", root], check=True)
        subprocess.run(["git", "-C", root, "--config-env=http.extraHeader=DOT_AUTH",
                        "-c", "http.followRedirects=false", "push",
                        f"--force-with-lease={ref}:{expected}", f"https://github.com/{REPO}.git", ":" + ref],
                       env={"PATH": os.environ["PATH"], "HOME": root, "GIT_TERMINAL_PROMPT": "0",
                            "DOT_AUTH": "Authorization: Basic " + auth}, check=True, timeout=45)
    need(tip(api, branch, missing=True) is None, "transport still present")
    print("deleted", ref)


def sweep(api, now):
    # Only expired owner-created transports, never infer ownership from a branch prefix alone.
    refs = api("GET", "/git/matching-refs/heads/" + PREFIX)
    failed = False
    for item in refs:
        branch = item["ref"].removeprefix("refs/heads/")
        if not REF_RE.fullmatch(branch) or item["ref"] != "refs/heads/" + branch:
            continue
        try:
            up = transport(api, branch)
            if timestamp(up["created_at"]) + 2 * MAX_TTL < now:
                delete_transport(api, branch, up["head_sha"])
        except (ReleaseError, subprocess.SubprocessError) as exc:
            print("inspect", branch, type(exc).__name__)
            failed = True
    need(not failed, "some transports require manual inspection")


def execute(operation, api, event, env, now):
    runtime(env, {"ingress": "create", "sweep": "schedule"}.get(operation, "workflow_run"))
    if operation == "ingress":
        ingress(api, event, env, now)
    elif operation == "admit":
        admit(api, event, env, now)
    elif operation == "test":
        cfg = load_request(api, event, env, now)
        materialize(api, tree_plan(api, cfg), Path(env["RUNNER_TEMP"]) / "csapp-publish-staged")
    elif operation == "promote":
        promote(api, load_request(api, event, env, now), int(env["PROBE_STARTED"]))
    elif operation == "deploy":
        dispatch(api, env["PROMOTED"])
    elif operation == "cleanup":
        branch = PREFIX + env["MANIFEST"]
        need(branch == event["workflow_run"]["head_branch"]
             and env["GITHUB_SHA"] == event["workflow_run"]["head_sha"], "cleanup binding")
        delete_transport(api, branch, env["GITHUB_SHA"])
    elif operation == "sweep":
        sweep(api, now)
    else:
        raise ReleaseError("unknown operation")


if __name__ == "__main__":
    try:
        execute(sys.argv[1], GitHub(os.environ["GH_TOKEN"]),
                json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()), os.environ, int(time.time()))
    except ReleaseError as error:
        sys.exit(str(error))
