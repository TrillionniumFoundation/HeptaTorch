#!/usr/bin/env python3
"""Materialize a fixed main64/current86 HIA SOURCE composition.

The two public client14 domains remain separate; no API or numerical
qualification is claimed. All original source limits stay unchanged.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

RECOVERY = {"path":"continuation/main_f32_actual_source_recovery_v1/recover_source.py","blob_sha":"9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5","bytes":20724,"sha256":"a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"}
PROFILE = "main-f32-current86-source-union-v1"
SCHEMA = "heptatorch.main-f32-current86-source-union.input.v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def bind(repository, input_path, input_sha256):
    require(sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.dont_write_bytecode, "actual CPython3.12 -I -S -B SOURCE")
    repository = Path(repository).resolve(strict=True)
    recovery_path = repository / RECOVERY["path"]
    R = module(initial_read(recovery_path, RECOVERY), recovery_path,
               "main_f32_exact_recovery_dependency")
    path = Path(input_path).resolve(strict=True)
    require(repository in path.parents, "composition input in repository")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "fixed whole input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE,
            "fixed independent SOURCE composition profile")
    program_path = R.relative(repository, I["program"]["path"])
    program, _ = R.complete(program_path, I["program"])
    require(program_path.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete composition program")
    require(R.same(I["recovery_program"], RECOVERY), "unchanged original recovery")
    names = [pin["path"] for pin in I["files"]]
    require(len(names) == len(set(names)) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete declared runtime dependency census")
    for pin in I["files"]:
        R.complete(R.relative(repository, pin["path"]), pin)
    return repository, R, I, input_fact


def fixed(repository, R, pin, facts):
    raw, fact = R.complete(R.relative(repository, pin["path"]), pin)
    facts[pin["path"]] = fact
    return raw


def joined(repository, R, pin, facts, expected):
    raw = fixed(repository, R, pin, facts)
    value = R.decode(raw)
    offset, chunks = 0, []
    for ordinal, row in enumerate(value["parts"]):
        require(row["ordinal"] == ordinal and row["byte_offset"] == offset,
                "complete ordered aggregate part intervals")
        part = fixed(repository, R, row["pin"], facts)
        offset += len(part)
        chunks.append(part)
    result = b"".join(chunks)
    require(offset == expected["bytes"] and R.same(identity(result), expected),
            "complete aggregate three identities")
    return result


def source_module(R, raw, path, name):
    return module(raw, path, name)


def construct(repository, R, I, recovery_output):
    facts = {}
    root, RI, input_fact = R.bind(repository,
        R.relative(repository, I["recovery_input"]["path"]),
        I["recovery_input"]["sha256"])
    before_recovery = R.read_recovery(root, RI, input_fact, recovery_output)
    require(before_recovery["status"] == "PASS_COMPLETE_STOPPED_SOURCE_RECOVERY_READBACK",
            "complete exact parent recovery readback")
    D = R.decode(fixed(repository, R, I["derivation"], facts))
    require(D["profile"] == PROFILE and D["source_only"] is True
            and D["public_client_merge_complete"] is False,
            "explicit source-only derivation and client boundary")
    parent = {}
    for name, pin in D["source82_before"].items():
        raw, _ = R.complete(R.relative(recovery_output / "parent82", name))
        require(R.same(identity(raw), pin), "complete original main source82")
        parent[name] = raw
    require(len(parent) == 82, "exact complete main source tree")
    old_builder = parent["tools/current_runtime/build.py"]
    B = source_module(R, old_builder,
        recovery_output / "parent82/tools/current_runtime/build.py",
        "main_f32_original_builder_for_composition")
    require(R.same(B.LIMITS, R.LIMITS), "all original 14 source limits")
    current_raw = joined(repository, R, I["current86_parts"], facts,
                         D["current86_runtime"])
    before_runtime = parent["tools/current_runtime/source/runtime.hepta"]
    M, C = B.parse_source(before_runtime), B.parse_source(current_raw)
    require(len(M["definitions"]) == 4374 and len(C["definitions"]) == 4230,
            "two complete fixed runtime populations")
    common = set(M["definitions"]) & set(C["definitions"])
    require(len(common) == 4211 and all(
        M["signatures"][n] == C["signatures"][n] for n in common),
        "all shared complete ABIs")
    runtime = before_runtime
    changed = []
    for row in D["modified9"]:
        name = row["name"]
        before, after = row["before_body"].encode(), row["after_body"].encode()
        require(before == M["definitions"][name] and after == C["definitions"][name]
                and R.same(identity(before), row["before"])
                and R.same(identity(after), row["after"])
                and runtime.count(before) == 1,
                "exact complete function replacement")
        runtime = runtime.replace(before, after, 1)
        changed.append(name)
    require(len(changed) == len(set(changed)) == 9, "exact nine changed functions")
    added = []
    for row in D["added19"]:
        name, body = row["name"], row["body"].encode()
        require(name not in M["definitions"] and body == C["definitions"][name]
                and R.same(identity(body), row["identity"]),
                "exact current86 new function")
        added.append(body)
    require(len(added) == 19, "exact nineteen added functions")
    suffix = b"".join(added)
    runtime += suffix
    require(R.same(identity(runtime), D["after_runtime"]),
            "complete derived aggregate identity")
    inverse = runtime[:-len(suffix)]
    for row in reversed(D["modified9"]):
        after, before = row["after_body"].encode(), row["before_body"].encode()
        require(inverse.count(after) == 1, "unique full inverse")
        inverse = inverse.replace(after, before, 1)
    require(inverse == before_runtime, "entire aggregate inverse equals original main")
    retained = joined(repository, R, I["after_parts"], facts, D["after_runtime"])
    require(retained == runtime, "all22 retained candidate parts equal full derivation")
    Q = B.parse_source(runtime)
    require(len(Q["definitions"]) == 4393
            and sum(Q["definitions"].get(n) == body
                    for n, body in M["definitions"].items()) == 4365,
            "complete 4365 original bodies retained")
    require(all(Q["signatures"][n] == M["signatures"][n]
                for n in M["definitions"]), "all4374 original ABIs retained")
    source = dict(parent)
    source["tools/current_runtime/source/runtime.hepta"] = runtime
    for row in D["after_file_pins"]["units"]:
        source[row["source_path"]] = fixed(repository, R, row["pin"], facts)
    source["tools/current_runtime/source/manifest.json"] = fixed(
        repository, R, D["after_file_pins"]["manifest"], facts)
    new_builder = fixed(repository, R, D["after_file_pins"]["builder"], facts)
    a = D["builder"]["only_literal_before"].encode()
    b = D["builder"]["only_literal_after"].encode()
    require(old_builder.count(a) == 1
            and old_builder.replace(a, b, 1) == new_builder
            and new_builder.replace(b, a, 1) == old_builder,
            "builder only exact support identity changes; all guards unchanged")
    source["tools/current_runtime/build.py"] = new_builder
    require(set(source) == set(D["source82_after"])
            and all(R.same(identity(raw), D["source82_after"][name])
                    for name, raw in source.items()),
            "complete exact candidate source82")
    require(sum(source[n] != parent[n] for n in parent) == 11,
            "exact11 changed/71 unchanged complete source paths")
    old_manifest = R.decode(parent["tools/current_runtime/source/manifest.json"])
    new_manifest = R.decode(source["tools/current_runtime/source/manifest.json"])
    require(len(old_manifest["units"]) == len(new_manifest["units"]) == 64
            and [(x["name"], x["path"]) for x in old_manifest["units"]]
            == [(x["name"], x["path"]) for x in new_manifest["units"]],
            "same64 complete unit names and order")
    expected_units = {x["name"]: x for x in D["module_plan"]["census"]}
    old_owners, new_owners = {}, {}
    for old_entry, new_entry in zip(old_manifest["units"], new_manifest["units"]):
        name = old_entry["name"]
        path = "tools/current_runtime/source/" + old_entry["path"]
        old_unit, new_unit = B.parse_source(parent[path], True), B.parse_source(source[path], True)
        require([n for n in new_unit["exports"] if n in old_unit["exports"]]
                == old_unit["exports"], "old export relative order preserved")
        require(set(new_unit["imports"]) - set(old_unit["imports"])
                == set(expected_units[name]["added_imports"]),
                "exact new module import set")
        for imported, sig in old_unit["imports"].items():
            require(new_unit["imports"].get(imported) == sig,
                    "all old import signatures/effects retained")
            matches = [m.group(0) for m in B.HEADER.finditer(parent[path])
                       if m[1].decode() == imported]
            require(len(matches) == 1 and source[path].count(matches[0]) == 1,
                    "entire original external declaration preserved")
        for fn, body in old_unit["definitions"].items():
            require(fn in new_unit["definitions"]
                    and old_unit["signatures"][fn] == new_unit["signatures"][fn],
                    "original unit definition/ABI preserved")
            if name not in ("owners", "rng03"):
                old_owners[fn] = name
                require(new_unit["definitions"][fn] == Q["definitions"][fn],
                        "complete candidate unit equals aggregate")
            elif name == "owners":
                wanted = D["support"]["step_after_body"].encode() if fn == "step_impl" else body
                require(new_unit["definitions"][fn] == wanted,
                        "only declared complete Owner step changed")
        if name not in ("owners", "rng03"):
            for fn, body in new_unit["definitions"].items():
                require(body == Q["definitions"][fn], "all new unit bodies equal aggregate")
                new_owners[fn] = name
    require(len(old_owners) == 4374 and len(new_owners) == 4393
            and all(new_owners[n] == owner for n, owner in old_owners.items()),
            "all4374 original owners remain unchanged")
    main_clients, current_clients = {}, {}
    for name, pin in RI["logical"]["client14"].items():
        raw, _ = R.complete(R.relative(recovery_output / "client14", name))
        require(R.same(identity(raw), pin), "whole separate main current client14")
        main_clients[name] = raw
    for row in D["current86_client_carriers"]:
        current_clients[row["name"]] = fixed(repository, R, row["pin"], facts)
    require(len(main_clients) == len(current_clients) == 14
            and set(main_clients) == set(current_clients),
            "two complete14 client domains stay separate")
    for name, raw in list(main_clients.items()) + list(current_clients.items()):
        compile(raw, name, "exec")
    return source, main_clients, current_clients, D, before_recovery, facts


def calculate(repository, R, I, input_fact, recovery_output, output):
    source, main_clients, current_clients, D, before_recovery, facts = construct(
        repository, R, I, recovery_output)
    logical = {**{("source82", n): raw for n, raw in source.items()},
               **{("main-client14", n): raw for n, raw in main_clients.items()},
               **{("current86-client14", n): raw for n, raw in current_clients.items()}}
    expected = sorted(domain + "/" + name for domain, name in logical)
    found = R.inventory(output)
    require(found == expected or found == sorted(expected + ["REPORT.json"]),
            "complete110 materialized files without extra source")
    output_facts = []
    for (domain, name), raw in sorted(logical.items()):
        got, fact = R.complete(R.relative(output, domain + "/" + name))
        require(got == raw, "whole candidate materialization equals derivation")
        output_facts.append(fact)
    builder_path = output / "source82/tools/current_runtime/build.py"
    B = module(source["tools/current_runtime/build.py"], builder_path,
               "main_f32_union_fixed_builder")
    require(R.same(B.LIMITS, R.LIMITS), "14 original limits remain exact")
    source_root = output / "source82/tools/current_runtime/source"
    def bound(path, expected_sha):
        raw, _ = R.complete(path)
        require(identity(raw)["sha256"] == expected_sha, "original builder full binding")
        return raw
    runtime, units, summary = B.check_sources(
        R.decode(source["tools/current_runtime/source/manifest.json"]), source_root, bound)
    external = sum(sum(target.decode() in u["imports"]
                       for target in B.CALL.findall(raw)) for _, raw, u in units)
    require(summary["functions"] == 4393 and summary["blocks"] == 44939
            and summary["instructions"] == 209423 and summary["units_planned"] == 64
            and external == 24362, "exact ordinary candidate SOURCE census")
    return {"schema": "heptatorch.main-f32-current86-source-union.report.v1",
            "status": "PASS_COMPLETE_SOURCE_COMPOSITION_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "before_recovery": before_recovery, "source_summary": summary,
            "external_calls": external, "original_limits": R.LIMITS,
            "fixed_input_facts": [facts[k] for k in sorted(facts)],
            "output_facts": output_facts, "source82_count": 82,
            "source82_changed": 11, "source82_unchanged": 71,
            "all4374_original_owners_and_ABIs_preserved": True,
            "unchanged_main_function_bodies": 4365,
            "main_client14": {n: identity(raw) for n, raw in sorted(main_clients.items())},
            "current86_client14": {n: identity(raw) for n, raw in sorted(current_clients.items())},
            "public_client_merge_complete": False,
            "client_merge_remaining_different_files": 8,
            "cold_build_executed": False, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "qualification_transferred": False, "refs_written": False}


def read_source(repository, R, I, input_fact, recovery_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(repository, R, I, input_fact, recovery_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent source report bytes and value")
    return {"status": "PASS_COMPLETE_STOPPED_SOURCE_COMPOSITION_READBACK",
            "report": {"fact": fact, "value": value},
            "profile": PROFILE, "public_client_merge_complete": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "qualification_transferred": False}


def run_source(repository, R, I, input_fact, recovery_output, output):
    require(not output.exists() and not output.is_symlink()
            and repository not in output.parents and output not in repository.parents
            and recovery_output not in output.parents and output not in recovery_output.parents
            and output not in (repository, recovery_output),
            "independent fresh candidate output")
    source, main_clients, current_clients, _, _, _ = construct(
        repository, R, I, recovery_output)
    output.mkdir(parents=True)
    for domain, files in (("source82", source), ("main-client14", main_clients),
                          ("current86-client14", current_clients)):
        for name, raw in sorted(files.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(repository, R, I, input_fact, recovery_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(repository, R, I, input_fact, recovery_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    repository, R, I, input_fact = bind(args.repository, args.input, args.input_sha256)
    recovery_output = Path(args.recovery_output).resolve(strict=True)
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(
        repository, R, I, input_fact, recovery_output, output)
    sys.stdout.buffer.write(R.encode(result))


if __name__ == "__main__":
    main()
