#!/usr/bin/env python3
"""Bounded SOURCE fixtures for the two-function PureShrink scoped helper.

Whole fixed source files are read before selecting original function code.
The actual installed verify_hia and all_unit_callers functions are invoked
against a private ordinary-dictionary prefix fixture. Its parser and composer
dependencies are synthetic; the original require, identity, R.same and R.encode
functions remain active. The deliberate KeyError immediately after the full
scope-records comparison ends the probe. This is not a successful complete
verify_hia run, a production SOURCE read, or a performance measurement.

The original frozen workflows and their finite protocols are unchanged.
This standalone fixture draft requires an external 120-second supervisor
with the existing 10-second kill grace if separately authorized to execute.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types
import unittest

METHODS = (
    "test_ps_dual_dispatch_scope_records_and_normal_restore",
    "test_ps_exception_exit_restores_both_functions",
    "test_bn_caller_only_and_both_attachment_orders",
    "test_second_admission_and_install_commit_failures",
    "test_clear_preserves_foreign_slot_writes",
)
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
        "st_mtime_ns", "st_ctime_ns")
TARGETS = ("capacity_f32_elu_celu_gelu_forward_r46_v1", "native_f32_shrink",
           "native_gelu_onednn_forward", "native_gelu_onednn_minimax_coefficient",
           "native_rrelu_rng_refresh")
SOURCES = {
    "helper": {
        "path": "continuation/main64_pure_shrink_scope_production_v1/scoped_local_identities.py",
        "blob_sha": "9f34ae9a86b767803882028ed8464a43900c1e50",
        "bytes": 9410,
        "sha256": "359307ecb35cc6fc9d4efaaa68a92baec70545961b94ed84e61c0b30af71fa36"
    },
    "recovery": {
        "path": "continuation/main_f32_actual_source_recovery_v1/recover_source.py",
        "blob_sha": "9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5",
        "bytes": 20724,
        "sha256": "a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"
    },
    "batchnorm_before": {
        "path": "continuation/main_f32_current86_batchnorm_cfg_v1/apply_source.py",
        "blob_sha": "378cd90d4cf8f9bbd9423550ad1a5bdd5b426206",
        "bytes": 38530,
        "sha256": "a25b6df9dc79d02af89f97153e0cf8e1e118f5f6c8a87f928ec3fc59ac9b612b"
    },
    "batchnorm_after": {
        "path": "continuation/main64_source_same_read_identity_cse_v1/candidate/batchnorm_apply_source.py",
        "blob_sha": "804a067f2ed52be812b64330a383b1f2f1b51e06",
        "bytes": 38584,
        "sha256": "b709c6aa86860946247feb731fb918355d6a709d0bd90855ee303e478cd2e362"
    },
    "pure_shrink_before": {
        "path": "continuation/main_f32_current86_pure_shrink_v1/apply_source.py",
        "blob_sha": "1110a4c6e16eab3b5c9a04fd8f0321432ae4273e",
        "bytes": 42033,
        "sha256": "62c7aede5e7df4124ca2c1796fb46e81a744719f357ce3af5cf596e1d5013a59"
    },
    "pure_shrink_after": {
        "path": "continuation/main64_pure_shrink_scope_production_v1/candidate/pure-shrink_apply_source.py",
        "blob_sha": "b2eeccc67b0e70d6ddc0096db89fae5d30cc2d37",
        "bytes": 42149,
        "sha256": "0e296da98c5c33409bd777c66298d266f504576aca9d1b8877a5511b8e6aeb54"
    }
}
CONTEXT = None


def require(ok, message):
    if not ok:
        raise ValueError("ps-dual-function-helper-fixture: " + message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def whole(root, pin):
    require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
            "exact SOURCE pin")
    name = pin["path"]
    require(type(name) is str and name and "\\" not in name
            and not PurePosixPath(name).is_absolute()
            and str(PurePosixPath(name)) == name
            and all(part not in ("", ".", "..") for part in name.split("/"))
            and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 1048576
            and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"])
            and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]),
            "normalized bounded complete SOURCE")
    path = root
    for part in name.split("/"):
        path /= part
        require(not path.is_symlink(), "no SOURCE symlinks")
    before_path = path.lstat()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and before.st_size == pin["bytes"]
                and all(getattr(before, key) == getattr(before_path, key) for key in STAT),
                "stable single-link complete SOURCE")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(pin["bytes"] + 1)
        after = os.fstat(fd)
        final = path.lstat()
        require(all(getattr(before, key) == getattr(after, key) == getattr(final, key)
                    for key in STAT), "SOURCE unchanged through physical read")
    finally:
        os.close(fd)
    require(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "complete SOURCE three identities")
    raw.decode("utf-8", errors="strict")
    return raw


def selected_functions(raw, filename, label, names):
    complete = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    codes = {}
    for item in complete.co_consts:
        if type(item) is types.CodeType:
            require(item.co_name not in codes, "unique top-level SOURCE function")
            codes[item.co_name] = item
    module = types.ModuleType(label)
    namespace = module.__dict__
    namespace.update(__file__=filename, hashlib=hashlib, json=json)
    for name in names:
        require(name in codes and not codes[name].co_freevars,
                "selected fixed function without closure")
        namespace[name] = types.FunctionType(codes[name], namespace, name)
    return module


class ScopedFunctionWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = CONTEXT["root"]
        cls.raws = CONTEXT["raws"]
        cls.H = CONTEXT["helper"]

    def filename(self, role):
        return str(self.root / SOURCES[role]["path"])

    def target(self, label):
        role = label.replace("-", "_") + "_before"
        if label == "pure-shrink":
            names = ("require", "identity", "all_unit_callers", "verify_hia")
        else:
            names = tuple(name for name in self.H.definitions(
                self.raws[role], self.filename(role), 0) if not name.startswith("<"))
        module = selected_functions(self.raws[role], self.filename(role),
                                    "private_helper_fixture_" + label.replace("-", "_"),
                                    names)
        if label == "pure-shrink":
            module.TARGETS = TARGETS
        return module

    def attach(self, scope, label, module):
        role = label.replace("-", "_")
        self.assertTrue(scope.attach(
            label, module, self.raws[role + "_before"], self.raws[role + "_after"],
            self.filename(role + "_before"), self.filename(role + "_after")))

    def originals(self, module):
        return {name: getattr(module, name) for name in ("all_unit_callers", "verify_hia")}

    def assert_restored(self, module, originals):
        for name, original in originals.items():
            self.assertIs(getattr(module, name), original, name)

    def assert_installed(self, label, module, originals):
        role = label.replace("-", "_") + "_after"
        flags = originals["all_unit_callers"].__code__.co_flags & self.H.FUTURE_FLAGS
        codes = self.H.definitions(self.raws[role], self.filename(role), flags)
        names = ("all_unit_callers", "verify_hia") if label == "pure-shrink" else ("all_unit_callers",)
        for name in names:
            installed = getattr(module, name)
            self.assertIsNot(installed, originals[name])
            self.assertIs(installed.__globals__, module.__dict__)
            self.assertTrue(self.H.same_code(installed.__code__, codes[name]), name)

    def prefix_fixture(self, module):
        R = selected_functions(
            self.raws["recovery"], self.filename("recovery"), "private_helper_fixture_R",
            ("require", "identity", "unique_object", "decode", "encode", "same"))
        names = list(TARGETS) + ["private_helper_function_" + str(n) for n in range(4391)]
        old_definitions, new_definitions = {}, {}
        for name in names:
            body = ("fn " + name + "(x:F32) -> (F32) effects() entry(entry)\n"
                    "block entry(x:F32)\n return x\nend\n").encode("ascii")
            old_definitions[name] = body
            new_definitions[name] = body + b"# PRIVATE_FIXTURE target change\n" if name in TARGETS else body
        signatures = {name: ([b"F32"], [b"F32"], set()) for name in names}
        old = {"definitions": old_definitions, "signatures": signatures}
        new = {"definitions": new_definitions, "signatures": signatures}
        old_raw = b"PRIVATE_FIXTURE_OLD_STATE"
        new_raw = old_raw + b"x" * 527
        def parse_source(raw):
            if raw == old_raw:
                return old
            if raw == new_raw:
                return new
            raise AssertionError("only the two private parser fixtures")
        B = types.SimpleNamespace(
            parse_source=parse_source, SUPPORT=(),
            CALL=re.compile(rb"call ([A-Za-z_][A-Za-z_0-9]*)"))
        old_units = [({"name": "PRIVATE_FIXTURE_UNIT"}, old_raw, old)]
        new_units = [({"name": "PRIVATE_FIXTURE_UNIT"}, new_raw, new)]
        old_summary = {"functions": 4396, "blocks": 100, "instructions": 1000, "units_planned": 64}
        new_summary = {"functions": 4396, "blocks": 98, "instructions": 960, "units_planned": 64}
        old_counts = {"functions": 4396, "blocks": 100, "instructions": 1000,
                      "units": 64, "external_calls": 24229}
        new_counts = {"functions": 4396, "blocks": 98, "instructions": 960,
                      "units": 64, "external_calls": 24220}
        scope, expected = {}, {}
        for name in names[:34]:
            before = module.identity(old_definitions[name])
            following = module.identity(new_definitions[name])
            scope[name] = {key: before[key] for key in ("bytes", "sha256")}
            expected[name] = {"owner": "PRIVATE_FIXTURE_UNIT",
                              "original_identity": scope[name],
                              "before": before, "after": following}
        effects = {
            "same_current_prestate_shrink_scope": {"functions": scope},
            "same_current_prestate_pure_scope": {
                "functions": {}, "closed_reverse_callers": False,
                "roots": [], "validation_functions": {}},
        }
        D = {"before_counts": old_counts, "after_counts": new_counts,
             "actual_complete_before_callers": {name: {} for name in TARGETS},
             "actual_complete_after_callers": {name: {} for name in TARGETS},
             "complete_scope_functions": expected}
        component = (None, None, None, {"reader": types.SimpleNamespace(enc=R.encode)},
                     None, None, None, None)
        def compose_current(actual_R, actual_B, parsed, owners, actual_component):
            self.assertIs(actual_R, R)
            self.assertIs(actual_B, B)
            self.assertIs(parsed, old)
            self.assertIs(actual_component, component)
            self.assertEqual(set(owners), set(names))
            return {name: new_definitions[name] for name in TARGETS}, effects
        arguments = (
            None, None, R, B, None, None, D, None, component, effects,
            (old_raw, old_units, old_summary, 24229),
            (new_raw, new_units, new_summary, 24220))
        return R, arguments, compose_current, old_definitions, new_definitions, scope, expected

    def probe(self, module, expected_hashes, propagate=False):
        R, arguments, compose, old, new, scope, expected = self.prefix_fixture(module)
        pure_identity, pure_same = module.identity, R.same
        missing = object()
        previous_composer = module.__dict__.get("compose_current", missing)
        hashes, observations, calls = [], [], []
        codes = {name: getattr(module, name).__code__
                 for name in ("verify_hia", "all_unit_callers")}
        def counted_identity(body):
            hashes.append(body)
            return pure_identity(body)
        def observed_same(left, right):
            if right is expected:
                observations.append(left)
            return pure_same(left, right)
        def profile(frame, event, arg):
            if event == "call":
                for name, code in codes.items():
                    if frame.f_code is code:
                        calls.append(name)
        previous_profile = sys.getprofile()
        module.identity = counted_identity
        module.compose_current = compose
        R.same = observed_same
        try:
            sys.setprofile(profile)
            try:
                module.verify_hia(*arguments)
            except KeyError as error:
                self.assertEqual(error.args, (TARGETS[0],))
                frames = []
                cursor = error.__traceback__
                while cursor is not None:
                    frames.append(cursor.tb_frame.f_code)
                    cursor = cursor.tb_next
                self.assertTrue(any(code is codes["verify_hia"] for code in frames))
                self.assertEqual(calls, ["verify_hia", "all_unit_callers", "all_unit_callers"])
                self.assertEqual(len(observations), 1)
                self.assertTrue(pure_same(observations[0], expected))
                self.assertEqual(len(hashes), expected_hashes)
                sequence = []
                for name in scope:
                    sequence.extend((old[name], old[name], old[name], new[name])
                                    if expected_hashes == 136 else (old[name], new[name]))
                self.assertEqual(hashes, sequence)
                if propagate:
                    raise
                return {"scope": observations[0], "encoded": R.encode(observations[0]),
                        "hashes": len(hashes), "calls": calls}
            else:
                self.fail("the private probe must stop at the original post-scope missing logical key")
        finally:
            sys.setprofile(previous_profile)
            module.identity = pure_identity
            R.same = pure_same
            if previous_composer is missing:
                del module.compose_current
            else:
                module.compose_current = previous_composer

    def test_ps_dual_dispatch_scope_records_and_normal_restore(self):
        module = self.target("pure-shrink")
        originals = self.originals(module)
        expected = self.probe(module, 136)
        scope = self.H.ScopedLocalIdentities()
        try:
            self.attach(scope, "pure-shrink", module)
            self.assert_installed("pure-shrink", module, originals)
            observed = self.probe(module, 68)
            self.assertEqual(observed["scope"], expected["scope"])
            self.assertEqual(observed["encoded"], expected["encoded"])
            self.assertEqual((expected["hashes"], observed["hashes"]), (136, 68))
        finally:
            scope.clear()
        self.assert_restored(module, originals)
        self.assertEqual(self.probe(module, 136)["encoded"], expected["encoded"])

    def test_ps_exception_exit_restores_both_functions(self):
        module = self.target("pure-shrink")
        originals = self.originals(module)
        scope = self.H.ScopedLocalIdentities()
        with self.assertRaises(KeyError):
            try:
                self.attach(scope, "pure-shrink", module)
                self.assert_installed("pure-shrink", module, originals)
                self.probe(module, 68, propagate=True)
            finally:
                scope.clear()
        self.assert_restored(module, originals)
        self.assertEqual(self.probe(module, 136)["hashes"], 136)

    def test_bn_caller_only_and_both_attachment_orders(self):
        for order in (("batchnorm", "pure-shrink"), ("pure-shrink", "batchnorm")):
            with self.subTest(order=order):
                modules = {label: self.target(label) for label in order}
                BN, PS = modules["batchnorm"], modules["pure-shrink"]
                bn_before = dict(BN.__dict__)
                ps_originals = self.originals(PS)
                scope = self.H.ScopedLocalIdentities()
                try:
                    for label in order:
                        self.attach(scope, label, modules[label])
                    self.assert_installed("batchnorm", BN,
                                          {"all_unit_callers": bn_before["all_unit_callers"]})
                    self.assert_installed("pure-shrink", PS, ps_originals)
                    for name, value in bn_before.items():
                        if name != "all_unit_callers":
                            self.assertIs(BN.__dict__[name], value, name)
                    self.assertEqual(BN.all_unit_callers(None, (), ()), ({}, {}))
                    self.assertEqual(self.probe(PS, 68)["hashes"], 68)
                finally:
                    scope.clear()
                for name, value in bn_before.items():
                    self.assertIs(BN.__dict__[name], value, name)
                self.assert_restored(PS, ps_originals)

    def test_second_admission_and_install_commit_failures(self):
        module = self.target("pure-shrink")
        originals = self.originals(module)
        def wrong_verify_hia(*args):
            return None
        wrong = types.FunctionType(wrong_verify_hia.__code__, module.__dict__, "verify_hia")
        wrong.__qualname__ = "verify_hia"
        wrong.__module__ = module.__name__
        module.verify_hia = wrong
        scope = self.H.ScopedLocalIdentities()
        try:
            with self.assertRaisesRegex(ValueError, "complete original function code"):
                self.attach(scope, "pure-shrink", module)
            self.assertIs(module.all_unit_callers, originals["all_unit_callers"])
            self.assertIs(module.verify_hia, wrong)
        finally:
            scope.clear()
        self.assertIs(module.all_unit_callers, originals["all_unit_callers"])
        self.assertIs(module.verify_hia, wrong)

        module = self.target("pure-shrink")
        originals = self.originals(module)
        case = self
        class FailAfterBothInstallations(set):
            def add(self, label):
                case.assertIsNot(module.all_unit_callers, originals["all_unit_callers"])
                case.assertIsNot(module.verify_hia, originals["verify_hia"])
                raise RuntimeError("PRIVATE_FIXTURE install commit failure")
        scope = self.H.ScopedLocalIdentities()
        scope._labels = FailAfterBothInstallations()
        try:
            with self.assertRaisesRegex(RuntimeError, "PRIVATE_FIXTURE install commit failure"):
                self.attach(scope, "pure-shrink", module)
            self.assert_restored(module, originals)
        finally:
            scope.clear()
        self.assert_restored(module, originals)

    def test_clear_preserves_foreign_slot_writes(self):
        for changed in ("all_unit_callers", "verify_hia"):
            with self.subTest(changed=changed):
                module = self.target("pure-shrink")
                originals = self.originals(module)
                scope = self.H.ScopedLocalIdentities()
                def foreign(*args):
                    return None
                try:
                    self.attach(scope, "pure-shrink", module)
                    self.assert_installed("pure-shrink", module, originals)
                    setattr(module, changed, foreign)
                finally:
                    scope.clear()
                self.assertIs(getattr(module, changed), foreign)
                for name, original in originals.items():
                    if name != changed:
                        self.assertIs(getattr(module, name), original)


TARGET_DECLARATION = "TARGETS = (\"capacity_f32_elu_celu_gelu_forward_r46_v1\", \"native_f32_shrink\",\n           \"native_gelu_onednn_forward\", \"native_gelu_onednn_minimax_coefficient\",\n           \"native_rrelu_rng_refresh\")\n"


def prepare(root_name):
    require(sys.platform == "linux" and sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12) and sys.flags.isolated == 1
            and sys.flags.no_site == 1 and sys.dont_write_bytecode
            and sys.flags.optimize == 0 and __debug__,
            "fixed CPython3.12 -I -S -B optimize zero on Linux")
    root = Path(root_name)
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            "complete absolute SOURCE root")
    require(len(SOURCES) == 6 and len({pin["path"] for pin in SOURCES.values()}) == 6,
            "six distinct whole pinned SOURCE dependencies")
    raws = {role: whole(root, pin) for role, pin in SOURCES.items()}
    for role in ("pure_shrink_before", "pure_shrink_after"):
        require(raws[role].decode("utf-8").count(TARGET_DECLARATION) == 1,
                "literal five target names from the complete original source")
    helper = types.ModuleType("private_fixed_scoped_helper")
    filename = str(root / SOURCES["helper"]["path"])
    helper.__dict__["__file__"] = filename
    exec(compile(raws["helper"], filename, "exec", dont_inherit=True, optimize=0),
         helper.__dict__)
    expected = tuple({
        "label": label,
        "before": SOURCES[label.replace("-", "_") + "_before"],
        "after": SOURCES[label.replace("-", "_") + "_after"],
    } for label in ("batchnorm", "pure-shrink"))
    require(helper.SOURCES == expected and helper.MAX_MODULES == 2
            and helper.MAX_SOURCE_BYTES == 65536 and helper.NAME == "all_unit_callers",
            "exact two-module helper and complete source selection")
    return {"root": root, "raws": raws, "helper": helper}


def main():
    global CONTEXT
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", required=True)
    args = parser.parse_args()
    CONTEXT = prepare(args.root)
    suite = unittest.TestSuite(ScopedFunctionWiring(name) for name in METHODS)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
    complete = (result.testsRun == len(METHODS) == 5 and result.wasSuccessful()
                and not result.failures and not result.errors and not result.skipped
                and not result.expectedFailures and not result.unexpectedSuccesses)
    CONTEXT = None
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
