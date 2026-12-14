#!/usr/bin/env python3
"""Audit fixed1466 -> current1888 sources; execute no numerical acceptance gate."""
import argparse
import ast
import difflib
import hashlib
import json
import lzma
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
NEW = "2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a"
IMAGE = "d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d"
OUTER = "29c5eeaaab03bed3fbb5acf6dcef4c65d9b2d8df631ea6e72bce3524637f28f5"
PREP = "49aa39492e107f571cf4b2577bd806c0cb50ee065703bb8da63b17328aabb93e"
ARCHIVE = "4de84e549aed1e247e5c08964ce597a4a577ce96aebb63f2dc9d1aa987541a24"
ROUTE = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CHANGED = ("command", "data_alias", "so_audit", "retained_row_release_original",
    "to_view_base_node", "to_view_base_release", "scalar_previous_dtype_audit",
    "f64_dtype_audit", "half_dtype_audit", "rankn_geometry_count",
    "rankn_wire_geometry_count", "rankn_descriptor_valid", "rankn_write_query",
    "rankn_geometry_hold_valid")
CASES = (("unsupported-F64-data-alias", "f64_48", 4, "000000000000f03f0000000000000080"),
    ("unsupported-half5-data-alias", "half47", 5, "003c0080"),
    ("unsupported-half6-data-alias", "half47", 6, "803f0080"))
CONTROLS = {
    "f64": ("16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8", "ba632c235c28f95fa7464673d4ca5b4f556d727712154f5d8a349e4cf7c7078b"),
    "half": ("5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b", "7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a")}
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(ok, why):
    if not ok:
        raise ValueError("current1888 Original35 source audit: " + why)


def document(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON token: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, spelling, expected=None):
        path = Path(spelling).absolute()
        before = path.lstat()
        need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "ordinary canonical input")
        raw = path.read_bytes()
        after = path.lstat()
        identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete input")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode))
        need(expected is None or row["sha256"] == expected, "fixed complete bytes: " + str(path))
        need(self.records.setdefault(str(path), row) == row, "one stable path identity")
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            need(len(self.read(path, row["sha256"])) == row["bytes"], "unchanged complete input")


def functions(raw, count):
    matches = list(FUNCTION.finditer(raw))
    rows = {m[1].decode(): m[0] for m in matches}
    need(len(rows) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)) == count, "whole function population")
    return rows


def relation(before, after):
    need(sha(before) == OLD and sha(after) == NEW, "both entire fixed aggregates")
    old, new = functions(before, 1466), functions(after, 1888)
    need(list(new)[:len(old)] == list(old), "all original names and order retained")
    changed = tuple(name for name in old if old[name] != new[name])
    need(changed == CHANGED, "exact fourteen changed whole bodies")
    added = [name for name in new if name not in old]
    need(len(added) == 422, "complete added population")
    restored = after
    for name in reversed(added):
        need(restored.count(new[name]) == 1, "one removable complete body")
        restored = restored.replace(new[name], b"", 1)
    forward = before
    for name in changed:
        need(restored.count(new[name]) == forward.count(old[name]) == 1, "one whole function patch")
        restored = restored.replace(new[name], old[name], 1)
        forward = forward.replace(old[name], new[name], 1)
    forward += b"".join(new[name] for name in added)
    need(restored == before and forward == after, "complete forward and inverse source bytes")
    need(new["rankn_views_previous_command"].replace(b"fn rankn_views_previous_command(",
         b"fn command(", 1) == old["command"], "complete original1466 dispatcher retained")
    need(old["data_alias"].replace(b"  branch v28 b3(v7) b4(v7,v8)\n",
         b"  branch v22 b3(v7) b4(v7,v8)\n", 1) == new["data_alias"], "one explicit data_alias branch change")
    changes = {}
    for name in changed:
        changes[name] = dict(original=dict(bytes=len(old[name]), sha256=sha(old[name])),
            actual=dict(bytes=len(new[name]), sha256=sha(new[name])),
            complete_original_body=old[name].decode(), complete_actual_body=new[name].decode(),
            unified_diff="".join(difflib.unified_diff(old[name].decode().splitlines(True),
                new[name].decode().splitlines(True), fromfile="1466/" + name, tofile="1888/" + name)),
            runtime_equivalence_granted=False)
    return new, dict(original_functions=1466, actual_functions=1888, unchanged_original_bodies=1452,
        changed_body_names=list(changed), added_body_names=added, changes=changes,
        complete_forward_bytes_equal=True, complete_inverse_bytes_equal=True,
        source_projection_compiled=False, semantic_equivalence_inferred_from_byte_inverse=False)


def dispatch(bodies, inputs):
    path = ROOT / "tools/current_runtime/canonical933_admission/command_routes.py"
    module = types.ModuleType("current1888_original_dispatch_audit")
    module.__file__ = str(path)
    exec(compile(inputs.read(path, ROUTE), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    args = tuple(("original_argument", i) for i in range(6))
    points = list(range(159)) + [1 << 32, (1 << 32) + 55, (1 << 32) + 158, (1 << 64) - 1]
    paths, wrappers = [], {}
    for opcode in points:
        name, chain = "command", []
        for _ in range(64):
            if name == "rankn_views_previous_command":
                break
            need(name in bodies and name not in [r["function"] for r in chain], "finite explicit wrapper path")
            def read(target, operands):
                if target != "getr":
                    return False, None
                need(operands == (args[0], args[3]), "only full-width original opcode word read")
                return True, opcode
            target, delegated, trace = module.trace(bodies[name], args, read)
            need(delegated == args, "all six original arguments identical")
            chain.append(dict(function=name, target=target, path=trace))
            wrappers[name] = dict(bytes=len(bodies[name]), sha256=sha(bodies[name]))
            name = target
        need(name == "rankn_views_previous_command", "old opcode reaches complete saved1466 dispatcher")
        paths.append(dict(opcode=opcode, chain=chain))
    return dict(reader_sha256=ROUTE, representatives=points, complete_wrapper_bodies=wrappers,
        paths=paths, original_arguments_identical=True, source_dispatch_only=True)


def original_sources(outer, inputs):
    pins = {}
    for path, row in outer["inputs"].items():
        for prefix in ("tools/current_runtime/rankn_kernels_original35_v1/", "tests/rankn_kernels_original35/"):
            if prefix in path:
                relative = prefix + path.split(prefix, 1)[1]
                pin = {key: row[key] for key in ("bytes", "sha256")}
                need(pins.setdefault(relative, pin) == pin, "historical duplicate source identities agree")
    need(len(pins) == 78, "all78 V10 module/reference paths named by original outer receipt")
    for path, pin in pins.items():
        need(len(inputs.read(ROOT / path, pin["sha256"])) == pin["bytes"], "entire original V10 source bytes")
    for group, (whole, function) in CONTROLS.items():
        raw = inputs.read(HERE / "original" / (group + "_controls.py"), whole)
        nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == "entry_controls"]
        lines = raw.splitlines(True)
        need(len(nodes) == 1 and sha(b"".join(lines[nodes[0].lineno - 1:nodes[0].end_lineno])) == function,
             "whole original entry_controls source: " + group)
        needle = b"('data-alias', (55, f64))" if group == "f64" else b"('data-alias',(55,token))"
        need(needle in raw, "entire original opcode55 request retained")
    return dict(unique_outer_bound_paths=78, files=pins, all_whole_file_bytes_match=True,
        original206_observer_population_not_yet_rebound=True, historical_modes_not_inferred_from_git=True)


def audit(args):
    inputs = Inputs()
    inputs.read(__file__)
    old_raw, new_raw = inputs.read(args.legacy_source, OLD), inputs.read(args.actual_source, NEW)
    outer_raw = lzma.decompress(inputs.read(args.historical_outer_report))
    need(sha(outer_raw) == OUTER, "entire historical V10 outer receipt")
    outer = document(outer_raw)
    prepared_stored = inputs.read(args.historical_preparation)
    prepared_raw = lzma.decompress(prepared_stored) if args.historical_preparation.suffix == ".xz" else prepared_stored
    need(sha(prepared_raw) == PREP, "entire original preparation bytes")
    prepared = document(prepared_raw)
    need(outer["preparation_sha256"] == PREP and outer["status"] == "PASS_ACTUAL_1466_ORIGINAL35_AND_F64"
         and outer["source_sha256"] == prepared["source_sha256"] == OLD, "explicit historical1466 subject")
    need((prepared["original_files"], prepared["original35_groups"], prepared["original35_cases"],
          prepared["mandatory_F64_cases"], prepared["mandatory_F64_sessions"]) == (206, 35, 16365, 1124, 1175),
         "unchanged original populations")
    need(prepared["fixed_reference_unique_files"] == 12570 and prepared["fixed_reference_bytes"] == 961022970,
         "complete historical fixed-reference scope")
    archive = document(inputs.read(args.archive_report))
    need(archive["status"] == "PASS_COMPLETE_ARCHIVE_HEADER_SCAN" and archive["archive_sha256"] == ARCHIVE
         and archive["archive_bytes"] == 1424676960 and archive["members"] == 27146
         and archive["logical_bytes"] == 2453935520 and archive["member_types"] == {"0": 24606, "5": 2540}
         and not archive["native_executed"] and not archive["Torch_executed"] and not archive["current1888_qualified"],
         "complete archive header scan is only metadata/source recovery")
    selected = [r for r in archive["selected"] if r["name"] == "original35-prepared/rankn-preparation.json"]
    need(len(selected) == 1 and selected[0]["sha256"] == PREP
         and selected[0]["size"] == len(prepared_raw) == 979197 and selected[0]["mode"] == 0o600,
         "entire original preparation recovered from exact archive member")
    new, source = relation(old_raw, new_raw)
    routes, population = dispatch(new, inputs), original_sources(outer, inputs)
    inputs.recheck()
    return dict(schema="heptatorch.original35-current1888.source-admission-audit.v1",
        status="PASS_SOURCE_DELTA_AND_RECOVERY_AUDIT_ONLY", source_sha256=NEW, native_sha256=IMAGE,
        legacy_source_sha256=OLD, legacy_outer_report_sha256=OUTER, recovered_preparation_sha256=PREP,
        source_relation=source, retained_original_dispatch=routes, recovered_v10_sources=population,
        fixed_denominators=dict(original_sources=206, source_gates=33, groups=35, cases=16365,
            F64_cases=1124, F64_sessions=1175, resource_groups=7, original76_cases=76),
        original_numerical_stage_budgets=prepared["original_numerical_stage_budgets"],
        archive=dict(sha256=ARCHIVE, bytes=1424676960, files=24606, directories=2540,
            logical_bytes=2453935520, fixed_reference_files=12570, fixed_reference_bytes=961022970,
            full_member_payload_custody_replayed=False),
        typed_data_alias_successor_candidates=[dict(label=label, group=group, dtype=dtype, opcode=55,
            shape=[2], physical_hex=raw, original_expected_status=7, current_native_status=None,
            fixed_Torch_reference_collected=False, status="HOLD_PENDING_REFERENCE_NATIVE_OWNER_REPLAY",
            original_request_preserved=True, old_refusal_success_not_credited=True)
            for label, group, dtype, raw in CASES],
        retained_typed_detach_cases=["unsupported-F64-detach", "unsupported-half5-detach", "unsupported-half6-detach"],
        typed_detach_source_rebinding_required=True, data_alias_requires_distinct_Version_counter_contract=True,
        blockers=["Complete206 observer and12570 reference byte/mode custody under new physical paths",
            "Original-domain proof for14 changed bodies and explicit actual1888 build-reader binding",
            "Three exact opcode55 fixed-Torch/native/full-Owner successor contracts",
            "Fresh CPython3.12 oracle or full-custody historical oracle recovery",
            "All33 source gates,1124 F64 cases/1175 sessions,35 groups/16365 cases and full physical replays"],
        original_case_denominators_preserved=True, historical_numerical_qualification_transferred=False,
        Torch_executed=False, native_executed=False, current1888_original35_admitted=False,
        current1888_original35_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs.records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("legacy-source", "actual-source", "historical-outer-report", "historical-preparation", "archive-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new output file")
    report = audit(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "fixed_denominators",
        "current1888_original35_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
