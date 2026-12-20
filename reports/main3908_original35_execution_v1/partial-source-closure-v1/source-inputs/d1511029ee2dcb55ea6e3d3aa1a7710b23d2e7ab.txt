#!/usr/bin/env python3
"""CPython source preflight for an explicit main3908 application adapter subset.

Compile every complete original and candidate file, replay every full edit and
both inverses, exercise the real parser's Owner ABI boundary, and validate the
per-invocation context API. Start no compiler, native image, linker or Torch.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size",
               "st_mtime_ns", "st_ctime_ns", "st_nlink")
NS = "tools/current_runtime/main3908_original35_qualification_v1"
TEST_NS = "tests/main3908_original35_candidate_v1"
AUDIT_COUNTS = {"process_starts": 0, "Torch_imports": 0, "network_connections": 0}


def audit(event, arguments):
    if event.startswith(("subprocess.", "os.exec", "os.spawn")) or event in (
            "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp"):
        AUDIT_COUNTS["process_starts"] += 1
        raise RuntimeError("source preflight cannot start any native or other child")
    if event == "import" and str(arguments[0]).split(".")[0] == "torch":
        AUDIT_COUNTS["Torch_imports"] += 1
        raise RuntimeError("source preflight cannot import Torch")
    if event in ("socket.connect", "socket.connect_ex"):
        AUDIT_COUNTS["network_connections"] += 1
        raise RuntimeError("source preflight cannot open a network connection")


sys.addaudithook(audit)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def pairs(rows):
        out = {}
        for key, value in rows:
            need(key not in out, "duplicate complete JSON key")
            out[key] = value
        return out
    def constant(value):
        raise ValueError("non-finite JSON: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def relative(root, value):
    need(type(value) is str and value and "\\" not in value, "relative source spelling")
    p = PurePosixPath(value)
    need(not p.is_absolute() and str(p) == value and ".." not in p.parts and "." not in p.parts,
         "canonical relative source")
    return root.joinpath(*p.parts)


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "physical source path")
        before = path.lstat()
        state = lambda info: {k: getattr(info, k) for k in STAT_FIELDS}
        need(stat.S_ISREG(before.st_mode), "regular complete source")
        with path.open("rb") as stream:
            need(state(os.fstat(stream.fileno())) == state(before), "opened same source inode")
            raw = stream.read()
            after = os.fstat(stream.fileno())
        need(state(before) == state(after) == state(path.lstat())
             and len(raw) == before.st_size, "whole stable source")
        fact = {"identity": identity(raw), "physical": state(before)}
        if expected is not None:
            need(fact["identity"] == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
                 "complete source identity: " + str(path))
        key = str(path)
        need(key not in self.rows or self.rows[key] == fact, "complete source changed after first read")
        self.rows[key] = fact
        return raw

    def recheck(self):
        for path, row in list(self.rows.items()):
            self.read(path, row["identity"])


def module(path, raw, name):
    need(name not in sys.modules, "fresh source-only module name")
    m = types.ModuleType(name)
    m.__file__ = str(path)
    sys.modules[name] = m
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), m.__dict__)
    finally:
        need(sys.modules.get(name) is m, "source module registration is unchanged")
        del sys.modules[name]
    return m


def top_level(raw):
    tree = ast.parse(raw)
    return {n.name: ast.dump(n, include_attributes=False) for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def replay(row, before, after):
    need(identity(before) == row["before"] and identity(after) == row["after"],
         "complete original and candidate edit endpoints")
    current = before.decode("utf-8", "strict")
    for edit in row["edits"]:
        need(identity(current.encode("utf-8")) == edit["input"], "edit complete input")
        old, new, count = edit["before"], edit["after"], edit["count"]
        need(old and old != new and current.count(old) == count, "complete exact edit occurrence")
        positions = []
        at = 0
        while True:
            at = current.find(old, at)
            if at < 0:
                break
            positions.append(at)
            at += len(old)
        need(positions == edit["character_offsets"], "all edit coordinates")
        current = current.replace(old, new)
        need(identity(current.encode("utf-8")) == edit["output"], "edit complete output")
    need(current.encode("utf-8") == after, "whole forward derivation")
    global_inverse = coordinate_inverse = current
    for edit in reversed(row["edits"]):
        old, new, count = edit["before"], edit["after"], edit["count"]
        need(global_inverse.count(new) == count, "complete inverse occurrence")
        global_inverse = global_inverse.replace(new, old)
        for i in reversed(range(count)):
            position = edit["character_offsets"][i] + i * (len(new) - len(old))
            need(coordinate_inverse[position:position + len(new)] == new, "complete inverse coordinates")
            coordinate_inverse = (coordinate_inverse[:position] + old
                                  + coordinate_inverse[position + len(new):])
        need(identity(global_inverse.encode("utf-8")) == edit["input"]
             and identity(coordinate_inverse.encode("utf-8")) == edit["input"],
             "both complete intermediate inverse identities")
    need(global_inverse.encode("utf-8") == coordinate_inverse.encode("utf-8") == before,
         "both complete original source inverses")
    a, b = top_level(before), top_level(after)
    need(a.keys() == b.keys(), "all original top-level definitions remain")
    unchanged = []
    for value in row["unchanged_top_level_definitions"]:
        name = value["name"]
        need(a[name] == b[name], "whole unchanged original definition: " + name)
        unchanged.append(name)
    return {"path": row["path"], "original_path": row["original_path"],
            "before": identity(before), "after": identity(after),
            "edits": len(row["edits"]), "complete_global_inverse": True,
            "complete_coordinate_inverse": True, "unchanged_definitions": unchanged}


def parser_boundary(provider, old_provider, builder, owner, planned, provider_raw):
    parsed = builder.parse_source(owner, unit=True)
    need(len(parsed["imports"]) == 21 and parsed["functions"] == 10
         and len(parsed["signatures"]) == 31, "real complete Owner parser population")
    try:
        old_provider.canonical(parsed["imports"])
    except TypeError as error:
        previous = {"type": type(error).__name__, "message": str(error),
                    "scope": "Original complete Owner parser ABI passed to the old direct JSON call."}
    else:
        raise ValueError("the preserved original ABI representation failure was not reproduced")
    # Evaluate exactly the comparison expression used by the candidate's real
    # admission method, with the actual parse_source and fixed plan values.
    tree = ast.parse(provider_raw)
    expressions = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare) or len(node.ops) != 1:
            continue
        if any(isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
               and child.func.id == "json_import_abi" for child in ast.walk(node)):
            expressions.append(node)
    need(len(expressions) == 1, "one complete actual parsed-import equality predicate")
    expression = compile(ast.Expression(expressions[0]), "actual-provider-import-ABI", "eval")
    def comparison(candidate):
        return eval(expression, {"__builtins__": {},
            "canonical": provider.canonical, "json_import_abi": provider.json_import_abi},
            {"parsed": parsed, "planned": candidate})
    need(comparison(planned) is True, "actual parsed Owner ABI equals the complete published plan")
    names = list(planned["imports"])
    mutations = []
    def reject(label, change):
        value = copy.deepcopy(planned)
        change(value["imports"])
        need(comparison(value) is False, "changed actual ABI must reject: " + label)
        mutations.append(label)
    reject("missing import", lambda value: value.pop(names[0]))
    reject("extra import", lambda value: value.update({"unexpected_import": copy.deepcopy(value[names[0]])}))
    for part, label in enumerate(("parameters", "results", "effects")):
        def alter(value, p=part):
            name = next(n for n in names if value[n][p])
            value[name][p][0] = "unexpected_token"
        reject(label + " exact token", alter)
    reject("parameter count", lambda value: value[names[0]][0].append("u64"))
    reject("effect count", lambda value: value[names[0]][2].pop())
    reject("result count", lambda value: value[names[0]][1].append("u64"))
    reject("ABI segment count", lambda value: value[names[0]].append([]))
    malformed = [
        {"x": [["u64"], ["u64"], ["read"]]},
        {"x": ((b"u64",), (b"u64",))},
        {"x": ((b"\xff",), (), ())},
        {"x": (("u64",), (), ())},
        {"x": ((b"u64 name",), (), ())},
    ]
    for ordinal, value in enumerate(malformed):
        try:
            provider.json_import_abi(value)
        except (ValueError, UnicodeDecodeError):
            pass
        else:
            raise ValueError("malformed raw parser ABI accepted " + str(ordinal))
    return {"actual_Owner": identity(owner), "imports": 21, "functions": 10,
            "signatures": 31, "old_representation_failure": previous,
            "complete_actual_comparison_passed": True, "negative_exact_ABI_changes": mutations,
            "malformed_raw_ABI_rejections": len(malformed),
            "whole_numeric_or_HIA_source_modified": False}


def context_boundary(context, repository, output):
    # These are context-interface fixtures, not build reports or qualification
    # envelopes. The candidate provider is never invoked by this function.
    value = {"schema": context.CONTEXT_SCHEMA, "profile": "main3908",
             "repository": str(repository), "baseline": str(repository),
             "upstream": str(repository), "build_root": str(repository),
             "side": "a", "python": str(Path(sys.executable).resolve(strict=True))}
    directory = output / "context-controls"
    directory.mkdir(exist_ok=False)
    observations = []
    class Original:
        def __init__(self):
            self.records = {}
            self.rechecks = 0
        def bind(self, path, expected=None):
            raw = Path(path).read_bytes()
            need(expected is None or hashlib.sha256(raw).hexdigest() == expected, "context fixture pin")
            self.records[str(path)] = identity(raw)
            return raw
        def recheck(self):
            self.rechecks += 1
    original = Original()
    path = directory / "positive.json"
    path.write_bytes(encoded(value))
    wrapped = context.with_context(original, path)
    need(wrapped.records is original.records and wrapped.original is original
         and wrapped.candidate_context == path, "delegate complete original custody")
    wrapped.recheck()
    need(original.rechecks == 1 and wrapped.scope()["complete_build_admissions"] == []
         and wrapped.scope()["historical_fixture_lineage"] == [],
         "no fabricated build or historical qualification in source controls")
    negatives = [
        ("missing-context-field", {k: v for k, v in value.items() if k != "side"}),
        ("extra-context-field", dict(value, invented=True)),
        ("wrong-profile", dict(value, profile="main3908-dptr")),
        ("wrong-side", dict(value, side="c")),
        ("wrong-schema", dict(value, schema="other")),
    ]
    for name, bad in negatives:
        target = directory / (name + ".json")
        target.write_bytes(encoded(bad))
        try:
            context.with_context(Original(), target)
        except ValueError:
            observations.append(name)
        else:
            raise ValueError("candidate context rejection omitted: " + name)
    for spelling in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}', b'{"x":-Infinity}'):
        try:
            context.decode(spelling)
        except ValueError:
            observations.append(spelling.decode("ascii"))
        else:
            raise ValueError("ambiguous/non-finite context JSON accepted")
    actual = 1797685553986579978
    need(context.decode(b'{"n":1797685553986579978}')["n"] == actual
         and type(context.decode(b'{"n":1797685553986579978}')["n"]) is int,
         "physical timestamp integer is exact; no Number round trip")
    return {"positive_original_custody_delegation": True, "rejections": observations,
            "unsafe_integer_exact": actual, "candidate_build_invocations": 0,
            "synthetic_build_envelopes_created": 0, "original_numeric_module_imports": 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--package", type=Path, required=True)
    ap.add_argument("--contract-sha256", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B, assertions enabled")
    repository, package = args.repository.absolute(), args.package.absolute()
    need(repository.resolve(strict=True) == repository and package.resolve(strict=True) == package
         and repository.is_dir() and package.is_dir(), "two complete canonical physical source roots")
    output = args.output.absolute()
    need(output.resolve() == output, "canonical output")
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    report = {"schema": "heptatorch.main3908.original35.partial-source-preflight.v1",
              "status": "FAIL_SOURCE_PREFLIGHT", "CPython_executed": True,
              "compiler_executed": False, "linker_executed": False,
              "native_executed": False, "Torch_executed": False,
              "actual_candidate_build_received": False, "runtime_qualified": False,
              "original35_complete": False, "F64_view_runtime_qualified": False,
              "full_project_status": "HOLD"}
    try:
        report["actual_CPython"] = {"version": sys.version,
            "path": str(Path(sys.executable).resolve(strict=True)),
            "identity": identity(inputs.read(Path(sys.executable).resolve(strict=True)))}
        contract_path = relative(package, NS + "/source-contract.json")
        contract_raw = inputs.read(contract_path)
        need(identity(contract_raw)["sha256"] == args.contract_sha256, "complete expected source contract")
        contract = decode(contract_raw)
        need(contract["schema"] == "heptatorch.main3908.original35.partial-source-contract.v1"
             and contract["canonical_parent"] == "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"
             and contract["numeric_adapters"] == 17 and contract["represented_original_groups"] == 18
             and contract["represented_comparisons"] == 15250
             and contract["complete_original35_groups"] == 35
             and contract["complete_original35_comparisons"] == 16365
             and contract["separate_F64_view_comparisons"] == 1124
             and contract["separate_F64_view_native_sessions"] == 1175
             and contract["runtime_qualified"] is False, "exact partial source scope, no full35 qualification")
        original, current, compiled = {}, {}, []
        for path, pin in contract["original_inputs"].items():
            original[path] = inputs.read(relative(repository, path), pin)
        for path, pin in contract["package_files"].items():
            raw = inputs.read(relative(package, path), pin)
            current[path] = raw
            if path.endswith(".py"):
                code = compile(raw, str(relative(package, path)), "exec", dont_inherit=True, optimize=0)
                compiled.append({"path": path, "identity": identity(raw), "co_filename": code.co_filename,
                                 "code_executed": False})
        need(relative(package, NS + "/source-check.py") == Path(__file__).resolve(strict=True),
             "executing exact checked source checker")
        canonical_plan = decode(original["validation/current-runtime800/qualification-plan.json"])
        need(canonical_plan["required_functions"] == 800 and canonical_plan["required_units"] == 15
             and canonical_plan["required_groups"] == 35 and canonical_plan["required_cases"] == 16365
             and canonical_plan["required_source_sha256"] == contract["canonical800_source"]
             and canonical_plan["required_f64_view_gate"]["cases"] == 1124
             and canonical_plan["required_f64_view_gate"]["native_sessions"] == 1175,
             "the whole original canonical800 qualification plan is unchanged")
        ledger = decode(current[NS + "/source-ledger.json"])
        need(ledger["canonical_parent"] == contract["canonical_parent"] and len(ledger["rows"]) == 19,
             "seventeen complete numeric runners and both F64 entry/reader")
        report["complete_original_derivations"] = []
        for row in ledger["rows"]:
            before = original[row["original_path"]]
            compile(before, str(relative(repository, row["original_path"])),
                    "exec", dont_inherit=True, optimize=0)
            report["complete_original_derivations"].append(replay(row, before, current[row["path"]]))
        provider_path = relative(package, NS + "/candidate.py")
        provider = module(provider_path, current[NS + "/candidate.py"], "_candidate_source_check_only")
        old_path = relative(package, NS + "/source-evidence/prior-provider-ABI.py")
        old = module(old_path, current[NS + "/source-evidence/prior-provider-ABI.py"],
                     "_prior_candidate_source_check_only")
        builder_path = contract["parser_fixture"]["builder"]
        builder = module(relative(repository, builder_path), original[builder_path],
                         "_original_candidate_source_builder_check_only")
        owner = current[NS + "/source-evidence/owners.hepta"]
        planned = decode(current[NS + "/source-evidence/Owner-plan.json"])
        complete_plan = decode(original[contract["parser_fixture"]["source_plan"]])
        need(planned == next(row for row in complete_plan["unit_roster"] if row["name"] == "owners")
             and planned["source"] == identity(owner), "whole actual Owner fixture and published plan row")
        report["actual_parser_ABI_boundary"] = parser_boundary(
            provider, old, builder, owner, planned, current[NS + "/candidate.py"])
        context_path = relative(package, TEST_NS + "/context.py")
        context = module(context_path, current[TEST_NS + "/context.py"], "_candidate_context_check_only")
        need(context.PROVIDER == identity(current[NS + "/candidate.py"])
             and provider.PROFILE_IDENTITY == identity(current[NS + "/profile.json"]),
             "entire provider/profile/context source pins close")
        report["per_invocation_context"] = context_boundary(context, repository, output)
        profile = decode(current[NS + "/profile.json"])
        historical = decode(current[NS + "/source-evidence/public-cli.json"])
        need(identity(current[NS + "/source-evidence/public-cli.json"]) ==
             {k: profile["original_qualified_native_evidence"]["report"][k] for k in ("bytes", "sha256")},
             "complete historical public-CLI record")
        need(historical["profile"] == "main3908" and historical["units_per_cold"] == 64
             and historical["all_source_call_sites"] == 43583
             and historical["actual_ELF_relocation_rows_per_cold"] == 32732
             and historical["whole_cold_products_compared"] == 132
             and historical["fresh_runtime_children"] == 130
             and historical["fresh_linker_children"] == 8
             and historical["native"] == profile["candidate"]["native"]
             and historical["source"] == profile["candidate"]["source"],
             "historical recorded build interface; no present physical workspace inferred")
        report.update(status="PASS_MAIN3908_PARTIAL_SOURCE_PREFLIGHT_ONLY",
            compiled_complete_sources=compiled, all_original_source_bytes_unchanged=True,
            all_candidate_sources_bound=True, original_plan_unchanged=True,
            generator131_current64_plus_probe65_gate="HOLD_EXCEEDS_ORIGINAL_64_OBJECT_LIMIT",
            all_original35_cases_completed=False, original_numeric_function_bodies_preserved=True,
            historical_build_interface_read=True, actual_historical_report_physical_copy_claimed=False)
        inputs.recheck()
        need(AUDIT_COUNTS == {"process_starts": 0, "Torch_imports": 0, "network_connections": 0},
             "source preflight started no child, Torch or connection")
    except BaseException:
        report["status"] = "FAIL_SOURCE_PREFLIGHT"
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        report["audit_counts"] = dict(AUDIT_COUNTS)
        raw = encoded(report)
        (output / "report.json").write_bytes(raw)
        need((output / "report.json").read_bytes() == raw, "complete source report readback")
        print(json.dumps({"status": report["status"], "report": identity(raw),
                          "runtime_qualified": False, "original35_complete": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
