#!/usr/bin/env python3
"""Eight tiny SOURCE-only regressions; no archive, producer, network or reader."""
import argparse, ast, copy, hashlib, json, os, re, stat, sys, tempfile, time, unittest
from pathlib import Path, PurePosixPath

METHODS = (
 "test_01_component_vectors",
 "test_02_original_retainer_physical_order",
 "test_03_index_accepts_retainer_order_and_old_rejects",
 "test_04_runtime_string_sort_still_rejected",
 "test_05_snapshot_string_sort_still_rejected",
 "test_06_source_order_and_duplicates_still_rejected",
 "test_07_path_and_ancestor_guards_unchanged",
 "test_08_inverse_caps_unbound_and_incomplete_preserved",
)
IDS = ("blob_sha", "bytes", "sha256")
TOP = ("runtime/READBACK.json", "runtime/reference/REFERENCE.json",
 "runtime/reference/worker/REPORT.json", "installation/pytorch-install.json",
 "installation/pytorch-reference-support-install.json",
 "installation/pytorch-reference-wheel.whl")
CONFIG = SOURCE_RAW = INPUT_IDENTITY = None

def need(value, message):
    if not value: raise ValueError("path-order-fixture: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(
        b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw, usedforsecurity=False).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def checked_file(repository, relative, maximum=1000000):
    q = PurePosixPath(relative)
    need(type(relative) is str and str(q) == relative and not q.is_absolute()
         and all(p not in ("", ".", "..") for p in q.parts), "fixed relative path")
    p = repository / relative
    need(p.resolve(strict=True) == p and not p.is_symlink(), "canonical source")
    before = p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size <= maximum, "bounded regular source")
    raw = p.read_bytes(); after = p.lstat()
    fields = ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(tuple(getattr(before,k) for k in fields) == tuple(getattr(after,k) for k in fields)
         and len(raw) == before.st_size, "whole source stable")
    return raw

def isolated_consumer(source, filename):
    tree = ast.parse(source, filename=filename)
    names = {"need","same","pin3","decode","relative","required_runtime","index_contract"}
    selected, found = [], set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            selected.append(node); found.add(node.name)
        elif isinstance(node, ast.ClassDef) and node.name == "RecoveryFailure":
            selected.append(node)
        elif isinstance(node, ast.Assign):
            assigned = {n.id for target in node.targets for n in ast.walk(target)
                        if isinstance(n, ast.Name)}
            if assigned and assigned <= {"POLICY","LIMITS","HEX40","HEX64"}:
                selected.append(node)
    need(found == names, "exact isolated function set")
    namespace = dict(json=json, re=re, PurePosixPath=PurePosixPath)
    exec(compile(ast.Module(body=selected, type_ignores=[]), filename,
                 "exec", dont_inherit=True), namespace)
    need(not {"bind","preserve","Network","consume_tar"} & set(namespace),
         "no production/archive/network entry imported")
    return namespace

def isolated_retainer(source, filename):
    tree = ast.parse(source, filename=filename)
    names = {"need","regular","physical_files"}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    need({n.name for n in nodes} == names, "exact retainer file-order helpers")
    namespace = dict(Path=Path, os=os, stat=stat)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), filename,
                 "exec", dont_inherit=True), namespace)
    return namespace

def tiny_index(policy, fixtures):
    repo, output = "/fixture/repository", "/fixture/nll252-reference-101-1"
    files, immutable = [], {}
    def add(member, path, pin):
        files.append(dict(member=member,path=path,**{k:pin[k] for k in IDS},
                          mode=0o644,device=1,inode=len(files)+1,uid=1,gid=1))
    add("package/input.json",repo+"/"+policy["reference_input"]["path"],policy["reference_input"])
    for pin in policy["source20"]: add("source/"+pin["path"],repo+"/"+pin["path"],pin)
    for name in fixtures["runtime_order"]:
        body = b"" if name == ".hidden/empty" else ("tiny:"+name+"\n").encode("utf-8")
        add("runtime/"+name,output+"/"+name,identity(body))
    for name in fixtures["snapshot_order"]:
        pin = dict(identity(("snapshot:"+name+"\n").encode("utf-8")),mode=0o644)
        immutable[name] = pin
        add("installation/pytorch-reference-installed/"+name,
            repo+"/build/pytorch-reference-installed/"+name,pin)
    index = dict(schema="heptatorch.nll252.reference-only.complete-retention-index.v1",
        status="RETAINED_ALL_PRESENT_ORIGINAL_BYTES",
        input=dict(policy["reference_input"],path=repo+"/"+policy["reference_input"]["path"]),
        files=files,file_count=len(files),full_file_bytes=sum(x["bytes"] for x in files),
        required_top_level_missing=list(TOP),saved_independent_reader_status=None,
        original_bytes_reencoded=False,snapshot_modes_preserved=True,
        installed_environment_directory_duplicated=False,
        installed_environment_relation="synthetic metadata only; no environment entity",
        console_is_complete_payload=False,native_qualification=False,
        numerical_comparison_performed=False,full_PyTorch_qualification=False)
    receipt = dict(
        archive=dict(path="/fixture/nll252-reference-retained-101-1/reference-originals.tar.gz"),
        file_count=len(files),full_original_bytes=index["full_file_bytes"],
        required_top_level_missing=list(TOP),saved_independent_reader_status=None,
        status="SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER")
    return index,receipt,dict(run_id=101,run_attempt=1),dict(
        case_ids=["fixture-case-%03d"%i for i in range(252)],immutable=immutable)

def raw_index(index):
    return (json.dumps(index,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")

def reorder_domain(index,prefix,key):
    positions = [i for i,row in enumerate(index["files"]) if row["member"].startswith(prefix)]
    rows = sorted((index["files"][i] for i in positions),key=lambda row:key(row["member"]))
    for i,row in zip(positions,rows): index["files"][i] = row

def recount(index,receipt):
    index["file_count"] = len(index["files"])
    index["full_file_bytes"] = sum(row["bytes"] for row in index["files"])
    receipt["file_count"],receipt["full_original_bytes"] = index["file_count"],index["full_file_bytes"]

class PathOrderPythonFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        need(os.name == "posix","original retainer POSIX Path semantics")
        cls.fixtures = json.loads(SOURCE_RAW["fixtures"])
        cls.old = isolated_consumer(SOURCE_RAW["consumer_before"],CONFIG["sources"]["consumer_before"]["path"])
        cls.new = isolated_consumer(SOURCE_RAW["consumer_after"],CONFIG["sources"]["consumer_after"]["path"])
        cls.retainer = isolated_retainer(SOURCE_RAW["retainer_before"],CONFIG["sources"]["retainer_before"]["path"])

    def fixture(self):
        return tiny_index(self.new["POLICY"],self.fixtures)

    def apply(self,fixture,old=False):
        index,receipt,target,authorities = fixture
        return (self.old if old else self.new)["index_contract"](raw_index(index),receipt,target,authorities)

    def test_01_component_vectors(self):
        for vector in self.fixtures["vectors"]:
            with self.subTest(vector=vector["name"]):
                self.assertEqual(sorted(vector["input"],key=lambda n:PurePosixPath(n).parts),
                                 vector["expected"])
        self.assertNotEqual(sorted(self.fixtures["runtime_order"]),self.fixtures["runtime_order"])

    def test_02_original_retainer_physical_order(self):
        with tempfile.TemporaryDirectory(prefix="path-order-tiny-") as directory:
            root = Path(directory).resolve(strict=True)
            for name in reversed(self.fixtures["physical_names"]):
                target = root/name; target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(b"" if name == ".hidden/empty" else b"tiny\n")
            actual = [p.relative_to(root).as_posix() for p in self.retainer["physical_files"](root)]
            self.assertEqual(actual,self.fixtures["physical_names"])
            self.assertEqual(actual,self.fixtures["runtime_order"])
            self.assertEqual((root/".hidden/empty").read_bytes(),b"")

    def test_03_index_accepts_retainer_order_and_old_rejects(self):
        fixture = self.fixture(); result = self.apply(fixture)
        self.assertEqual([r["member"] for r in result["rows"]],
                         [r["member"] for r in fixture[0]["files"]])
        self.assertTrue(result["snapshot_complete"])
        self.assertFalse(result["reference_task_source_complete_claim"])
        with self.assertRaisesRegex(self.old["RecoveryFailure"],"^complete_original_retainer_member_order$"):
            self.apply(fixture,old=True)

    def test_04_runtime_string_sort_still_rejected(self):
        fixture = self.fixture(); reorder_domain(fixture[0],"runtime/",lambda name:name)
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^complete_original_retainer_member_order$"):
            self.apply(fixture)

    def test_05_snapshot_string_sort_still_rejected(self):
        fixture = self.fixture()
        reorder_domain(fixture[0],"installation/pytorch-reference-installed/",lambda name:name)
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^complete_original_retainer_member_order$"):
            self.apply(fixture)

    def test_06_source_order_and_duplicates_still_rejected(self):
        fixture = self.fixture()
        fixture[0]["files"][1],fixture[0]["files"][2] = fixture[0]["files"][2],fixture[0]["files"][1]
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^complete_original_retainer_member_order$"):
            self.apply(fixture)
        fixture = self.fixture(); fixture[0]["files"].insert(1,copy.deepcopy(fixture[0]["files"][0]))
        recount(fixture[0],fixture[1])
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^unique_bounded_original_members$"):
            self.apply(fixture)
        fixture = self.fixture(); fixture[0]["files"][0]["sha256"] = "0"*64
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^fixed_source_member_every_original_byte$"):
            self.apply(fixture)

    def test_07_path_and_ancestor_guards_unchanged(self):
        for bad in self.fixtures["invalid_relative"]:
            fixture = self.fixture()
            next(r for r in fixture[0]["files"] if r["member"].startswith("runtime/"))["member"] = "runtime/"+bad
            with self.subTest(path=bad),self.assertRaises(self.new["RecoveryFailure"]): self.apply(fixture)
        fixture = self.fixture()
        row = dict(member="runtime/a",path="/fixture/nll252-reference-101-1/a",
                   **identity(b"ancestor"),mode=0o644,device=1,inode=999,uid=1,gid=1)
        fixture[0]["files"].insert(21,row)
        reorder_domain(fixture[0],"runtime/",lambda name:PurePosixPath(name).parts)
        recount(fixture[0],fixture[1])
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^no_regular_member_is_an_ancestor$"):
            self.apply(fixture)

    def test_08_inverse_caps_unbound_and_incomplete_preserved(self):
        for key in ("consumer","hosted"):
            before,after = SOURCE_RAW[key+"_before"],SOURCE_RAW[key+"_after"]; current = before
            for op in CONFIG["transformations"][key]:
                self.assertEqual(current.count(op["before"]),1); current = current.replace(op["before"],op["after"],1)
            self.assertEqual(current,after)
            for op in reversed(CONFIG["transformations"][key]):
                self.assertEqual(current.count(op["after"]),1); current = current.replace(op["after"],op["before"],1)
            self.assertEqual(current,before)
        self.assertEqual(self.old["POLICY"],self.new["POLICY"])
        self.assertEqual(self.old["LIMITS"],self.new["LIMITS"])
        self.assertEqual(self.new["LIMITS"]["work_seconds"],1200)
        self.assertEqual(self.new["LIMITS"]["console_bytes"],2097152)
        ci,hi = json.loads(SOURCE_RAW["consumer_template"]),json.loads(SOURCE_RAW["hosted_template"])
        self.assertEqual(ci["binding_status"],"UNBOUND_NO_NETWORK")
        self.assertEqual(hi["binding_status"],"UNBOUND_NO_CONSUMER_TARGET")
        self.assertEqual(ci["program"],CONFIG["sources"]["consumer_after"])
        self.assertEqual(hi["program"],CONFIG["sources"]["hosted_after"])
        self.assertTrue(all(ci[k] is None for k in ("target","artifact","registration_source","retention_receipt_source")))
        self.assertTrue(all(hi[k] is None for k in ("registered_target","consumer_target","capture_spec",
            "consumer_bound_input","consumer_workflow","persistence_prefix","capture")))
        result = self.apply(self.fixture())
        self.assertFalse(result["numerical_qualification"])
        self.assertFalse(result["original_live_physical_entities_recreated"])
        self.assertFalse(result["reference_task_source_complete_claim"])
        self.assertEqual(len(result["required"]),309); self.assertGreater(len(result["missing_required"]),0)
        fixture = self.fixture(); fixture[1]["status"] = "SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER"
        with self.assertRaisesRegex(self.new["RecoveryFailure"],"^original_retention_status_not_upgraded$"):
            self.apply(fixture)

def main():
    global CONFIG,SOURCE_RAW,INPUT_IDENTITY
    p = argparse.ArgumentParser()
    for name in ("repository","input","input-sha256"): p.add_argument("--"+name,required=True)
    args = p.parse_args(); repository = Path(args.repository).resolve(strict=True)
    raw = checked_file(repository,args.input,65536); INPUT_IDENTITY = identity(raw)
    need(INPUT_IDENTITY["sha256"] == args.input_sha256,"fixed input SHA256")
    CONFIG = json.loads(raw)
    need(CONFIG["schema"] == "heptatorch.nll252.path-order-repair.finite-input.v1","finite input schema")
    need(CONFIG["python_methods"] == list(METHODS),"eight fixed Python methods")
    pins = dict(CONFIG["sources"],**CONFIG["tests"])
    need(len({p["path"] for p in pins.values()}) == len(pins),"unique fixed source paths")
    SOURCE_RAW = {}
    for name,pin in pins.items():
        content = checked_file(repository,pin["path"])
        need(identity(content) == {k:pin[k] for k in IDS},"full source identities: "+name)
        SOURCE_RAW[name] = content.decode("utf-8")
    need(unittest.defaultTestLoader.getTestCaseNames(PathOrderPythonFixtures) == list(METHODS),"exact discovered methods")
    started = time.monotonic()
    result = unittest.TextTestRunner(stream=sys.stderr,verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(PathOrderPythonFixtures))
    complete = (result.testsRun == 8 and result.wasSuccessful() and not result.skipped
                and not result.expectedFailures and not result.unexpectedSuccesses)
    print(json.dumps(dict(schema="heptatorch.nll252.path-order-repair.finite-python-result.v1",
        status="PASS" if complete else "FAIL",tests_run=result.testsRun,expected_methods=list(METHODS),
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
        source_files_verified=len(pins),full_source_bytes=sum(p["bytes"] for p in pins.values()),
        input_identity=INPUT_IDENTITY,elapsed_seconds=time.monotonic()-started,
        production_consumer_executed=False,hosted_factory_executed=False,
        network_or_archive_accessed=False,actual_INDEX_observed=False,
        native_or_numerical_qualification=False),sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    return 0 if complete else 1

if __name__ == "__main__":
    raise SystemExit(main())
