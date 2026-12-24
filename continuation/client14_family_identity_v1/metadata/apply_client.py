#!/usr/bin/env python3
"""Repair empty rank-N metadata and repeat the complete expanded public client SOURCE."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/client14_family_identity_v1/metadata/"


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete input path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound whole input SHA256")
    value = json.loads(raw)
    pin = value["common"]
    file = root / pin["path"]
    body = file.read_bytes()
    expected = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                    blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if {key: pin[key] for key in expected} != expected:
        raise ValueError("whole original public utility identity")
    A = types.ModuleType("fixed_i64_rankn_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current repository")
    custody.read(file, pin, 1 << 20)
    A.need(A.same(A.decode(custody.read(path)), value), "strict whole current input")
    A.need(value["schema"] == "heptatorch.rankn-empty-metadata.input.v1", "fixed input schema")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed current program path")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value



def read_json(A, custody, root, pin):
    return A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))


def load_fixed(A, custody, root, pin, tag):
    path = A.relative(root, pin["path"])
    return A.load_module(custody.read(path, pin, 1 << 20), path, tag)


def original_geometry(A, custody, root, pin):
    contract = read_json(A, custody, root, pin)
    A.need(contract["schema"] == "heptatorch.rankn-empty-metadata.original-hia-contract.v1"
           and contract["HIA_changed"] is False and contract["actual_HIA"] is False,
           "complete original geometry source scope")
    units = {p["path"]: custody.read(A.relative(root, p["path"]), p, 1 << 20)
             for p in contract["source_units"]}
    A.need(len(units) == 2 and [r["name"] for r in contract["functions"]] == [
        "rankn_geometry_count", "rankn_wire_geometry_count"], "two complete original geometry entry points")
    rows = []
    for row in contract["functions"]:
        body = row["body"].encode()
        raw = units[row["source"]["path"]]
        at = row["source_offset_bytes"]
        A.need(type(at) is int and at >= 0 and raw.count(body) == 1
               and raw[at:at + len(body)] == body and A.same(A.identity(body), row["identity"]),
               "complete original geometry function in its complete original unit")
        A.need(b'{"value":9223372036854775807}' in body
               and b"block empty_ok()" in body
               and b"prefix_quotient:u64 = int.div.checked(prefix_limit,prefix_prefix_check)" in body
               and b"branch v30 empty_ok() nonempty(" in body,
               "original signed geometry, checked-prefix and empty-before-extent source boundaries")
        rows.append(dict(name=row["name"], source=row["source"], offset_bytes=at,
                         identity=row["identity"]))
    return dict(status="PASS_COMPLETE_ORIGINAL_GEOMETRY_SOURCE_ONLY",
                contract=pin, original_units=contract["source_units"], full_functions=rows,
                HIA_changed=False, actual_HIA=False, native_qualification=False)


def derive_metadata_client(A, custody, repository, I, original14):
    root = Path(repository).absolute()
    parent_input = read_json(A, custody, root, I["parent_input"])
    A.need(I["schema"] == "heptatorch.rankn-empty-metadata.input.v1"
           and parent_input["schema"] == "heptatorch.i64-expanded-public-client.input.v1"
           and A.same(I["source_files"], parent_input["source_files"])
           and A.same(I["common"], parent_input["common"])
           and A.same(I["parent_program"], parent_input["program"]),
           "exact original expanded source producer and complete common client")
    expanded = load_fixed(A, custody, root, I["parent_program"], "empty_geometry_expanded_producer")
    before14, base_source = expanded.derive_expanded_client(A, custody, root, parent_input, original14)
    delta = read_json(A, custody, root, I["delta"])
    A.need(delta["schema"] == "heptatorch.rankn-empty-metadata.complete-literal-delta.v1"
           and delta["target"] == "heptatorch/_rankn.py"
           and A.same(delta["parent_input"], I["parent_input"])
           and A.same(delta["before"], {name: A.identity(raw) for name, raw in before14.items()})
           and A.same(base_source["complete_after14"], delta["before"]),
           "entire immediately preceding expanded fourteen-file client")
    name, edit = delta["target"], delta["edit"]
    old, new = edit["before"].encode(), edit["after"].encode()
    A.need(edit["count"] == 1 and old and new and before14[name].count(old) == 1,
           "one complete original metadata validation block")
    after14 = dict(before14)
    after14[name] = before14[name].replace(old, new, 1)
    A.need(after14[name].count(new) == 1 and after14[name].replace(new, old, 1) == before14[name],
           "entire original metadata source inverse")
    A.need(A.same({name: A.identity(raw) for name, raw in after14.items()}, delta["after"])
           and A.same(I["candidate"], delta["candidate"])
           and custody.read(A.relative(root, I["candidate"]["path"]), I["candidate"], 1 << 20)
               == after14[name], "entire final fourteen files and exact metadata carrier")
    hia = original_geometry(A, custody, root, I["original_HIA_contract"])
    A.need(A.same(I["original_HIA_contract"], delta["original_HIA_contract"]),
           "exact original geometry source binding")
    parent = load_fixed(A, custody, root, parent_input["parent_controls"], "empty_geometry_public_controls")
    controls = load_fixed(A, custody, root, I["controls"], "empty_geometry_actual_controls")
    metadata = controls.verify(parent, before14, after14, delta)
    A.need(metadata["schema"] == "heptatorch.rankn-empty-metadata.source-controls.v1"
           and metadata["status"] == "PASS_COMPLETE_EMPTY_METADATA_SOURCE_ONLY"
           and metadata["original_and_candidate_controls_each"] == 214
           and metadata["original"]["controls"] == metadata["candidate"]["controls"] == 214
           and metadata["exact_changed_observations"] == 52
           and len(metadata["changed_observations"]) == 52
           and metadata["all5_mutations_rejected"] is True and len(metadata["rejected_mutations"]) == 5,
           "all complete original/current metadata observations and regressions")
    metadata.update(complete_delta=I["delta"], complete_before14=delta["before"],
                    complete_after14=delta["after"], original_hia_geometry=hia,
                    complete_program=I["program"], complete_controls_program=I["controls"])

    inputs = {family: read_json(A, custody, root, pin)
              for family, pin in parent_input["families"].items()}
    scalar = load_fixed(A, custody, root, inputs["scalar"]["controls"], "final_scalar_controls")
    pairs = load_fixed(A, custody, root, inputs["scalar"]["tensor_controls"], "final_pair_controls")
    unary = load_fixed(A, custody, root, inputs["unary"]["controls"], "final_unary_controls")
    comparison = load_fixed(A, custody, root, inputs["comparison"]["controls"], "final_comparison_controls")
    merged = dict(
        legacy_binary=parent.exercise_routes(after14, "empty_final_eight"),
        tensor_pairs=pairs.exercise(parent, after14, "empty_final_pair95", repaired=True),
        scalar=scalar.exercise(parent, after14, "empty_final_scalar302", enabled=True),
        unary=unary.exercise(parent, after14, "empty_final_unary361", candidate=True),
        comparison=comparison.exercise(parent, after14, "empty_final_comparison469"))
    A.need(A.same(merged, base_source["merged_controls"]),
           "all1623 complete final interface observations unchanged after metadata repair")
    source = A.decode(A.encode(base_source))
    source.update(
        complete_after14=delta["after"], metadata_repair=metadata,
        changed_modules=source["changed_modules"] + [name], unchanged_module_count=9,
        changed_existing_callables=source["changed_existing_callables"] + [[name, "metadata"]],
        merged_controls=merged, metadata_source_controls=214, final_source_observation_total=1837,
        all1623_interface_observations_reexecuted_after_metadata_repair=True,
        complete_metadata_forward_inverse=True,
        inherited_expanded_source=dict(program=I["parent_program"], input=I["parent_input"],
                                       complete_client14=delta["before"]),
        composition_stages=[dict(kind="disjoint-public-interface-composition",
                                 input=I["parent_input"], after14=delta["before"]),
                            dict(kind="empty-metadata-validation-repair",
                                 delta=I["delta"], after14=delta["after"])])
    A.need(source["schema"] == "heptatorch.i64-expanded-public-client.source-controls.v1"
           and source["status"] == "PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and source["merged_control_total"] == 1623 and len(source["changed_modules"]) == 5
           and A.same(A.decode(A.encode(source)), source),
           "same complete actual SOURCE admission protocol with explicit metadata stage")
    custody.stable()
    return after14, source, base_source


def compact(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and root != output and root not in output.parents and output not in root.parents,
           "fresh separate complete SOURCE output")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-expanded-public-client.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False,
                  actual_Torch=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False, current_source_only=True)
    failure = None
    try:
        original14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                      for name, pin in I["source_files"].items()}
        after14, source, base_source = derive_metadata_client(A, custody, root, I, original14)
        base_raw = compact(base_source)
        A.need(A.same(A.decode(base_raw), base_source), "whole original expanded SOURCE roundtrip")
        source["inherited_expanded_source"]["complete_report"] = A.put(
            output / "expanded-base-source.json", base_raw)
        output_pins = {name: A.put(A.relative(output / "client14", name), raw)
                       for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14),
               "all14 exact final source output paths")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in output_pins.items()}
        A.need(reread == after14, "all14 complete final source bytes read back")
        custody.stable()
        report.update(status="PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY",
                      complete_controls=source, complete_client14=output_pins,
                      source_producer=I["program"],
                      source_input=dict(path=PREFIX + "input.json",
                                        **custody.files[str(root / PREFIX / "input.json")]["identity"]),
                      complete_input_custody=A.decode(A.encode(custody.files)))
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_EXPANDED_I64_CLIENT_SOURCE",
                      error=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
    raw = compact(report)
    A.need(A.same(A.decode(raw), report), "whole final admission report roundtrip")
    pin = A.put(output / "report.json", raw)
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
