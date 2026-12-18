"""Offline contract tests. Only GitHub, time and the git transport are simulated."""
import base64
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import dot_publish as p


def workflow(name):
    return yaml.load((ROOT / ".github/workflows" / name).read_text(), Loader=yaml.BaseLoader)


INGRESS, RELAY, PAGES = map(workflow, (p.INGRESS_FILE, p.PUBLISH_FILE, p.PAGES_FILE))
BASE, BEFORE, TREE = "a" * 40, "b" * 40, "c" * 40
OWNER = dict(login="druidream", type="User", id=7624568)
REPO = dict(full_name=p.REPO, private=False, fork=False, id=42, default_branch="main")
NOW = 1777770000
# Simulated. Ingress is not registered yet; production code resolves that id from the workflow path.
SIMULATED_INGRESS_WORKFLOW_ID = 111
IDS = {p.INGRESS_FILE: SIMULATED_INGRESS_WORKFLOW_ID,
       p.PUBLISH_FILE: 456228245, p.PAGES_FILE: 456149170}


def git_hash(kind, data):
    return subprocess.check_output(["git", "hash-object", "-t", kind, "--stdin"], input=data).decode().strip()


class GitHub:
    def __init__(self):
        self.blobs = set()
        self.token = "offline"
        self.refs = {"main": BASE}
        self.objects, self.runs, self.jobs = {}, {}, {}
        self.writes, self.queries = [], []
        self.before = {name: b"original" for name in p.REQUIRED}
        self.after = dict(self.before, **{"README.md": b"changed"})
        self.commit = None
        self.bad_commit = False

    def blob(self, content):
        oid = p.blob_sha(content)
        self.objects[oid] = content
        return oid

    def run(self, number, file, event, branch, title, sha=BASE, status="completed", at=NOW):
        run = dict(id=number, workflow_id=IDS[file], path=".github/workflows/" + file,
                   repository=REPO.copy(), head_repository=REPO.copy(), actor=OWNER.copy(),
                   triggering_actor=OWNER.copy(), event=event, head_branch=branch, head_sha=sha,
                   display_title=title, created_at=p.utc(at), run_attempt=1, status=status,
                   conclusion="success" if status == "completed" else None)
        self.runs[number] = run
        return run

    def finish(self, number, wf, successes):
        run = self.runs[number]
        run.update(status="completed", conclusion="success")
        self.jobs[number] = [
            dict(name=job.get("name", key), run_id=number, head_sha=run["head_sha"],
                 status="completed", conclusion="success" if key in successes else "skipped")
            for key, job in wf["jobs"].items()
        ]

    def __call__(self, method, url, data=None, missing_ok=False):
        parsed = urlsplit(url)
        path, query = parsed.path, dict(parse_qsl(parsed.query))
        if method != "GET":
            self.writes.append((method, path, data))
        if path.startswith("/git/ref/heads/"):
            branch = path.removeprefix("/git/ref/heads/")
            if missing_ok and branch not in self.refs:
                return None
            return dict(ref="refs/heads/" + branch, object=dict(type="commit", sha=self.refs[branch]))
        if path == "/git/matching-refs/heads/" + p.PREFIX:
            return [dict(ref="refs/heads/" + b) for b in self.refs if b.startswith(p.PREFIX)]
        if path.startswith("/git/blobs/"):
            oid = path.split("/")[-1]
            assert oid in self.blobs
            raw = self.objects[oid]
            return dict(sha=oid, encoding="base64", content=base64.b64encode(raw).decode(), size=len(raw))
        if path == "/git/commits/" + BASE:
            return dict(sha=BASE, tree={"sha": BEFORE})
        if path.startswith("/git/trees/"):
            oid = path.split("/")[-1]
            files = {BEFORE: self.before, TREE: self.after}[oid]
            return dict(sha=oid, truncated=False, tree=[
                dict(path=k, mode="100644", type="blob", size=len(v), sha=self.blob(v))
                for k, v in files.items()])
        if path.startswith("/actions/workflows/"):
            file = path.split("/")[3]
            if not path.endswith("/runs"):
                return dict(id=IDS[file], path=".github/workflows/" + file, state="active")
            self.queries.append((file, query))
            rows = [r for r in self.runs.values() if r["workflow_id"] == IDS[file]]
            for key, field in (("event", "event"), ("branch", "head_branch"), ("head_sha", "head_sha")):
                if key in query:
                    rows = [r for r in rows if r[field] == query[key]]
            if "created" in query:
                assert query["created"].startswith(">=")
                rows = [r for r in rows if r["created_at"] >= query["created"][2:]]
            offset = (int(query["page"]) - 1) * 100
            return dict(total_count=len(rows), workflow_runs=rows[offset:offset + 100])
        if path.startswith("/actions/runs/"):
            number = int(path.split("/")[3])
            if path.endswith("/jobs"):
                assert path == f"/actions/runs/{number}/attempts/1/jobs"
                return dict(total_count=len(self.jobs[number]), jobs=self.jobs[number])
            return self.runs[number]
        if path == "/git/commits" and method == "POST":
            # Serialize the payload independently and ask Git for its object ID.
            lines = ["tree " + data["tree"], "parent " + data["parents"][0]]
            for role in ("author", "committer"):
                meta = data[role]
                lines.append(f"{role} {meta['name']} <{meta['email']}> {p.timestamp(meta['date'])} +0000")
            raw = "\n".join(lines + ["", data["message"]]).encode()
            sha = "0" * 40 if self.bad_commit else git_hash("commit", raw)
            bot = dict(id=41898282, login="github-actions[bot]", type="Bot")
            self.commit = dict(sha=sha, parents=[{"sha": data["parents"][0]}], author=bot, committer=bot,
                               commit={**data, "tree": {"sha": data["tree"]}})
            return {"sha": sha}
        if path == "/commits":
            assert query == {"sha": self.commit["sha"], "per_page": "1"}
            return [self.commit]
        if path == "/git/refs/heads/main" and method == "PATCH":
            assert data == {"sha": self.commit["sha"], "force": False}
            self.refs["main"] = data["sha"]
            return {}
        raise AssertionError((method, path))


class Protocol(unittest.TestCase):
    def setUp(self):
        self.api = GitHub()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "output"
        env = patch.dict(os.environ, GITHUB_OUTPUT=str(self.out))
        env.start()
        self.addCleanup(env.stop)
        self.fields = dict(repo=p.REPO, version="v3", mode="probe", base=BASE, tree=TREE,
                           subject="ci: check release", body="Verify the tree.", nonce="1" * 32,
                           expires=NOW + 900)

    def request(self, number=10, **overrides):
        self.out.write_text("")
        raw = json.dumps({**self.fields, **overrides}).encode()
        oid = self.api.blob(raw)
        branch = p.PREFIX + oid
        self.api.refs[branch] = BASE
        create = dict(ref=branch, ref_type="branch", repository=REPO, sender=OWNER.copy())
        env = dict(GITHUB_REPOSITORY=p.REPO, GITHUB_EVENT_NAME="create", GITHUB_RUN_ATTEMPT="1",
                   GITHUB_SHA=BASE, GITHUB_REF="refs/heads/" + branch, GITHUB_ACTOR="druidream",
                   GITHUB_ACTOR_ID="7624568", GITHUB_TRIGGERING_ACTOR="druidream")
        p.execute("ingress", self.api, create, env, NOW)
        up = self.api.run(number, p.INGRESS_FILE, "create", branch, "ingress")
        self.api.finish(number, INGRESS, {"admit"})
        title = RELAY["run-name"].replace("${{ github.event.workflow_run.head_branch }}", branch)
        title = title.replace("${{ github.event.workflow_run.id }}", str(number))
        self.api.run(number + 1, p.PUBLISH_FILE, "workflow_run", "main", title, status="in_progress")
        self.event = {"action": "completed", "workflow_run": copy.deepcopy(up)}
        self.env = dict(env, GITHUB_EVENT_NAME="workflow_run", GITHUB_REF="refs/heads/main",
                        GITHUB_RUN_ID=str(number + 1), MANIFEST=oid, RUNNER_TEMP=str(self.root / str(number)))
        return oid

    def outputs(self):
        return dict(line.split("=", 1) for line in self.out.read_text().splitlines())

    def execute(self, operation, now=NOW):
        p.execute(operation, self.api, self.event, self.env, now)

    def probe(self):
        oid = self.request()
        self.execute("admit")
        self.execute("test")
        self.assertEqual(self.api.writes, [])
        self.assertEqual(self.outputs()["mode"], "probe")
        self.api.finish(11, RELAY, {"admit", "test", "probe", "cleanup"})
        del self.api.refs[p.PREFIX + oid]
        return dict(mode="publish", nonce="2" * 32, probe_manifest=oid, probe_run=11,
                    candidate=self.outputs()["candidate"], expires=NOW + 1500)

    def publish(self):
        fields = self.probe()
        self.request(20, **fields)
        self.execute("admit")
        self.env["PROBE_STARTED"] = self.outputs()["started"]
        self.execute("test")
        return fields["candidate"]

    def test_real_probe_to_promotion(self):
        sha = self.publish()
        self.assertEqual(self.api.writes, [])
        self.api.blobs.clear()
        with patch.object(p.time, "time", return_value=NOW + 10):
            self.execute("promote")
        self.assertEqual(self.outputs()["promoted"], sha)
        self.assertEqual(self.api.refs["main"], sha)
        self.assertEqual([m for m, _, _ in self.api.writes], ["POST", "PATCH"])
        self.assertNotIn(p.blob_sha(b"changed"), self.api.blobs)
        with self.assertRaisesRegex(p.ReleaseError, "stale"):
            self.execute("promote")

    def test_manifest_integrity(self):
        raw = json.dumps(self.fields).encode()
        oid = git_hash("blob", raw)
        self.assertEqual(p.parse_manifest(raw, oid, NOW)["manifest"], oid)
        with self.assertRaises(p.ReleaseError):
            p.parse_manifest(raw + b" ", oid, NOW)
        cases = [dict(mode=[]), dict(nonce="abc"), dict(version="v2"), dict(expires=NOW),
                 dict(expires=NOW + 1801), dict(extra=1), dict(body="Dot-Run: 1"), dict(repo="other"),
                 dict(subject="ci: ok\nbad"), dict(mode="publish"), dict(base="x")]
        invalid = [json.dumps({**self.fields, **case}).encode() for case in cases]
        for bad in invalid + [b'{"mode":"probe",' + raw[1:]]:
            with self.subTest(bad=bad), self.assertRaises(p.ReleaseError):
                p.parse_manifest(bad, p.blob_sha(bad), NOW)

    def test_fixture_and_allowlist(self):
        self.api.after = {**self.api.before, p.FIXTURE: p.FIXTURE_BYTES}
        self.request(mode="dry-run")
        self.execute("admit")
        self.assertEqual(self.outputs()["mode"], "dry-run")
        self.assertNotIn("candidate", self.outputs())
        self.api.after[p.FIXTURE] = b"incorrect"
        with self.assertRaisesRegex(p.ReleaseError, "fixture"):
            self.execute("test")
        for path in (".github/scripts/dot_publish.py", ".github/workflows/pages.yml", "package.json",
                     "src/main.ts", "../escape"):
            self.api.after = {**self.api.before, path: b"modified"}
            with self.subTest(path=path), self.assertRaises(p.ReleaseError):
                p.tree_plan(self.api, self.fields)
        self.assertFalse(self.api.writes)

    def test_invalid_authority(self):
        self.request()
        for number in (10, 11):
            original = self.api.runs[number]
            for change in [dict(actor=dict(OWNER, id=1)), dict(triggering_actor=dict(OWNER, type="Bot")),
                           dict(head_repository=dict(REPO, fork=True)), dict(head_sha=TREE),
                           dict(event="pull_request"), dict(path="fake"), dict(run_attempt=2)]:
                self.api.runs[number] = dict(original, **change)
                with self.subTest(number=number, change=change), self.assertRaises(p.ReleaseError):
                    self.execute("admit")
            self.api.runs[number] = original
        self.api.jobs[10][0]["conclusion"] = "skipped"
        with self.assertRaisesRegex(p.ReleaseError, "ingress"):
            self.execute("admit")

    def test_ingress_identity_ref_and_retry(self):
        oid = self.request()
        branch = p.PREFIX + oid
        env = dict(self.env, GITHUB_EVENT_NAME="create", GITHUB_REF="refs/heads/" + branch)
        event = dict(ref=branch, ref_type="branch", sender=OWNER, repository=REPO)
        for change in [dict(sender=dict(OWNER, id=1)), dict(ref_type="tag"),
                       dict(repository=dict(REPO, private=True)), dict(ref="dot-publish-v3-probe/" + oid)]:
            with self.subTest(change=change), self.assertRaises(p.ReleaseError):
                p.execute("ingress", self.api, {**event, **change}, env, NOW)
        for change in [dict(GITHUB_RUN_ATTEMPT="2"), dict(GITHUB_TRIGGERING_ACTOR="other"),
                       dict(GITHUB_REF="refs/tags/" + branch), dict(GITHUB_SHA=TREE)]:
            with self.subTest(change=change), self.assertRaises(p.ReleaseError):
                p.execute("ingress", self.api, event, {**env, **change}, NOW)
        self.env["GITHUB_RUN_ATTEMPT"] = "2"
        for op in ("admit", "promote", "deploy", "cleanup"):
            with self.subTest(operation=op), self.assertRaises(p.ReleaseError):
                self.execute(op)
        self.assertFalse(self.api.writes)

    def test_probe_binding_and_job_identity(self):
        fields = self.probe()
        for n, change in enumerate((dict(nonce=self.fields["nonce"]), dict(subject="ci: other"),
                                    dict(body="Replaced."), dict(tree=BEFORE))):
            self.request(30 + n * 2, **{**fields, **change})
            with self.subTest(change=change), self.assertRaisesRegex(p.ReleaseError, "probe mismatch"):
                self.execute("admit")
        self.request(20, **fields)
        self.api.runs[11]["run_attempt"] = 2
        with self.assertRaises(p.ReleaseError):
            self.execute("admit")
        self.api.runs[11]["run_attempt"] = 1
        self.api.runs[11]["display_title"] += "other"
        with self.assertRaises(p.ReleaseError):
            self.execute("admit")
        self.assertFalse(self.api.writes)

    def test_moved_baseline_and_transport(self):
        self.publish()
        for ref in ("main", p.PREFIX + self.env["MANIFEST"]):
            self.api.refs[ref] = TREE
            with self.subTest(ref=ref), self.assertRaisesRegex(p.ReleaseError, "stale"):
                self.execute("promote")
            self.api.refs[ref] = BASE
        self.assertFalse(self.api.writes)

    def test_history_replay_and_concurrency(self):
        self.request()
        for n in range(1001):
            self.api.run(1000 + n, p.PUBLISH_FILE, "workflow_run", "main", "old", at=NOW - 90000)
        for n in range(110):
            self.api.run(3000 + n, p.PUBLISH_FILE, "workflow_run", "main", "other")
        pending = self.api.run(12, p.PUBLISH_FILE, "workflow_run", "main", "other", status="pending")
        self.execute("admit")
        pending["display_title"] = self.api.runs[11]["display_title"]
        with self.assertRaisesRegex(p.ReleaseError, "duplicate"):
            self.execute("admit")
        self.api.runs[13] = dict(self.api.runs[10], id=13)
        with self.assertRaisesRegex(p.ReleaseError, "replayed"):
            self.execute("admit")

    def test_foreign_candidate_and_expired_probe(self):
        fields = self.probe()
        self.request(20, **dict(fields, candidate="9" * 40))
        with self.assertRaisesRegex(p.ReleaseError, "candidate"):
            self.execute("admit")
        self.request(30, **fields)
        with self.assertRaisesRegex(p.ReleaseError, "expired"):
            self.execute("admit", NOW + 901)
        self.api.jobs[11][1]["conclusion"] = "skipped"
        with self.assertRaisesRegex(p.ReleaseError, "evidence"):
            self.execute("admit")
        self.assertFalse(self.api.writes)

    def test_wrong_created_commit_never_moves_main(self):
        self.publish()
        self.api.bad_commit = True
        with patch.object(p.time, "time", return_value=NOW), self.assertRaisesRegex(p.ReleaseError, "different"):
            self.execute("promote")
        self.assertEqual(self.api.refs["main"], BASE)
        self.assertEqual(len(self.api.writes), 1)

    def test_expiry_before_main_update(self):
        self.publish()
        cfg = p.load_request(self.api, self.event, self.env, NOW)
        with self.assertRaisesRegex(p.ReleaseError, "expired before"):
            p.promote(self.api, cfg, NOW, clock=iter([NOW, NOW + 901]).__next__)
        self.assertEqual(self.api.refs["main"], BASE)

    def pages(self, sha, success=True):
        self.api.run(33, p.PAGES_FILE, "workflow_dispatch", "main", "pages", sha=sha)
        self.api.finish(33, PAGES, {"test", "deploy"} if success else {"test"})

    def test_deploy_after_expiry_and_cleanup(self):
        sha = self.publish()
        with patch.object(p.time, "time", return_value=NOW):
            self.execute("promote")
        self.env["PROMOTED"] = self.outputs()["promoted"]
        self.api.refs = {"main": sha}
        self.api.objects.clear()
        self.pages(sha)
        self.execute("deploy", NOW + 4000)
        self.assertEqual(len(self.api.writes), 2)
        self.pages(sha, False)
        with self.assertRaisesRegex(p.ReleaseError, "skipped"):
            self.execute("deploy", NOW + 4000)
        self.api.runs[33]["conclusion"] = "failure"
        with self.assertRaisesRegex(p.ReleaseError, "failed"):
            self.execute("deploy", NOW + 4000)
        self.assertEqual(len(self.api.writes), 2)

    def test_dispatch_once_and_handle_visibility_delay(self):
        def api(method, path, data=None, missing_ok=False):
            if method == "POST":
                self.assertEqual(path, "/actions/workflows/pages.yml/dispatches")
                self.assertEqual(data, {"ref": "main", "inputs": {"expected_sha": BASE}})
                self.api.writes.append((method, path, data))
                return {}
            return self.api(method, path, data, missing_ok)

        def tick(seconds):
            if seconds == 15:
                self.pages(BASE)
        p.dispatch(api, BASE, sleep=tick)
        self.assertEqual(len(self.api.writes), 1)
        self.api.runs.clear()
        p.dispatch(api, BASE, sleep=lambda _: self.pages(BASE))
        self.assertEqual(len(self.api.writes), 1)

    def test_cleanup_guard_and_orphan_recovery(self):
        oid = self.request()
        branch = p.PREFIX + oid
        with patch.object(subprocess, "run") as git:
            self.api.refs[branch] = TREE
            with self.assertRaisesRegex(p.ReleaseError, "moved"):
                self.execute("cleanup")
            with self.assertRaisesRegex(p.ReleaseError, "invalid cleanup"):
                p.delete_transport(self.api, "main", BASE)
            self.api.refs[branch] = BASE
            p.sweep(self.api, NOW)
            self.api.runs[10]["actor"]["id"] = 1
            with self.assertRaises(p.ReleaseError):
                p.sweep(self.api, NOW + 4000)
            git.assert_not_called()
            self.api.runs[10]["actor"] = OWNER.copy()

            def run(args, **kwargs):
                if "push" in args:
                    self.assertIn("--force-with-lease=refs/heads/" + branch + ":" + BASE, args)
                    self.assertEqual(args[-1], ":refs/heads/" + branch)
                    del self.api.refs[branch]
            git.side_effect = run
            p.sweep(self.api, NOW + 4000)
            self.execute("cleanup")
            self.assertEqual(self.api.refs, {"main": BASE})

    def test_workflow_boundaries(self):
        self.assertEqual(INGRESS["on"], "create")
        self.assertEqual(INGRESS["jobs"]["admit"]["permissions"], {"contents": "read"})
        self.assertEqual(RELAY["on"]["workflow_run"]["workflows"], [INGRESS["name"]])
        self.assertEqual(RELAY["permissions"], {})
        self.assertIn("ref=$GITHUB_SHA", RELAY["env"]["DOT_LOADER"])
        jobs = RELAY["jobs"]
        self.assertEqual(jobs["probe"]["permissions"], {})
        self.assertEqual(jobs["test"]["permissions"], {"contents": "read"})
        self.assertEqual(jobs["promote"]["permissions"], {"contents": "write"})
        self.assertEqual(jobs["deploy"]["permissions"], {"contents": "read", "actions": "write"})
        self.assertEqual(jobs["promote"]["needs"], ["admit", "test"])
        self.assertEqual(jobs["deploy"]["needs"], "promote")
        self.assertIn("needs.promote.outputs.promoted", str(jobs["deploy"]))
        for key, job in jobs.items():
            if "write" in job["permissions"].values():
                self.assertNotIn("actions/checkout", str(job))
                self.assertNotIn("npm ", str(job))
                self.assertNotIn("needs.test.outputs", str(job))
        self.assertNotIn("GH_TOKEN", jobs["test"]["steps"][-1]["env"])
        self.assertNotIn("secrets.", str(jobs["test"]))

    def test_csapp_allowlist_and_hosting_controls(self):
        allowed = ("README.md", "AGENTS.md", "docs/note.md", "site/explorations/cache/index.html",
                   "tests/test_preview.py")
        for path in allowed:
            self.api.after = dict(self.api.before, **{path: b"changed"})
            with self.subTest(path=path):
                self.assertIn(path, p.tree_plan(self.api, self.fields))
        blocked = ("LICENSE", "package.json", ".github/workflows/pages.yml",
                   ".github/scripts/dot_publish.py", "src/main.ts")
        for path in blocked:
            self.api.after = dict(self.api.before, **{path: b"changed"})
            with self.subTest(path=path), self.assertRaisesRegex(p.ReleaseError, "allowlist|unsafe"):
                p.tree_plan(self.api, self.fields)
        for path in ("site/cname", "site/.nojekyll", "site/CNAME"):
            self.api.after = dict(self.api.before, **{path: b"changed"})
            with self.subTest(path=path), self.assertRaisesRegex(p.ReleaseError, "hosting|unsafe"):
                p.tree_plan(self.api, self.fields)
        self.api.after = dict(self.api.before, **{".env.example": b"changed"})
        with self.assertRaisesRegex(p.ReleaseError, "unsafe"):
            p.tree_plan(self.api, self.fields)
        self.api.after = {k: v for k, v in self.api.before.items() if k != "site/index.html"}
        with self.assertRaisesRegex(p.ReleaseError, "required file missing"):
            p.tree_plan(self.api, self.fields)
        self.assertNotIn(".env.example", (ROOT / ".github/scripts/dot_publish.py").read_text())
        self.assertFalse(self.api.writes)

    def test_relay_uses_the_existing_native_suite(self):
        text = (ROOT / ".github/workflows/dot-publish.yml").read_text()
        self.assertIn('cd "$RUNNER_TEMP/csapp-publish-staged"\n          python3 -m unittest discover -s tests -v\n', text)
        self.assertIn('Path(env["RUNNER_TEMP"]) / "csapp-publish-staged"',
                      (ROOT / ".github/scripts/dot_publish.py").read_text())
        for banned in ("npm ", "npm ci", "vite", "supabase", "VITE_", "setup-node", "actions/setup-node"):
            self.assertNotIn(banned, text)
        self.assertNotIn("secrets.", text[text.index("  test:"):text.index("  probe:")])

    def test_expected_sha_mismatch_and_skipped_deploy(self):
        dispatch = PAGES["on"]["workflow_dispatch"]["inputs"]["expected_sha"]
        self.assertEqual(dispatch["required"], "false")
        self.assertIn("!inputs.expected_sha || inputs.expected_sha == github.sha", PAGES["jobs"]["test"]["if"])
        self.assertIn("!inputs.expected_sha || inputs.expected_sha == github.sha", PAGES["jobs"]["deploy"]["if"])
        self.assertIn("needs.test.result == 'success'", PAGES["jobs"]["deploy"]["if"])
        self.assertIn("push", PAGES["on"])
        self.assertEqual(PAGES["jobs"]["test"]["steps"][-1]["with"]["path"], "site")
        self.assertEqual(PAGES["jobs"]["deploy"]["environment"]["name"], "github-pages")
        self.assertEqual(PAGES["jobs"]["deploy"]["permissions"]["contents"], "read")
        steps = PAGES["jobs"]["deploy"]["steps"]
        self.assertIn("git/ref/heads/main", steps[0]["run"])
        self.assertIn("GITHUB_SHA", steps[0]["run"])
        self.assertIn("deploy-pages", steps[1]["uses"])
        sha = "d" * 40
        self.api.refs["main"] = sha
        self.api.run(33, p.PAGES_FILE, "workflow_dispatch", "main", "pages", sha=sha)
        self.api.finish(33, PAGES, {"test"})
        with self.assertRaisesRegex(p.ReleaseError, "skipped"):
            p.dispatch(self.api, sha, sleep=lambda _seconds: None)
        self.assertFalse(self.api.writes)

    def test_baseline_and_migrated_tree(self):
        self.assertEqual(p.REPO, "druidream/csapp-explorer")
        self.assertEqual(p.OWNER, 7624568)
        self.assertEqual(p.PUBLISH_WORKFLOW_ID, IDS[p.PUBLISH_FILE])
        self.assertEqual(p.PAGES_WORKFLOW_ID, IDS[p.PAGES_FILE])
        self.assertNotIn("INGRESS_WORKFLOW_ID", vars(p))
        self.assertNotIn("457836427", (ROOT / ".github/scripts/dot_publish.py").read_text())
        baseline = "4b02cbf44de7101ba02eb18bf2c609c3f395a3ff"
        subprocess.check_call(["git", "merge-base", "--is-ancestor", baseline, "HEAD"], cwd=ROOT)
        for path in p.REQUIRED:
            self.assertTrue((ROOT / path).is_file(), path)
        tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
        migrated = {
            ".github/workflows/dot-ref-ingress.yml",
            ".github/workflows/dot-publish.yml",
            ".github/workflows/pages.yml",
            ".github/scripts/dot_publish.py",
            ".github/tests/test_dot_publish.py",
            "docs/MAINTENANCE.md",
        }
        for path in tracked + list(migrated):
            parts = path.split("/")
            for index, bit in enumerate(parts):
                allowed = p.COMPONENT.fullmatch(bit) or (bit in {".github", ".gitignore"} and index == 0)
                self.assertTrue(allowed, path)
        committed = set(subprocess.check_output(
            ["git", "diff", "--name-only", baseline, "HEAD"], cwd=ROOT, text=True).splitlines())
        dirty = set()
        status = subprocess.check_output(["git", "status", "--porcelain", "-uall"], cwd=ROOT, text=True)
        for line in status.splitlines():
            path = line[3:]
            dirty.add(path.split(" -> ", 1)[-1])
        changed = committed | dirty
        self.assertTrue(migrated <= changed)

        def releasable(path):
            parts = path.split("/")
            return (path in p.ROOT_FILES or (len(parts) > 1 and parts[0] in p.FOLDERS)
                    and path.lower() not in p.HOSTING)

        self.assertTrue(all(path in migrated or releasable(path) for path in changed), sorted(changed))


if __name__ == "__main__":
    unittest.main(buffer=True)
