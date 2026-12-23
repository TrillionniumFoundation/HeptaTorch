#!/usr/bin/env python3
"""Execute the unchanged original portable checker on the complete export-closed source."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile
import types

FIXED = json.loads("{\"portable\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py\",\"blob_sha\":\"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb\",\"bytes\":18797,\"sha256\":\"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d\"},\"construction\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json\",\"blob_sha\":\"089d9b1a8dab05379b73262a33ea444ebd80582a\",\"bytes\":338149,\"sha256\":\"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277\"},\"unit_inputs\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"638f87aedf5d2df45785e81ba50bb8ac40079c8b\",\"bytes\":126272,\"sha256\":\"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583\"},\"parent_construction\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/construction.json\",\"blob_sha\":\"d1e807d5b6634252d7e20601705869f15e0577fb\",\"bytes\":337879,\"sha256\":\"4f5b8e933d44bef660f75f50ab289e42443aa0592fabbfcf31fdbbfa7c02f4d4\"},\"parent_unit_inputs\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/complete-64-unit-inputs.json\",\"blob_sha\":\"e219140fc783e1c89b7b356aa051e109cd6c9059\",\"bytes\":126218,\"sha256\":\"974144e120981682f6401a90fbc6e77a288f833f460065405fdb682bb8412c5e\"},\"derivation\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/export-closure-derivation.json\",\"blob_sha\":\"8379495fe66e156591045adca6c22593c0557e21\",\"bytes\":105904,\"sha256\":\"e22b095b7f3dc0786a23755e0ea0fc3b77db4323812b11ddf3f0ce7202a064d0\"},\"actual_original_failure\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/4019-common-native-failure/314543a07ea7d79b128a91480da515e9c66636bc/root-original-core-export-failure.json\",\"blob_sha\":\"4d10b56ac795eed8a46619da4b126a17d7c5bdc0\",\"bytes\":10060,\"sha256\":\"971393a9ce9f72fccd21f5b68aec066050c409a7c320e71255ead9d859911230\"},\"base_source\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json\",\"blob_sha\":\"191540daad5585891282fffd02662cdc661b0a61\",\"bytes\":252799,\"sha256\":\"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c\"}}")
MISSING = ("f64mean_avx2_layout_v1", "f64mean_avx2_load_v1",
           "f64mean_avx2_partial_v1", "f64mean_avx2_scalar_row_v1",
           "f64mean_avx2_vector_lane_v1", "f64mean_avx2_vector_row_v1")
UNIT = "main_callforward_3908_v1_57"
FIELDS = ("blob_sha", "bytes", "sha256")
MAX_PHYSICAL = 1048576


def need(value, message):
    if not value:
        raise ValueError("portable export SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in FIELDS}


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def reader(repository, external=None):
    root = Path(repository).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical repository")
    inputs = {}
    def read(pin):
        rel = PurePosixPath(pin["path"])
        need(not rel.is_absolute() and str(rel) == pin["path"] and ".." not in rel.parts
             and "\\" not in pin["path"], "normalized physical input")
        path = root / rel
        need(path.resolve(strict=True) == path and not path.is_symlink(), "fixed physical source")
        need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= MAX_PHYSICAL,
             "unchanged one MiB physical input limit")
        if external is None:
            with path.open("rb") as stream:
                before = os.fstat(stream.fileno())
                need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
                     "regular source has the complete declared size before reading")
                raw = stream.read(pin["bytes"] + 1)
                need(len(raw) == pin["bytes"] and stream.read(1) == b"", "complete bounded source EOF")
                after = os.fstat(stream.fileno())
            fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
            need(all(getattr(before, key) == getattr(after, key) for key in fields),
                 "physical source stayed stable")
        else:
            raw = external(pin)
        need(type(raw) is bytes and identity(raw) == wanted(pin), "whole byte/Git/SHA256 source")
        previous = inputs.setdefault(pin["path"], dict(pin))
        need(wanted(previous) == wanted(pin), "one complete identity per physical path")
        return raw
    return root, read, inputs


def original_module(root, pin, raw):
    module = types.ModuleType("fixed_original_portable_export_source_checker")
    module.__file__ = str(root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def export_line(raw):
    rows = raw.splitlines(keepends=True)
    need(len(rows) > 1 and rows[1].startswith(b"exports(") and rows[1].endswith(b")\n"),
         "one complete unit export line")
    return rows[1], rows[1][8:-2].decode("ascii").split(",")


def prepare(repository, external=None):
    root, read, inputs = reader(repository, external)
    raw_fixed = {key: read(pin) for key, pin in FIXED.items()}
    B = original_module(root, FIXED["portable"], raw_fixed["portable"])
    E, U = decode(raw_fixed["construction"]), decode(raw_fixed["unit_inputs"])
    PE, PU = decode(raw_fixed["parent_construction"]), decode(raw_fixed["parent_unit_inputs"])
    proof, S = decode(raw_fixed["derivation"]), decode(raw_fixed["base_source"])
    need(E["complete_unit_inputs"] == FIXED["unit_inputs"]
         and PE["complete_unit_inputs"] == FIXED["parent_unit_inputs"]
         and proof["current_construction"] == FIXED["construction"]
         and proof["prior_construction"] == FIXED["parent_construction"]
         and proof["unchanged_original_portable"] == FIXED["portable"]
         and proof["actual_original_failure"] == FIXED["actual_original_failure"],
         "complete original failure, checker and both construction routes")
    rows, previous = U["complete_units"], PU["complete_units"]
    need(len(rows) == len(previous) == 64
         and [row["name"] for row in rows] == [row["name"] for row in previous],
         "all64 complete units in unchanged order")
    bodies, core, coverage, routes = {}, {}, [], []
    changed = None
    for row, prior in zip(rows, previous):
        name = row["name"]
        before, after = read(prior["candidate"]), read(row["candidate"])
        parsed = B.parse_source(after, unit=True)
        old_line, old_exports = export_line(before)
        new_line, new_exports = export_line(after)
        if name == UNIT:
            need([name for name in new_exports if name not in old_exports] == list(MISSING)
                 and len(old_exports) == 47 and len(new_exports) == 53
                 and old_exports[-1] == "f64mean_avx2_sum_v1"
                 and new_exports == old_exports[:-1] + list(MISSING) + old_exports[-1:]
                 and before.count(old_line) == after.count(new_line) == 1
                 and before.replace(old_line, new_line, 1) == after
                 and after.replace(new_line, old_line, 1) == before,
                 "whole unit57 changes exactly six required names in its export line")
            suffix = before.split(old_line, 1)[1]
            need(suffix == after.split(new_line, 1)[1], "all import declarations and full bodies identical")
            changed = dict(name=name, before=prior["candidate"], after=row["candidate"],
                           complete_suffix=identity(suffix), before_exports=old_exports,
                           after_exports=new_exports, added_exports=list(MISSING),
                           whole_forward=True, whole_inverse=True)
        else:
            need(before == after, "every other complete unit byte unchanged")
        support = name in B.SUPPORT
        if support:
            need(B.sha(after) == B.SUPPORT[name], "unchanged pinned support unit")
        else:
            need(set(new_exports) == parsed["definitions"].keys(),
                 "every core definition exported before the original whole checker")
            for function, body in parsed["definitions"].items():
                need(function not in core, "one complete core definition")
                core[function] = body
        rel = "units/" + name + ".hepta"
        bodies[rel] = after
        coverage.append(dict(name=name, source=identity(after), support=support,
                             definitions=len(parsed["definitions"]), exports=len(new_exports),
                             exact_core_export_coverage=None if support else True))
        routes.append(dict(name=name, before=wanted(prior["candidate"]),
                           after=wanted(row["candidate"]), complete_bytes_equal=before == after))
    need(changed is not None and sum(row["complete_bytes_equal"] for row in routes) == 63,
         "exact one changed unit and63 preserved units")
    manifest = decode(read(S["complete_plan_manifest"]))
    plan_raw = b"".join(read(pin) for pin in manifest["complete_ordered_parts"])
    need(identity(plan_raw) == wanted(S["complete_plan_identity"]), "whole original aggregate-order plan")
    order = decode(plan_raw)[E["aggregate_reconstruction"]["base_order_field"]]
    names = order + E["aggregate_reconstruction"]["appended_functions"]
    need(len(names) == len(set(names)) == len(core) == 4019 and set(names) == set(core),
         "complete exact aggregate order and definition population")
    runtime = E["aggregate_reconstruction"]["fixed_header"].encode("ascii") + b"".join(core[n] for n in names)
    need(identity(runtime) == E["candidate_source"] == PE["candidate_source"]
         == proof["aggregate_before"] == proof["aggregate_after"],
         "whole aggregate remains exactly the original4019 numerical source")
    bodies["runtime.hepta"] = runtime
    candidate = E["manifest"]
    need(candidate["runtime"]["sha256"] == E["candidate_source"]["sha256"]
         and [entry["name"] for entry in candidate["units"]] == [row["name"] for row in rows]
         and len(candidate["units"]) == 64
         and set(bodies) == {candidate["runtime"]["path"]} | {e["path"] for e in candidate["units"]},
         "complete original portable manifest with runtime andall64 unit sources")
    for entry, row in zip(candidate["units"], rows):
        need(entry["path"] == "units/" + row["name"] + ".hepta"
             and entry["sha256"] == row["candidate"]["sha256"], "exact manifest-to-physical-unit join")
    need(E["main"]["global_exports"] == 4030
         and {key: value for key, value in E["main"].items() if key != "global_exports"}
         == {key: value for key, value in PE["main"].items() if key != "global_exports"},
         "only exported provider count changes, all actual call and ABI counts remain")
    return dict(root=root, read=read, inputs=inputs, portable=B, construction=E,
                manifest=candidate, bodies=bodies, changed=changed,
                coverage=coverage, routes=routes)


def physical_check(state, manifest, bodies, expected_failure=None):
    B = state["portable"]
    observed = {}
    expected = {path: identity(raw) for path, raw in bodies.items()}
    with tempfile.TemporaryDirectory(prefix="heptatorch-original-portable-export-source-") as name:
        root = Path(name).resolve(strict=True)
        for relative, raw in bodies.items():
            path = B.relative(root, relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                need(stream.write(raw) == len(raw), "write complete isolated source bytes")
                stream.flush()
                os.fsync(stream.fileno())
        def bind(path, sha=None):
            relative = path.relative_to(root).as_posix()
            need(relative in expected and path == B.relative(root, relative),
                 "original checker reads only the complete isolated source set")
            raw = B.read_file(path, sha)
            need(identity(raw) == expected[relative], "whole physical source read by the original checker")
            need(relative not in observed, "original checker reads each declared source once")
            observed[relative] = identity(raw)
            return raw
        try:
            runtime, units, facts = B.check_sources(copy.deepcopy(manifest), root, bind)
        except ValueError as error:
            need(expected_failure is not None and str(error) == expected_failure,
                 "only the exact original portable export predicate is an expected refusal")
            result = dict(status="REJECTED_BY_UNCHANGED_ORIGINAL_PORTABLE",
                          exception_type=type(error).__name__, complete_error=str(error),
                          complete_read_source_identities=observed, declared_unit_count=64,
                          original_check_sources_called=True, actual_native=False,
                          actual_HIA_compiler=False, actual_Torch=False)
        else:
            need(expected_failure is None, "missing required core export was accepted")
            E = state["construction"]
            need(runtime == bodies["runtime.hepta"] and identity(runtime) == E["candidate_source"]
                 and len(units) == len(manifest["units"]) == 64
                 and len(observed) == len(bodies) == 65
                 and facts["functions"] == E["main"]["core_functions"] == 4019
                 and facts["global_exports"] == E["main"]["global_exports"] == 4030
                 and facts["units_planned"] == 64 and facts["complete_core_bodies_matched"] == 4019
                 and facts["source_sha256"] == E["candidate_source"]["sha256"],
                 "actual complete original portable same-body/signature/acyclic source admission")
            for entry, raw, parsed in units:
                need(raw == bodies[entry["path"]], "whole returned original-checker unit bytes")
            result = dict(status="PASS_ACTUAL_ORIGINAL_PORTABLE_SOURCE_ONLY",
                          complete_original_result=facts,
                          complete_read_source_identities=observed,
                          original_check_sources_called=True, actual_native=False,
                          actual_HIA_compiler=False, actual_Torch=False)
    result["complete_temporary_source_tree_removed"] = not root.exists()
    need(result["complete_temporary_source_tree_removed"], "complete temporary source cleanup")
    return result


def verify(repository, controls=False, external_bind=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 source execution")
    state = prepare(repository, external_bind)
    positive = physical_check(state, state["manifest"], state["bodies"])
    negative = []
    if controls:
        path = "units/" + UNIT + ".hepta"
        original = state["bodies"][path]
        before_line, exports = export_line(original)
        for name in MISSING:
            need(exports.count(name) == 1, "one required export per rejection control")
            after_line = ("exports(" + ",".join(n for n in exports if n != name) + ")\n").encode("ascii")
            variant = original.replace(before_line, after_line, 1)
            need(variant.replace(after_line, before_line, 1) == original,
                 "whole one-export deletion inverse preserves every function/import byte")
            bodies = dict(state["bodies"])
            bodies[path] = variant
            manifest = copy.deepcopy(state["manifest"])
            entry = next(row for row in manifest["units"] if row["name"] == UNIT)
            entry["sha256"] = identity(variant)["sha256"]
            result = physical_check(state, manifest, bodies,
                                    "core unit must export all its functions")
            negative.append(dict(name="original-portable-missing-" + name, omitted_export=name,
                                 mutation_source=identity(variant), complete_original_checker=result,
                                 status="PASS"))
        need(len(negative) == len({row["omitted_export"] for row in negative}) == 6,
             "each required export individually rejected by the complete original checker")
    for pin in list(state["inputs"].values()):
        state["read"](pin)
    return dict(schema="heptatorch.f64-mean-avx2-order-union.core-export-closure.original-portable-source.v1",
                status="PASS_ACTUAL_ORIGINAL_PORTABLE_SOURCE_ONLY",
                actual_CPython=True, actual_HIA_compiler=False, actual_native=False, actual_Torch=False,
                full_PyTorch_qualification=False, original_checker=FIXED["portable"],
                actual_original_failure=FIXED["actual_original_failure"],
                source_construction=FIXED["construction"], complete_unit_inputs=FIXED["unit_inputs"],
                aggregate=state["construction"]["candidate_source"],
                complete_original_positive_check=positive, complete_export_line_route=state["changed"],
                all_64_unit_routes=state["routes"], all_64_export_coverage=state["coverage"],
                complete_missing_export_controls=negative,
                missing_export_rejection_control_count=len(negative),
                complete_input_pins=list(state["inputs"].values()),
                complete_inputs_rechecked=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--program-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve()
    raw = source.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.program_sha256, "whole caller-bound executing helper")
    report = verify(args.repository, controls=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh whole source report")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        payload = encode(report)
        need(stream.write(payload) == len(payload), "whole source report retained")
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps(dict(status=report["status"],
                          missing_export_rejection_control_count=report["missing_export_rejection_control_count"],
                          actual_native=False, actual_HIA_compiler=False, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
