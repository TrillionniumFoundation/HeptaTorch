#!/usr/bin/env python3
"""Check the complete source packet; optionally rebuild its exact 33 source products."""
import argparse
import ast
import hashlib
import json
import os
import stat
import subprocess
import sys
import time
import types
from pathlib import Path, PurePosixPath

P = Path(__file__).resolve().parent
SOURCE = "cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764"
MANIFEST = "77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01"
BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def safe(root, relative):
    value = PurePosixPath(relative)
    need(not value.is_absolute() and value.parts and str(value) == relative and
         ".." not in value.parts and "\\" not in relative, "normalized relative path required")
    path = root
    for part in value.parts:
        path /= part
        need(not path.is_symlink(), "symlinked public path")
    return path


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink(), "regular single file required")
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--basis", type=Path, help="Exact 399156 pair candidate, including its original builder and inspector")
    ap.add_argument("--toolchain", type=Path, help="Exact original compiler/linker directory")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with python3 -I -S -B")
    need((a.basis is None) == (a.toolchain is None), "basis and toolchain must be supplied together")
    O = a.output.resolve()
    need(not O.exists() and not O.is_relative_to(P), "output must be new and outside this package")
    O.mkdir(parents=True)
    started = time.monotonic()
    ledger = {}

    def read(path):
        before = physical(path)
        raw = path.read_bytes()
        need(physical(path) == before, "input changed during read")
        record = {**pin(raw), "physical": before}
        need(str(path) not in ledger or ledger[str(path)] == record, "input identity changed")
        ledger[str(path)] = record
        return raw

    index = json.loads(read(P / "publication-manifest.json"))
    members = index["files"]
    need(index["schema"] == "heptatorch.conj-physical.compact-source-package.v1", "packet schema")
    expected = set()
    for row in members:
        need(row["path"] not in expected, "unique public population")
        path = safe(P, row["path"])
        raw = read(path)
        need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")} and
             stat.S_IMODE(path.stat().st_mode) == int(row["mode"], 8), "whole public bytes/mode: " + row["path"])
        expected.add(row["path"])
    need({p.relative_to(P).as_posix() for p in P.rglob("*") if p.is_file()} ==
         expected | {"publication-manifest.json"}, "complete package population")

    source_report = json.loads(read(P / "evidence/actual-source-report.json"))
    need(source_report["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and
         source_report["runtime"] == {"bytes": 12060288, "sha256": SOURCE} and
         source_report["manifest"] == {"bytes": 5967, "sha256": MANIFEST}, "original complete source report")
    need(source_report["whole_runtime_inverse"] and source_report["whole_unit_inverse"] and
         source_report["unchanged_functions"] == 3772 and source_report["support_units_unchanged"] and
         source_report["function_repartition_unchanged"], "whole source/inverse scope")
    need(source_report["external_calls_before"] == 31728 and
         source_report["external_calls_after"] == 31764 and
         source_report["external_calls_limit"] == 32768, "unchanged call limit")
    builder_raw = read(P / "basis/build.py")
    need(pin(builder_raw) == {"bytes": 18797, "sha256": BUILDER}, "exact original direct builder")
    B = types.ModuleType("fixed_builder")
    B.__file__ = str(P / "basis/build.py")
    exec(compile(builder_raw, B.__file__, "exec"), B.__dict__)
    need(B.LIMITS == source_report["limits"] and len(B.LIMITS) == 14, "all original resource limits")
    recover = json.loads(read(P / "evidence/fixed-builder-exact-recovery.json"))
    previous = read(P / "basis/build.before-recovery.py")
    need(pin(previous) == recover["baseline"], "complete prior builder bytes")
    restored = previous.decode()
    for old, new in recover["edits"]:
        need(restored.count(old) == 1, "exact fixed-builder recovery span")
        restored = restored.replace(old, new)
    need(restored.encode() == builder_raw and pin(builder_raw) == recover["restored"], "known selected builder recovered exactly")
    for old, new in reversed(recover["edits"]):
        need(restored.count(new) == 1, "exact fixed-builder inverse span")
        restored = restored.replace(new, old)
    need(restored.encode() == previous, "whole fixed-builder inverse")
    need(pin(read(P / "basis/inspect_stack.py")) ==
         {"bytes": 4962, "sha256": B.INSPECTOR}, "unchanged stack inspector")

    guard_before = read(P / "hia/complex_command_refusal_v1.before.hepta")
    guard_after = read(P / "hia/complex_command_refusal_v1.after.hepta")
    need(pin(guard_before) == {"bytes": 9710, "sha256": "ba4b4e7f0aa0adec91e4976fb44eb8bd8a47e19c3ceaa947db0e10046cf8753f"}, "whole original guard")
    need(pin(guard_after) == {"bytes": 10671, "sha256": "5f4885a055776b02a6eca9425c86caf39fc79aaf357076f979b0e442817abf89"}, "whole new guard")
    need(guard_before.split(b"\n", 1)[0] + b"\n" + guard_after[1112:] == guard_before,
         "all original guard blocks preserved")
    helper_rows = []
    for name, size, digest in [
        ("complex_conj_physical_forward_v1", 5279, "219bc5b33a70d73d66a4a03a9a128ad2dde1f777d3219d3a430374975002eee5"),
        ("complex_conj_physical_command_v1", 2861, "5c956e0c148cb1dd8d36ce806a8cb3e809ef3f4a5ebfbb2f9e8989474fc3328d"),
    ]:
        raw = read(P / "hia" / (name + ".hepta"))
        need(pin(raw) == {"bytes": size, "sha256": digest}, "exact executed helper")
        parsed = B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 conj_helper\n" + raw)
        need(parsed["definitions"] == {name: raw}, "whole helper source syntax")
        helper_rows.append({"name": name, **pin(raw)})
    producer = read(P / "source/materialize.py")
    need(pin(producer) == {"bytes": 11769, "sha256": "76e7c633a0d9de23066e04f4a96f8ae9367b9dd6d79b845ab2bfd91ec4580f80"},
         "original whole source producer")
    M = types.ModuleType("fixed_materializer")
    M.__file__ = str(P / "source/materialize.py")
    exec(compile(producer, M.__file__, "exec"), M.__dict__)
    command_before = read(P / "hia/command.before.hepta")
    command_after = read(P / "hia/command.after.hepta")
    generated_command, inverse = M.command_after(command_before)
    need(generated_command == command_after and inverse == source_report["command_inverse"],
         "whole command prefix and complete unchanged original blocks")

    actual_bindings = json.loads(read(P / "evidence/actual-binding-report.json"))
    recipe = json.loads(read(P / "binding-delta/recipe.json"))
    old_tensor = read(P / "binding-delta/before/_tensor.py")
    old_init = read(P / "binding-delta/before/__init__.py")
    new_tensor = read(P / "binding-delta/after/_tensor.py")
    new_init = read(P / "binding-delta/after/__init__.py")
    functional = read(P / "binding-delta/after/_functional_complex.py")
    need(old_tensor.decode().count(recipe["needle"]) == 1 and
         old_tensor.decode().replace(recipe["needle"], recipe["addition"] + recipe["needle"]).encode() == new_tensor,
         "exact Tensor transport derivation")
    need(new_tensor.replace(recipe["addition"].encode(), b"", 1) == old_tensor and
         old_init + recipe["fragment"].encode() == new_init and
         functional == recipe["added"].encode(), "whole binding inverses")
    bt, at = ast.parse(old_tensor), ast.parse(new_tensor)
    classes = [x for x in at.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    need(len(classes) == 1, "one Tensor class")
    methods = classes[0].body
    need(sum(isinstance(x, ast.FunctionDef) and x.name == "conj_physical" for x in methods) == 1, "one new method")
    classes[0].body = [x for x in methods if not(isinstance(x, ast.FunctionDef) and x.name == "conj_physical")]
    need(ast.dump(bt, include_attributes=False) == ast.dump(at, include_attributes=False), "all previous Tensor AST unchanged")
    for row in actual_bindings["changed"]:
        need(pin(read(P / "binding-delta/before" / row["path"])) == row["before"] and
             pin(read(P / "binding-delta/after" / row["path"])) == row["after"], "actual tested full binding pins")
    need(pin(functional) == actual_bindings["files"]["_functional_complex.py"], "actual added module pin")
    for name in ("_tensor.py", "__init__.py", "_functional_complex.py"):
        compile(read(P / "binding-delta/after" / name), name, "exec")

    for filename in ("scalar-regression704-derivation.json", "scalar-regression704-v2-derivation.json"):
        derivation = json.loads(read(P / "producer/development" / filename))
        if filename == "scalar-regression704-derivation.json":
            old = read(P / "producer/source/scalar_regression_controller.before.py")
            new = read(P / "producer/source/scalar_regression_controller-conj-v1.py")
        else:
            old = read(P / "producer/source/scalar_regression_controller-conj-v1.py")
            new = read(P / "producer/source/scalar_regression_controller-conj-v2.py")
        need(pin(old) == derivation["before"] and pin(new) == derivation["after"], "whole 704 controller pins")
        text = old.decode()
        for prior, successor in derivation["replacements"]:
            need(text.count(prior) == 1, "unique 704 forward replacement")
            text = text.replace(prior, successor)
        need(text.encode() == new, "whole 704 forward transformation")
        for prior, successor in reversed(derivation["replacements"]):
            need(text.count(successor) == 1, "unique 704 inverse replacement")
            text = text.replace(successor, prior)
        need(text.encode() == old, "whole 704 inverse")

    finite = json.loads(read(P / "evidence/actual-finite-reader-report.json"))
    need(finite["status"] == "PASS" and finite["native_sessions"] == 80 and finite["native_frames"] == 1964 and
         finite["field_comparisons"] == 2720 and finite["differences"] == [] and
         finite["oracle_cases"] == 64 and finite["complete_terminal_required"], "actual finite reader report scope")
    need(pin(read(P / "tests/fixture.json"))["sha256"] == finite["fixture_sha256"] and
         pin(read(P / "tests/policy.json"))["sha256"] == finite["policy_sha256"], "unchanged frozen inputs")
    result = dict(schema="heptatorch.conj-physical.compact-source-verification.v1",
                  status="PASS_PACKET_AND_EXACT_SOURCE_DELTA", public_files=len(members)+1,
                  complete_helpers=helper_rows, complete_old_guard_blocks_preserved=True,
                  exact_selected_original_builder=True, original_limits=B.LIMITS,
                  whole_python_inverses=True, previous_tensor_ast_unchanged=True,
                  whole_704_controller_inverses=True, full_source_products_rebuilt=False,
                  native_compiled=False, native_executed=False, torch_executed=False,
                  raw_native_custody_complete=False, source33_qualified=False, original35_qualified=False,
                  strict_pair_qualified=False, global_owner_qualified=False, default_promoted=False,
                  full_rewrite_complete=False)
    if a.basis is not None:
        basis = a.basis.resolve(strict=True)
        toolchain = a.toolchain.resolve(strict=True)
        need(not O.is_relative_to(basis) and not O.is_relative_to(toolchain), "new output separate from all inputs")
        output = O / "materialized"
        argv = [sys.executable, "-I", "-S", "-B", str(P / "source/materialize.py"),
                "--basis", str(basis), "--toolchain", str(toolchain), "--helpers", str(P / "hia"), "--output", str(output)]
        put(O / "materialize-request.json", encoded({"argv": argv, "timeout_seconds": 180}))
        t = time.monotonic()
        proc = subprocess.run(argv, capture_output=True, timeout=180)
        put(O / "materialize.stdout.bin", proc.stdout)
        put(O / "materialize.stderr.bin", proc.stderr)
        put(O / "materialize-terminal.json", encoded(dict(exit_code=proc.returncode, stdout_EOF=True, stderr_EOF=True,
                                                          stdout=pin(proc.stdout), stderr=pin(proc.stderr), elapsed_seconds=time.monotonic()-t)))
        need(proc.returncode == 0 and not proc.stderr, "actual complete source materialization")
        rebuilt = json.loads((output / "source-report.json").read_bytes())
        need({k: v for k, v in rebuilt.items() if k != "elapsed_seconds"} ==
             {k: v for k, v in source_report.items() if k != "elapsed_seconds"}, "complete original source report reproduced")
        S = output / "candidate/tools/current_runtime/source"
        products = []
        for row in index["source_products"]:
            path = safe(S, row["path"])
            actual = pin(path.read_bytes())
            need(actual == {k: row[k] for k in ("bytes", "sha256")} and
                 stat.S_IMODE(path.stat().st_mode) == int(row["mode"], 8),
                 "all exact source products: " + row["path"])
            products.append({"path": row["path"], **actual})
        need(len(products) == 33 and {p.relative_to(S).as_posix() for p in S.rglob("*") if p.is_file()} ==
             {r["path"] for r in products}, "whole 33-product output population")
        need((output / "delta/unit-inverses.json").read_bytes() == read(P / "evidence/actual-unit-inverses.json"), "complete exact two-unit inverses")
        need((S / "manifest.json").read_bytes() == read(P / "source/manifest.after.json"), "exact new source manifest")
        result.update(status="PASS_PACKET_AND_ALL_33_SOURCE_PRODUCTS", full_source_products_rebuilt=True,
                      source_products=products, runtime_sha256=SOURCE, manifest_sha256=MANIFEST,
                      functions=3776, external_calls=31764, original_complete_source_checker=True)
    for name, row in ledger.items():
        path = Path(name)
        need(physical(path) == row["physical"] and pin(path.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")},
             "all public inputs unchanged")
    result["all_public_inputs_physically_unchanged"] = True
    result["elapsed_seconds"] = time.monotonic() - started
    put(O / "public-inputs-before-after.json", encoded(ledger))
    put(O / "report.json", encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
