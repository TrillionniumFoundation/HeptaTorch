"""Finite source/byte-boundary tests only; never run Torch or a NLL worker."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTRACT = {
  "path": "continuation/nll252_fixed_reference_only_v1/contract.py",
  "blob_sha": "1a4caa8b38b2f02cf2742941b90f096809d4529e",
  "bytes": 14780,
  "sha256": "5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"
}
OPERATIONS = json.loads(r'''[{"name":"explicit-reference-only-module-scope","before":"\"\"\"Actual reference process and raw fixed-wheel custody, with a pure reader.\n\nThe original eleven predicates are re-evaluated from exact lock, installed\nversion/metadata/RECORD/PEP610, and original pip bytes. Source paths in receipts\nare producer labels; archive reads use local evidence paths. No Torch operation\nor subprocess is started by read().\n\"\"\"","after":"\"\"\"Fixed NLL252 reference-only process and raw fixed-wheel custody.\n\nDerived from the complete original pinned_reference_custody.py. The original\neleven predicates, full wheel and installed-member checks, actual mappings,\nprocess identity, complete streams and 300-second child gate remain present.\nThe only environment specialization removes the original AVX2 override, because\nthe unchanged NLL worker requires the default CPU dispatch environment. The\nreference script/helper/context roles are explicit. This reader grants no\nnative result, comparison result, or NLL252 numerical qualification.\nNo Torch operation or subprocess is started by read().\n\"\"\""},{"name":"fixed-reference-only-producer-role","before":"    repo,out=Path(repository).resolve(),Path(directory).resolve()\n    capsule=out/'reference-custody';capsule.mkdir(exist_ok=False)","after":"    repo,out=Path(repository).resolve(),Path(directory).resolve()\n    require(allow_unverified_local is False\n            and Path(script).resolve()==repo/'continuation/nll252_fixed_reference_only_v1/reference.py',\n            'only the fixed original NLL252 reference wrapper with strict installation admission')\n    capsule=out/'reference-custody';capsule.mkdir(exist_ok=False)"},{"name":"preserve-NLL-default-CPU-domain","before":"    os.environ['ATEN_CPU_CAPABILITY']='avx2'\n","after":""},{"name":"producer-context-schema","before":"context=dict(schema='heptatorch.pinned-reference.context.v1',local_observed_oracle=allow_unverified_local,","after":"context=dict(schema='heptatorch.nll252.reference-only.context.v1',local_observed_oracle=allow_unverified_local,"},{"name":"reader-fixed-script-no-local-mode","before":"    require(script_relative.startswith('tests/') and script_relative.endswith('/reference.py')\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')","after":"    require(script_relative=='continuation/nll252_fixed_reference_only_v1/reference.py' and allow is False,\n            'fixed NLL252 reference-only script role and strict installation mode')"},{"name":"reader-context-schema","before":"context['schema']=='heptatorch.pinned-reference.context.v1'","after":"context['schema']=='heptatorch.nll252.reference-only.context.v1'"},{"name":"reader-exact-default-CPU-environment-transition","before":"    expected_environment=dict(BASE_ENVIRONMENT,ATEN_CPU_CAPABILITY='avx2',\n        TORCHINDUCTOR_CACHE_DIR=paths['output']+'/reference-custody/torchinductor-cache')","after":"    expected_environment=dict(BASE_ENVIRONMENT,\n        TORCHINDUCTOR_CACHE_DIR=paths['output']+'/reference-custody/torchinductor-cache')"},{"name":"reader-exact-specialized-helper-entity","before":"context['helper']==dict(path=paths['repository']+'/tests/pinned_reference_custody.py',","after":"context['helper']==dict(path=paths['repository']+'/continuation/nll252_fixed_reference_only_v1/reference_custody.py',"},{"name":"reader-environment-message","before":"'only the two exact declared child environment initializations are permitted'","after":"'only the exact NLL cache-directory initialization is permitted; no CPU override'"}]''')
TEST_NAMES = [
  "test_complete_runtime_union_and_compilation",
  "test_custody_full_forward_and_inverse",
  "test_thirty_original_function_bodies",
  "test_original_eleven_predicate_ast",
  "test_original_four_controls_and_population",
  "test_no_preworker_numeric_side_effects",
  "test_exact_unused_worker_arguments",
  "test_empty_original_bytes_and_three_identities",
  "test_symlink_and_nonregular_rejection",
  "test_exclusive_write_never_replaces_original",
  "test_process_projection_and_two_stdout_documents",
  "test_root_engineering_bounds_and_original_supervisor"
]
REPOSITORY = INPUT = K = None

def whole(path, pin):
    raw = Path(path).read_bytes()
    if (len(raw) != pin["bytes"] or hashlib.sha256(raw).hexdigest() != pin["sha256"]
            or hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest() != pin["blob_sha"]):
        raise AssertionError("complete finite-test source identity: " + str(path))
    return raw

def function_regions(raw):
    lines = raw.decode().splitlines(keepends=True)
    return {n.name: "".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

class SourceBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="nll-reference-finite-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def source(self, relative):
        pin = next(p for p in INPUT["files"] if p["path"] == relative)
        return whole(REPOSITORY / relative, pin)

    def test_complete_runtime_union_and_compilation(self):
        files = INPUT["files"]
        self.assertEqual(len(files), len({p["path"] for p in files}))
        self.assertEqual(INPUT["file_count"], len(files))
        self.assertEqual(INPUT["full_file_bytes"], sum(p["bytes"] for p in files))
        self.assertEqual(INPUT["python_count"], sum(p["path"].endswith(".py") for p in files))
        for pin in files:
            raw = whole(REPOSITORY / pin["path"], pin)
            if pin["path"].endswith(".py"):
                compile(raw, str(REPOSITORY / pin["path"]), "exec", dont_inherit=True, optimize=0)
        self.assertFalse(any(n == "torch" or n.startswith("torch.") for n in sys.modules))

    def test_custody_full_forward_and_inverse(self):
        before = self.source("tests/pinned_reference_custody.py").decode()
        after = self.source(PREFIX + "reference_custody.py").decode()
        forward = before
        for op in OPERATIONS:
            self.assertEqual(forward.count(op["before"]), 1, op["name"])
            forward = forward.replace(op["before"], op["after"], 1)
        self.assertEqual(forward, after)
        inverse = after
        for op in reversed(OPERATIONS):
            if op["after"]:
                self.assertEqual(inverse.count(op["after"]), 1, op["name"])
                inverse = inverse.replace(op["after"], op["before"], 1)
            else:
                anchor = "    os.environ['TORCHINDUCTOR_CACHE_DIR']=str(capsule/'torchinductor-cache')"
                self.assertEqual(inverse.count(anchor), 1)
                inverse = inverse.replace(anchor, op["before"] + anchor, 1)
        self.assertEqual(inverse, before)

    def test_thirty_original_function_bodies(self):
        old = function_regions(self.source("tests/pinned_reference_custody.py"))
        new = function_regions(self.source(PREFIX + "reference_custody.py"))
        self.assertEqual(set(old), set(new))
        self.assertEqual(len(old), 32)
        self.assertEqual({n for n in old if old[n] != new[n]}, {"begin", "read"})
        self.assertEqual(sum(old[n] == new[n] for n in old), 30)

    def test_original_eleven_predicate_ast(self):
        tree = ast.parse(self.source("tests/pytorch_oracle.py"))
        found = [n.value for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "CHECKS" for t in n.targets)]
        self.assertEqual(len(found), 1)
        self.assertIsInstance(found[0], ast.Dict)
        self.assertEqual([k.value for k in found[0].keys],
            ["python_matches","platform_matches","version_backend_matches","git_matches_oracle_build_pin",
             "distribution_version_matches","direct_url_matches","direct_url_archive_sha256_matches",
             "pip_report_url_matches","pip_report_archive_sha256_matches","pip_report_version_matches","pip_report_requested"])
        self.assertNotIn("AVX2", ast.unparse(found[0]))
        self.assertNotIn("ATEN_CPU_CAPABILITY", ast.unparse(found[0]))
        old = function_regions(self.source("tests/pinned_reference_custody.py"))
        new = function_regions(self.source(PREFIX + "reference_custody.py"))
        for n in ("checks_from_original","read_reference","read_wheel_entities","prepare_installed"):
            self.assertEqual(old[n], new[n])

    def test_original_four_controls_and_population(self):
        p = K.CONTROL_PREFIX
        plan = json.loads(self.source(p + "PLAN.json"))
        semantic = json.loads(self.source(p + "CONTROL_SEMANTIC_LOCK.json"))
        self.source(p + "worker.py"); self.source(p + "comparator.py")
        self.assertEqual(semantic, {k: plan[k] for k in ("cases", "comparison_policy")})
        self.assertEqual(len(plan["cases"]), 252)
        self.assertEqual(len({c["id"] for c in plan["cases"]}), 252)
        self.assertTrue(plan["controls_frozen_before_NLLLoss_implementation"])
        self.assertEqual(plan["torch_version"], "2.15.0+cpu")
        self.assertEqual(plan["torch_git"], "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e")

    def test_no_preworker_numeric_side_effects(self):
        forbidden = {"manual_seed","seed","set_num_threads","set_num_interop_threads",
                     "use_deterministic_algorithms","set_grad_enabled"}
        for p in ("reference.py","prepare.py","contract.py","run.py"):
            tree = ast.parse(self.source(PREFIX + p))
            calls = [n.func for n in ast.walk(tree) if isinstance(n, ast.Call)]
            self.assertFalse(any(isinstance(f, ast.Attribute) and f.attr in forbidden for f in calls), p)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    target = ast.unparse(node).split("=", 1)[0]
                    self.assertNotIn("mkldnn", target); self.assertNotIn("deterministic", target)
        raw = self.source(PREFIX + "reference_custody.py").decode()
        self.assertNotIn("os.environ['ATEN_CPU_CAPABILITY']=", raw)
        self.assertNotIn('os.environ["ATEN_CPU_CAPABILITY"]=', raw)

    def test_exact_unused_worker_arguments(self):
        out = self.root / "out"
        args = K.worker_argv(REPOSITORY, out)
        self.assertEqual(args[:3], [str(REPOSITORY / K.CONTROL_PREFIX / "worker.py"), "--backend", "reference"])
        mapping = dict(zip(args[1::2], args[2::2]))
        self.assertEqual(set(mapping), {"--backend","--plan","--output","--client","--native","--expected"})
        ignored = K.unused_arguments(out)
        self.assertEqual([mapping["--" + k] for k in ("client","native","expected")], list(ignored.values()))
        record = K.check_unused(out)
        self.assertFalse(record["native_image_bound"]); self.assertFalse(record["read_for_native_identity"])
        self.assertFalse(any(Path(v).exists() for v in ignored.values()))

    def test_empty_original_bytes_and_three_identities(self):
        path = self.root / "empty.bin"
        fact = K.save_raw(path, b"")
        raw, reread = K.complete(path)
        self.assertEqual(raw, b""); self.assertEqual(fact, reread)
        self.assertEqual({k: fact[k] for k in ("blob_sha","bytes","sha256")}, K.identity(b""))
        self.assertEqual(fact["blob_sha"], "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")
        self.assertEqual(fact["sha256"], "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_symlink_and_nonregular_rejection(self):
        path = self.root / "original"
        K.save_raw(path, b"original UTF8\n")
        link = self.root / "alias"; link.symlink_to(path)
        with self.assertRaises(ValueError): K.complete(link)
        with self.assertRaises(ValueError): K.complete(self.root)
        self.assertEqual(path.read_bytes(), b"original UTF8\n")

    def test_exclusive_write_never_replaces_original(self):
        path = self.root / "original"
        K.save_raw(path, b"first\x00original")
        with self.assertRaises(FileExistsError): K.save_raw(path, b"replacement")
        self.assertEqual(path.read_bytes(), b"first\x00original")

    def test_process_projection_and_two_stdout_documents(self):
        parent = self.source(PREFIX + "run.py").decode()
        custody = self.source(PREFIX + "reference_custody.py").decode()
        self.assertIn('custody_view = dict(report, actual_process=dict(pid=actual["pid"]', parent)
        self.assertIn('report["actual_process"] == actual == invocation["actual_process"]', parent)
        self.assertIn("report['actual_process']==dict(pid=actual['pid'],argv=argv,python=actual['python'])", custody)
        self.assertIn('originals["expected_worker_stdout"] + child_packet', parent)
        self.assertIn('phases["reference"]["streams"]["stderr"]["raw"] == b""', parent)
        child = ast.parse(self.source(PREFIX + "reference.py"))
        self.assertTrue(any(isinstance(n, ast.ExceptHandler) and isinstance(n.type, ast.Name)
                            and n.type.id == "SystemExit" for n in ast.walk(child)))
        self.assertIn("sys.argv = saved_argv", ast.unparse(child))

    def test_root_engineering_bounds_and_original_supervisor(self):
        b = INPUT["bounds"]
        self.assertEqual(b["reference_worker_seconds"], 300); self.assertEqual(b["job_seconds"], 2700)
        names = ["reference_worker_seconds","supervisor_cleanup_and_EOF_reserve_seconds","source_setup_seconds",
                 "official_torch_install_seconds","official_support_install_seconds","complete_installed_preparation_seconds",
                 "independent_complete_readback_seconds","emission_and_retention_seconds","job_margin_seconds"]
        self.assertEqual(sum(b[n] for n in names), 2700)
        self.assertFalse(b["existing_SOURCE_cold_or_other_time_limits_changed"])
        self.assertFalse(b["workflow_or_actual_invocation_authorized_by_this_file_alone"])
        self.assertEqual(b["full_payload_console_limit_bytes"], 2097152)
        s = self.source("tests/current_runtime_process.py").decode()
        for literal in ("except BaseException as error:", "pidfd_send_signal",
                        "env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}"):
            self.assertIn(literal, s)
        self.assertNotIn("ATEN_CPU_CAPABILITY", s)

class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs); self.records = []
    def addSuccess(self, test):
        super().addSuccess(test); self.records.append(dict(method=test._testMethodName, status="PASS"))
    def addError(self, test, error):
        super().addError(test, error); self.records.append(dict(method=test._testMethodName, status="ERROR"))
    def addFailure(self, test, error):
        super().addFailure(test, error); self.records.append(dict(method=test._testMethodName, status="FAIL"))
    def addSkip(self, test, reason):
        super().addSkip(test, reason); self.records.append(dict(method=test._testMethodName, status="SKIP", reason=reason))

def run_suite(repository, output, input_value):
    global REPOSITORY, INPUT, K
    REPOSITORY, INPUT = Path(repository), input_value
    raw = whole(REPOSITORY / CONTRACT["path"], CONTRACT)
    K = types.ModuleType("fixed_reference_finite_contract"); K.__file__ = str(REPOSITORY / CONTRACT["path"])
    exec(compile(raw, K.__file__, "exec", dont_inherit=True, optimize=0), K.__dict__)
    if INPUT["finite_test_names"] != TEST_NAMES or INPUT["finite_test_count"] != len(TEST_NAMES):
        raise ValueError("complete explicit finite test roster")
    suite = unittest.TestSuite(SourceBoundaryTests(name) for name in TEST_NAMES)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    clean = (result.testsRun == len(TEST_NAMES) and result.wasSuccessful() and not result.skipped
             and not result.expectedFailures and not result.unexpectedSuccesses)
    value = dict(schema="heptatorch.nll252.reference-only.finite-source-tests.v1",
        status="PASS_FINITE_SOURCE_BOUNDARIES_ONLY" if clean else "FAIL_FINITE_SOURCE_BOUNDARIES",
        tests_run=result.testsRun, test_names=TEST_NAMES, records=result.records,
        failures=len(result.failures), errors=len(result.errors), skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures), unexpected_successes=len(result.unexpectedSuccesses),
        complete_failure_diagnostics=[dict(method=t._testMethodName, text=text) for t,text in result.failures],
        complete_error_diagnostics=[dict(method=t._testMethodName, text=text) for t,text in result.errors],
        actual_python=sys.version, Torch_imported=any(n == "torch" or n.startswith("torch.") for n in sys.modules),
        original_worker_executed=False, original_comparator_executed=False,
        numeric_or_native_case_population_added=False, native_qualification=False)
    K.save_json(Path(output) / "FINITE-RESULT.json", value)
    print(json.dumps(value, sort_keys=True, allow_nan=False), flush=True)
    return value

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("complete fixed finite test input")
    args.output.mkdir(parents=True, exist_ok=False)
    value = run_suite(args.repository.resolve(strict=True), args.output.resolve(strict=True), json.loads(raw))
    return 0 if value["status"] == "PASS_FINITE_SOURCE_BOUNDARIES_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
