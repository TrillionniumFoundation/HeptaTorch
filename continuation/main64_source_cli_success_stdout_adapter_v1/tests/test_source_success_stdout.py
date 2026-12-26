#!/usr/bin/env python3
"""Finite adapter-only tests, not SOURCE/cold/numeric qualification.

Run with CPython 3.12:
  python3.12 -I -S -B <this-file> --repository <complete-repository>

These tests verify identities/AST without executing the five original programs.
Dispatch doubles and subprocess noise use TEST_ADAPTER_ONLY, never an original
success result. No original build, HIA, report, or numerical population runs.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

ADAPTER = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/source_success_stdout.py","blob_sha":"c133b3b980da4e41bde5ed0853e0130df29a17e7","bytes":10314,"sha256":"fbc3dac9291191e901998fb74db9f822ec4974f5af5f25c4b53c7f86a5174047"}
Q_CANDIDATE = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"443827fa7775e723eeff1cd91352d241b85a8751","bytes":57467,"sha256":"eddc59a9b67bc6f12af1d348aa6d2375d32e2c042ed2619c371f6a1d23120d14"}
Q_BEFORE = {"path":"continuation/main64_nll_projection_reverse_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"af7cbd815f49803d2bc5e1c9b8960f0a3262ed17","bytes":51543,"sha256":"b41e0b294fe0466445738c0cf38b96960c061ef47dbbf507436f3c68a2c16bdb"}
TEST_STATUS = "TEST_ADAPTER_ONLY"
REPOSITORY = None


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def pinned(pin):
    raw = (REPOSITORY / pin["path"]).read_bytes()
    expected = {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("test source identity: " + pin["path"])
    return raw


def functions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    return {node.name: "".join(lines[node.lineno - 1:node.end_lineno])
            for node in tree.body if isinstance(node, ast.FunctionDef)}


def simple_constants(raw):
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name):
                try:
                    result[target.id] = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    pass
    return result


# Restore the complete, independently pinned stdout-adapter parent before
# applying its unchanged eleven-method contract to diagnostic additions.
Q_DIAGNOSTIC_PARENT = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"82013622f792e8f83664830004a2ffd4572cf03b","bytes":52176,"sha256":"a5fdaa1bc6ed483fe3d4fd79047906f2ba2253b7ae14adf4e49f481b18ae9da5"}
DIAGNOSTIC_EXACT_EDITS = [{"before":"def output_tree(P, custody, output):\n    names = [name for name in P.inventory(output) if name not in (\"REPORT.json\", \"FAILURE.json\")]\n    rows, total = {}, 0\n    for name in names:\n        path = P.relative(output, name)\n        raw = custody.read(path, limit=64 << 20)\n        rows[name] = dict(path=str(path), **P.identity(raw))\n        total += len(raw)\n        require(total <= 1 << 30, \"original whole output tree1GiB limit\")\n    require(names == [name for name in P.inventory(output)\n                     if name not in (\"REPORT.json\", \"FAILURE.json\")],\n            \"complete stable output membership\")\n    return dict(files=rows, count=len(rows), bytes=total,\n                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)\n","after":"def output_tree(P, custody, output):\n    names = [name for name in P.inventory(output) if name not in (\"REPORT.json\", \"FAILURE.json\")]\n    rows, total, first_exceeded = {}, 0, None\n    all_initial_files_read = membership_stable = stable_reread = False\n    secondary = secondary_exception = None\n    phase, current_name = \"whole-file-read\", None\n    try:\n        for name in names:\n            current_name = name\n            path = P.relative(output, name)\n            raw = custody.read(path, limit=64 << 20)\n            rows[name] = dict(path=str(path), **P.identity(raw))\n            total += len(raw)\n            if total > 1 << 30 and first_exceeded is None:\n                prefix = dict(files=dict(rows), physical_custody={\n                    key: custody.files[str(P.relative(output, key))] for key in rows})\n                first_exceeded = dict(\n                    path=str(path), relative_path=name,\n                    prefix_count=len(rows), prefix_bytes=total,\n                    prefix_names=list(rows), prefix_identity=P.identity(P.encode(prefix)))\n        all_initial_files_read = True\n        phase, current_name = \"membership-recheck\", None\n        require(names == [name for name in P.inventory(output)\n                          if name not in (\"REPORT.json\", \"FAILURE.json\")],\n                \"complete stable output membership\")\n        membership_stable = True\n        if first_exceeded is not None:\n            phase = \"whole-custody-reread\"\n            custody.stable()\n            stable_reread = True\n    except (OSError, ValueError) as error:\n        if first_exceeded is None:\n            raise\n        secondary_exception = error\n        secondary = dict(phase=phase, relative_path=current_name,\n                         type_module=type(error).__module__,\n                         type=type(error).__name__, message=str(error),\n                         traceback=traceback.format_exc())\n    if first_exceeded is not None:\n        complete = all_initial_files_read and membership_stable and stable_reread and secondary is None\n        groups, identities = {}, {}\n        for name, row in rows.items():\n            group = name.split(\"/\", 1)[0]\n            summary = groups.setdefault(group, dict(count=0, bytes=0))\n            summary[\"count\"] += 1\n            summary[\"bytes\"] += row[\"bytes\"]\n            key = (row[\"bytes\"], row[\"sha256\"], row[\"blob_sha\"])\n            identities.setdefault(key, []).append(name)\n        same_identity = [\n            dict(bytes=key[0], sha256=key[1], blob_sha=key[2], paths=paths)\n            for key, paths in sorted(identities.items()) if len(paths) > 1]\n        audit = dict(\n            schema=\"heptatorch.output-tree-budget-failure.v2\",\n            root=str(output), files=rows, count=len(rows), bytes=total,\n            file_limit_bytes=64 << 20, total_limit_bytes=1 << 30,\n            observed_excess_bytes=total - (1 << 30),\n            total_root_bytes=total if complete else None,\n            first_exceeded=first_exceeded,\n            initial_inventory_count=len(names),\n            initial_unread_names=[name for name in names if name not in rows],\n            observed_top_level_groups=groups,\n            same_observed_whole_file_identity_groups=same_identity,\n            observed_physical_custody={\n                name: custody.files[str(P.relative(output, name))] for name in rows},\n            first_prefix_records_reconstruct_from_prefix_names=True,\n            excluded_top_level=[\"REPORT.json\", \"FAILURE.json\"],\n            ledger_complete=complete,\n            completeness=\"complete\" if complete else \"partial_after_first_overflow\",\n            complete_initial_inventory_read=all_initial_files_read,\n            complete_original_root_read=all_initial_files_read and membership_stable,\n            complete_original_root_membership_stable=membership_stable,\n            every_original_file_stable_reread=stable_reread,\n            secondary_error=secondary,\n            no_evidence_removed_or_reclassified=True,\n            deduplication_performed=False, compression_performed=False,\n            qualification_transferred=False)\n        error = ValueError(\"original whole output tree1GiB limit\")\n        error.complete_output_tree_audit = audit\n        if secondary_exception is not None:\n            raise error from secondary_exception\n        raise error\n    return dict(files=rows, count=len(rows), bytes=total,\n                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)\n"},{"before":"                       linked_HIA_image_executed=False)\n        try:\n            P.put_report(output / \"FAILURE.json\", failure)\n","after":"                       linked_HIA_image_executed=False)\n        if type(error) is ValueError and hasattr(error, \"complete_output_tree_audit\"):\n            audit = error.complete_output_tree_audit\n            failure[\"complete_output_tree_budget_audit\"] = audit\n            failure[\"output_tree_budget_audit_preservation\"] = dict(\n                full_audit_in_this_record=True, ledger_complete=audit[\"ledger_complete\"],\n                original_report_limit_bytes=64 << 20)\n            full_failure_raw = P.encode(failure)\n            if len(full_failure_raw) > 64 << 20:\n                del failure[\"complete_output_tree_budget_audit\"]\n                first = audit[\"first_exceeded\"]\n                failure[\"output_tree_budget_audit_preservation\"] = dict(\n                    full_audit_in_this_record=False, complete_ledger_saved=False,\n                    ledger_computation_complete=audit[\"ledger_complete\"],\n                    original_report_limit_bytes=64 << 20,\n                    full_failure_encoded_bytes=len(full_failure_raw),\n                    unsaved_complete_audit_identity=P.identity(P.encode(audit)),\n                    first_exceeded_summary={key: first.get(key) for key in (\n                        \"path\", \"relative_path\", \"prefix_count\", \"prefix_bytes\", \"prefix_identity\")},\n                    secondary_audit_storage_issue=dict(\n                        phase=\"before_original_put_report\",\n                        reason=\"whole failure record with audit exceeds original 64 MiB report bound\"),\n                    audit_saved_path=None, truncated_audit_claimed_complete=False)\n        try:\n            P.put_report(output / \"FAILURE.json\", failure)\n"}]

def restore_diagnostic_parent(raw):
    expected = {key: Q_CANDIDATE[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete diagnostic candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(DIAGNOSTIC_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique complete diagnostic after fragment")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_DIAGNOSTIC_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete 52176-byte stdout-adapter parent identity")
    rebuilt = text
    for edit in DIAGNOSTIC_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique complete diagnostic before fragment")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete diagnostic forward inverse")
    return parent


class AdapterContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pinned(ADAPTER)
        cls.adapter = types.ModuleType("adapter_under_finite_test")
        cls.adapter.__file__ = str(REPOSITORY / ADAPTER["path"])
        exec(compile(cls.raw, cls.adapter.__file__, "exec",
                     dont_inherit=True, optimize=0), cls.adapter.__dict__)

    def test_summary_preserves_every_other_value_without_mutation(self):
        fact = {"path": "/test-only/REPORT.json", "bytes": 123,
                "sha256": "test-only", "physical": {"mtime_ns": (1 << 63) + 7}}
        value = {"test-only-full-report": ["kept-in-original-result"]}
        extension = {"unknown-future-field": [1, 2]}
        result = {"status": TEST_STATUS, "report": {"fact": fact, "value": value},
                  "profile": "test-only", "extension": extension}
        summary = self.adapter.success_summary(result, TEST_STATUS)
        self.assertIsNot(summary, result)
        self.assertEqual(set(summary), set(result))
        self.assertIs(summary["report"], fact)
        self.assertIs(result["report"]["value"], value)
        self.assertEqual(set(result["report"]), {"fact", "value"})
        for key in result.keys() - {"report"}:
            self.assertIs(summary[key], result[key])

    def test_summary_rejects_non_success_and_non_exact_shape(self):
        valid = {"status": TEST_STATUS, "report": {"fact": {}, "value": {}}}
        bad = [
            {"status": "TEST_FAILURE", "report": {"fact": {}, "value": {}}},
            {"status": TEST_STATUS},
            {"status": TEST_STATUS, "report": {"fact": {}}},
            {"status": TEST_STATUS, "report": {"fact": {}, "value": {}, "extra": 1}},
            {"status": TEST_STATUS, "report": {"fact": [], "value": {}}},
            {"status": TEST_STATUS, "report": {"fact": {}, "value": []}},
            [valid],
        ]
        for result in bad:
            with self.subTest(result=result):
                with self.assertRaises(ValueError):
                    self.adapter.success_summary(result, TEST_STATUS)

    def test_every_original_bind_and_action_argument_order(self):
        for spec in self.adapter.SPECS:
            for mode in ("run", "read"):
                with self.subTest(role=spec["role"], mode=mode):
                    with tempfile.TemporaryDirectory(prefix="stdout-adapter-unit-") as temp:
                        root = Path(temp)
                        previous = {}
                        for name in spec["previous"]:
                            path = root / name
                            path.mkdir()
                            previous[name] = str(path)
                        args = types.SimpleNamespace(
                            repository="original-repository-argument",
                            input="original-input-argument",
                            input_sha256="original-sha-argument",
                            mode=mode, output=str(root / "output"), **previous)
                        calls = []
                        encoder = object()
                        slots = [object() for _ in range(spec["binding_slots"])]
                        slots[spec["encoder_index"]] = encoder
                        bound = tuple(slots)
                        sentinel = object()

                        def bind(*values):
                            calls.append(("bind", values))
                            return bound

                        def action(*values):
                            calls.append((mode, values))
                            return sentinel

                        def wrong_action(*values):
                            raise AssertionError("opposite mode was invoked")

                        original = types.SimpleNamespace(bind=bind)
                        setattr(original, spec[mode + "_function"], action)
                        other = "read" if mode == "run" else "run"
                        setattr(original, spec[other + "_function"], wrong_action)
                        got_encoder, got_result = self.adapter.invoke_original(original, spec, args)
                        self.assertIs(got_encoder, encoder)
                        self.assertIs(got_result, sentinel)
                        self.assertEqual(calls[0], ("bind", (
                            args.repository, args.input, args.input_sha256)))
                        expected = (*bound, *(Path(previous[n]).resolve(strict=True)
                                               for n in spec["previous"]),
                                    Path(args.output).resolve())
                        self.assertEqual(calls[1], (mode, expected))
                        self.assertEqual(len(calls), 2)
                        self.assertFalse(Path(args.output).exists())

    def test_original_failure_is_not_converted(self):
        class TestFailure(BaseException):
            pass
        marker = TestFailure("TEST_ONLY_ORIGINAL_FAILURE")
        spec = {"binding_slots": 1, "encoder_index": 0, "previous": [],
                "run_function": "run", "read_function": "read"}
        args = types.SimpleNamespace(repository="test-only", input="test-only",
                                     input_sha256="test-only", mode="run", output=".")

        def fail(*values):
            raise marker

        original = types.SimpleNamespace(bind=lambda *values: (object(),), run=fail)
        with self.assertRaises(TestFailure) as observed:
            self.adapter.invoke_original(original, spec, args)
        self.assertIs(observed.exception, marker)

    def test_complete_program_identity_regular_file_and_hardlink_gate(self):
        with tempfile.TemporaryDirectory(prefix="stdout-adapter-file-") as temp:
            path = Path(temp) / "test-only-source.py"
            raw = b"# test-only bytes; not an original SOURCE program\n"
            path.write_bytes(raw)
            pin = {"path": "test-only-source.py", **identity(raw)}
            self.assertEqual(self.adapter.read_original(path, pin), raw)
            wrong = dict(pin, bytes=pin["bytes"] + 1)
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, wrong)
            path.write_bytes(raw + b"x")
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, pin)
            path.write_bytes(raw)
            link = Path(temp) / "test-only-link.py"
            os.link(path, link)
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, pin)

    def test_parser_keeps_all_original_flags_and_rejects_new_mode(self):
        for spec in self.adapter.SPECS:
            argv = ["/test-only/" + spec["program"]["path"], "--repository", "/test-only",
                    "--input", "/test-only/" + spec["input"]["path"],
                    "--input-sha256", spec["input"]["sha256"], "--output", "/test-only/output",
                    "--mode", "read"]
            for name in spec["previous"]:
                argv.extend(["--" + name.replace("_", "-"), "/test-only/" + name])
            args = self.adapter.parse_args(argv)
            self.assertEqual(args.mode, "read")
            for name in spec["previous"]:
                self.assertEqual(getattr(args, name), "/test-only/" + name)
        # This argument parser admits only the two existing modes.
        mode_action = next(action for action in ast.walk(ast.parse(self.raw))
                           if isinstance(action, ast.Call)
                           and isinstance(action.func, ast.Attribute)
                           and action.func.attr == "add_argument"
                           and action.args
                           and isinstance(action.args[0], ast.Constant)
                           and action.args[0].value == "--mode")
        choices = next(k.value for k in mode_action.keywords if k.arg == "choices")
        self.assertEqual(ast.literal_eval(choices), ("run", "read"))

    def test_original_sources_are_complete_and_keep_report_readback(self):
        for spec in self.adapter.SPECS:
            raw = pinned(spec["program"])
            fs = functions(raw)
            read = fs[spec["read_function"]]
            run = fs[spec["run_function"]]
            main = fs["main"]
            with self.subTest(role=spec["role"]):
                self.assertIn('raw == R.encode(value)', read)
                self.assertIn('R.same(R.decode(raw), value)', read)
                self.assertIn('"report": {"fact": fact, "value": value}', read)
                self.assertIn(spec["status"], read)
                self.assertIn(spec["read_function"] + "(", run)
                self.assertIn('bind(', main)
                self.assertIn('sys.stdout.buffer.write(', main)
                self.assertIn('.encode(result)', main)
                self.assertEqual(len([n for n in ast.walk(ast.parse(main))
                                      if isinstance(n, ast.Call)
                                      and isinstance(n.func, ast.Name)
                                      and n.func.id == "bind"]), 1)
                for name in spec["previous"]:
                    self.assertIn(name.replace("_", "-"), main)

    def test_q_exact_inverse_and_all_untouched_functions(self):
        before, after = pinned(Q_BEFORE), pinned(Q_CANDIDATE)
        after = restore_diagnostic_parent(after)
        before_functions, after_functions = functions(before), functions(after)
        self.assertEqual(set(before_functions), set(after_functions))
        changed = {name for name in before_functions
                   if before_functions[name] != after_functions[name]}
        self.assertEqual(changed, {"bootstrap", "commands", "run"})
        self.assertEqual(before_functions["output_tree"], after_functions["output_tree"])
        before_constants, after_constants = simple_constants(before), simple_constants(after)
        for name in ("PROFILE", "SCHEMA", "STATUS", "READ_STATUS", "STAGES",
                     "RUN_PHASE_SECONDS", "PHASE_COUNT", "RUN_SECONDS",
                     "READ_SECONDS", "CONTROLLER_SECONDS"):
            self.assertEqual(before_constants[name], after_constants[name])
        self.assertEqual(after_constants["SOURCE_STDOUT_ADAPTER"], ADAPTER)
        self.assertEqual(before_functions["run"].replace(
            "        value = calculate(bound, output)\n",
            '        phase = "complete-result-validation"\n        value = calculate(bound, output)\n'),
            after_functions["run"])

    def test_q_argv_only_wraps_ten_original_phase_commands(self):
        before, after = pinned(Q_BEFORE), pinned(Q_CANDIDATE)

        class FakeCustody:
            def read(self, *args):
                return b"TEST_ONLY_RECOVERY_METADATA"

        class TestP:
            Custody = FakeCustody

            @staticmethod
            def decode(raw):
                return {"toolchain_output_directory": "toolchain",
                        "toolchain": {"compiler": {"file": "compiler"},
                                      "linker": {"file": "linker"}}}

            @staticmethod
            def builder_argv(*args):
                return ["TEST_ONLY_BUILDER", *(str(value) for value in args)]

        def command_function(raw):
            namespace = simple_constants(raw)
            namespace["require_bound"] = lambda: None

            def require(ok, message):
                if not ok:
                    raise AssertionError(message)

            namespace["require"] = require
            tree = ast.parse(raw)
            fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                      and n.name == "commands")
            unit = ast.Module(body=[fn], type_ignores=[])
            exec(compile(unit, "<only-test-Q-commands>", "exec"), namespace)
            return namespace["commands"]

        args = (Path("/test-only/repository"), Path("/test-only/retained"), TestP,
                {"main_recovery_input": {"path": "main-input.json", "sha256": "test"},
                 "main_recovery_program": {"path": "main.py"}},
                {"fixed": {"recovery_input": {"path": "recovery-input.json", "sha256": "TEST_ONLY_RECOVERY_INPUT"},
                           "recovery_driver": {"path": "recovery.py"}}},
                Path("/test-only/output"), "/test-only/python3.12")
        old, new = command_function(before)(*args), command_function(after)(*args)
        self.assertEqual(len(old), 16)
        self.assertEqual(len(new), 16)
        self.assertEqual(sum(row[2] for row in new), 10500)
        wrapped = {name + suffix for name in ("source", "client", "adamw", "fourteen", "conv")
                   for suffix in ("", "-read")}
        count = 0
        for (old_label, old_argv, old_seconds), (new_label, new_argv, new_seconds) in zip(old, new):
            self.assertEqual((new_label, new_seconds), (old_label, old_seconds))
            if old_label in wrapped:
                count += 1
                self.assertEqual(new_argv[:4], old_argv[:4])
                self.assertEqual(new_argv[4], str(args[0] / ADAPTER["path"]))
                self.assertEqual(new_argv[5:], old_argv[4:])
                parsed = self.adapter.parse_args(new_argv[5:])
                self.assertEqual(parsed.mode, "read" if old_label.endswith("-read") else "run")
            else:
                self.assertEqual(new_argv, old_argv)
        self.assertEqual(count, 10)

    def test_subprocess_noise_failure_and_encoder_errors_are_visible(self):
        script = r"""
import json
from pathlib import Path
import sys
import types
a = types.ModuleType("adapter_subprocess_test")
a.__file__ = sys.argv[1]
exec(compile(Path(a.__file__).read_bytes(), a.__file__, "exec"), a.__dict__)
mode = sys.argv[2]
class Encoder:
    def encode(self, value):
        if mode == "encode-error":
            raise RuntimeError("TEST_ENCODER_FAILURE")
        return (json.dumps(value, sort_keys=True) + "\n").encode()
def bind(*args):
    return (Encoder(),)
def run(*args):
    sys.stdout.buffer.write(b"TEST_NOISE_STDOUT\n")
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(b"TEST_NOISE_STDERR\n")
    sys.stderr.buffer.flush()
    if mode == "api-error":
        raise RuntimeError("TEST_API_FAILURE")
    report = {"fact": {"bytes": 7, "extra": [1]}, "value": {"full": "TEST_ONLY"}}
    if mode == "shape-error":
        report["unexpected"] = 1
    return {"status": "TEST_ADAPTER_ONLY", "report": report, "other": 123}
spec = {"binding_slots": 1, "encoder_index": 0, "previous": [],
        "run_function": "run", "read_function": "read"}
args = types.SimpleNamespace(repository="TEST_ONLY", input="TEST_ONLY",
    input_sha256="TEST_ONLY", mode="run", output=".")
encoder, result = a.invoke_original(types.SimpleNamespace(bind=bind, run=run), spec, args)
a.write_success(encoder, result, "TEST_ADAPTER_ONLY")
"""
        for mode in ("success", "api-error", "shape-error", "encode-error"):
            with self.subTest(mode=mode):
                completed = subprocess.run(
                    [sys.executable, "-I", "-S", "-B", "-c", script,
                     str(REPOSITORY / ADAPTER["path"]), mode],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
                self.assertTrue(completed.stdout.startswith(b"TEST_NOISE_STDOUT\n"))
                self.assertTrue(completed.stderr.startswith(b"TEST_NOISE_STDERR\n"))
                suffix = completed.stdout[len(b"TEST_NOISE_STDOUT\n"):]
                if mode == "success":
                    self.assertEqual(completed.returncode, 0)
                    self.assertEqual(json.loads(suffix),
                        {"status": TEST_STATUS, "report": {"bytes": 7, "extra": [1]}, "other": 123})
                else:
                    self.assertNotEqual(completed.returncode, 0)
                    self.assertEqual(suffix, b"")
                    self.assertIn(b"Traceback", completed.stderr)

    def test_adapter_has_no_output_interception_or_failure_translation(self):
        tree = ast.parse(self.raw)
        self.assertFalse(any(isinstance(n, (ast.Try, ast.TryStar)) for n in ast.walk(tree)))
        forbidden = {"runpy", "redirect_stdout", "redirect_stderr"}
        imports = {n.name.split(".")[0] for node in ast.walk(tree)
                   if isinstance(node, ast.Import) for n in node.names}
        self.assertFalse(imports & forbidden)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(node.func.attr, {"truncate", "unlink", "remove", "rename", "replace"})


def main():
    global REPOSITORY
    if sys.version_info[:2] != (3, 12):
        raise SystemExit("These finite tests require CPython 3.12; no SOURCE run is authorized.")
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", required=True)
    args, rest = parser.parse_known_args()
    REPOSITORY = Path(args.repository).resolve(strict=True)
    unittest.main(argv=[sys.argv[0], *rest], verbosity=2)


if __name__ == "__main__":
    main()
