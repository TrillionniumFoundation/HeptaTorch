#!/usr/bin/env python3
"""Execute the exact HIA image against complete actual Torch observations."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


inputs = module(HERE / "cases.py", "index_select_cases")
support = module(REPO / "tests/rankn_i64_reduce/qualify.py", "index_select_transport_support")
binding = module(HERE / "build_binding.py", "index_select_build_binding")


class Run(support.Run):
    def metadata(self, query, read, handle, expected, label):
        q = support.words(query["payload"])
        dtype = {"torch." + name: value for value, name in inputs.DTYPES.items()}[expected["dtype"]]
        width, rank = inputs.WIDTHS[dtype], len(expected["shape"])
        need(query["opcode"] == 147 and query["value"] == handle
             and (read is None or read["opcode"] == 147 and read["value"] == handle),
             (label, "query and logical read use the actual handle"))
        need(len(q) == 14 + 2 * rank and q[:6] == (1, dtype, rank, expected["numel"], expected["offset"],
             expected["storage_bytes"] // width), (label, "exact dtype, shape and Storage extent"))
        need(q[8:12] == (0, 0, 0, 0) and list(q[14:14 + rank]) == expected["shape"]
             and list(q[14 + rank:]) == expected["strides"], (label, "exact geometry, no-grad and version"))
        need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
             (label, "typed Tensor, Storage and Version owners"))
        need((q[12] == q[13] == 0) if rank <= 4 else
             ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16 * rank), (label, "rank-N geometry ownership"))
        if read is not None:
            need(read["payload"].hex() == expected["logical_hex"],
                 (label, "literal independent Torch result bytes", read["payload"].hex(), expected["logical_hex"]))
        return q


def create(run, row):
    geometry = inputs.geometry(row)
    data = bytes.fromhex(row["physical_hex"])
    return (147, 1, 1, run.wire.Payload(geometry), len(geometry), run.wire.Payload(data), len(data), 0)


def execute_case(run, reference):
    row, label = reference["input"], reference["input"]["id"]
    rank = len(row["source"]["shape"])
    selected = rank in (0, 4, 5, 32, 64) and row["group"] in ("rank-layout", "max-singleton-stride")
    selected |= row["group"] in ("special-bits", "huge-empty", "pages")
    selected |= row["group"] in ("bool-route", "bool-transpose-copy", "prefix-overflow")
    commands = [create(run, row["source"]), create(run, row["index"]),
                (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1)),
                (147, 1, 2, run.wire.reference(2))]
    index_snapshot = inputs.snapshot(row["index"])
    index_read = index_snapshot["numel"] * index_snapshot["width"] <= 524288
    if index_read:
        commands.append((147, 1, 3, run.wire.reference(2)))
    records = run.call(commands, label=label + "-create")
    handles = [r["value"] for r in records[:2]]
    original_queries = [run.metadata(records[2], records[3], handles[0], inputs.snapshot(row["source"]), label + "-source"),
                        run.metadata(records[4], records[5] if index_read else None, handles[1], index_snapshot, label + "-index")]
    before = run.owner(label + "-before", selected)
    memory = run.observe.Memory(before["bytes"])
    witnesses = [support.input_witness(memory, h) for h in handles]
    for name, handle in zip(("source", "index"), handles):
        node = memory.node(memory.row(1, handle)[6])
        need(memory.storage(node[27])[1].hex() == row[name]["physical_hex"], (label, "complete input bytes"))
    output = None
    if reference["status"] == "error":
        run.call([(154, 1, 1, *handles, row["dim"])], label=label + "-refused", error=2)
    else:
        records = run.call([(154, 1, 1, *handles, row["dim"]),
                           (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                          label=label + "-select")
        value, query, read = records
        need(value["opcode"] == 154 and value["payload"] == b"", (label, "index_select result schema"))
        output = value["value"]
        q = run.metadata(query, read, output, reference["result"], label + "-output")
        for field, observed in ((0, output), (6, q[6]), (7, q[7])):
            originals = handles if field == 0 else [old[field] for old in original_queries]
            need(observed not in originals, (label, "fresh output identity", field))
    after = run.owner(label + "-after", selected)
    memory = run.observe.Memory(after["bytes"])
    need(witnesses == [support.input_witness(memory, h) for h in handles], (label, "complete input ownership and bytes unchanged"))
    if output is not None:
        observed, expected = memory.tensor(output), reference["result"]
        need(observed["dtype"] == row["source"]["dtype"] and observed["offset"] == observed["version"] == 0,
             (label, "same-dtype fresh result"))
        for field in ("shape", "strides", "logical_hex", "physical_hex", "storage_bytes", "numel", "width"):
            need(observed[field] == expected[field], (label, "physical result", field))
    release = handles + ([output] if output is not None else [])
    run.call([(147, 1, 5, h) for h in release], label=label + "-release")
    final = run.owner(label + "-released", selected)
    final_memory = run.observe.Memory(final["bytes"])
    need(final_memory.live_tensor_count() == 0 and not final_memory.geometry_holds(), (label, "all public and geometry owners released"))
    return dict(id=label, status="PASS", reference_status=reference["status"],
                handles=handles, output=output, end_frame=run.session.frames,
                input_witness_sha256=inputs.digest(witnesses), physical_result_checked=output is not None,
                structural_owner_archive=selected)


def read_reference(path, case_source=None):
    report = json.loads((path / "report.json").read_text())
    process = json.loads((path / "process.json").read_text())
    raw = (path / "observations.jsonl.gz").read_bytes()
    need(report["status"] == "PASS_RANKN_INDEX_SELECT_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw), "complete pinned Torch stream identity")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2", "fixed actual CPU reference version and backend")
    official_path = REPO / "compatibility/pytorch-official-wheel-members.json"
    official_raw = official_path.read_bytes()
    need(sha(official_raw) == "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0", "unchanged official wheel member inventory")
    official = json.loads(official_raw)["members"]
    package_files = report["package_files_before"]
    need(package_files == report["package_files_after"] and len(package_files) == 3,
         "three actual core files stable across reference execution")
    seen = set()
    for path_name, observation in package_files.items():
        relative = "torch/" + path_name.split("/torch/", 1)[1]
        seen.add(relative)
        need(observation["sha256"] == official[relative]["sha256"]
             and observation["bytes"] == official[relative]["bytes"], "actual core file equals pinned official wheel member")
    need(seen == {"torch/__init__.py", "torch/_C.cpython-312-x86_64-linux-gnu.so", "torch/lib/libtorch_cpu.so"},
         "exact three-file identity scope; not full installation provenance")
    need(process["exit_code"] == process["stderr_bytes"] == 0 and process["stdout_EOF"] and process["stderr_EOF"],
         "actual reference process clean exit and both EOFs")
    for name in ("stdout", "stderr"):
        data = (path / ("process." + name)).read_bytes()
        need(sha(data) == process[name + "_sha256"] and len(data) == process[name + "_bytes"], "exact original reference stream")
    need(json.loads((path / "process.stdout").read_bytes().splitlines()[-1]) == report, "report matches actual reference stdout")
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    wanted = inputs.cases()
    need(len(rows) == report["cases"] == len(wanted) and [r["input"] for r in rows] == wanted,
         "complete unchanged literal input population")
    need(report["cases_sha256"] == inputs.digest(wanted), "fixed input population digest")
    for name in ("cases.py", "reference.py"):
        source = case_source if name == "cases.py" and case_source is not None else HERE / name
        need(sha(source.read_bytes()) == report["sources"][name], "unchanged reference producer " + name)
    return report, rows


def main():
    global inputs
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case-filter", help="Diagnostic subset; never complete qualification")
    parser.add_argument("--case-set", choices=("main", "supplement"), default="main")
    args = parser.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("assertions must be enabled")
    bound = binding.bind_build(args.build_report.resolve(), args.binary.resolve())
    case_source = HERE / ("cases.py" if args.case_set == "main" else "supplement_cases.py")
    inputs = module(case_source, "index_select_selected_cases")
    reference_report, rows = read_reference(args.reference.resolve(), case_source)
    if args.case_filter:
        rows = [r for r in rows if args.case_filter in r["input"]["id"]]
        need(bool(rows), "diagnostic filter selects cases")
    args.output.mkdir(parents=True, exist_ok=False)
    source_directory = args.output / "producer"
    source_directory.mkdir()
    for path in (Path(__file__), HERE / "cases.py", HERE / "reference.py", HERE / "build_binding.py", case_source):
        (source_directory / path.name).write_bytes(path.read_bytes())
    wire = module(REPO / "tests/differentiable_view_native_review/protocol.py", "index_select_wire")
    observe = module(REPO / "tests/rankn_tensor/observer.py", "index_select_owner_reader")
    started, observations, processes, run = time.monotonic(), [], [], None
    try:
        for start in range(0, len(rows), 32):
            run = Run(wire, observe, args.binary.resolve(), args.output / f"session-{start // 32:04d}")
            run.call([], label="initialize")
            for reference in rows[start:start + 32]:
                observations.append(execute_case(run, reference))
            run.finish()
            processes.append(dict(directory=run.path.name, frames=run.session.frames,
                                  rollback_bytes=run.rollback_bytes, readonly_bytes=run.readonly_bytes))
            run = None
            if len(observations) % 320 == 0:
                print(json.dumps(dict(completed=len(observations), total=len(rows))), flush=True)
        report = dict(status="PASS_DIAGNOSTIC_SUBSET" if args.case_filter else "PASS_RANKN_INDEX_SELECT_NATIVE_MATRIX",
                      cases=len(observations), successes=sum(r["reference_status"] == "success" for r in observations),
                      errors=sum(r["reference_status"] == "error" for r in observations),
                      processes=processes, frames=sum(p["frames"] for p in processes), build=bound,
                      reference_sha256=reference_report["observations_sha256"],
                      inputs_sha256=reference_report["cases_sha256"], case_filter=args.case_filter,
                      case_set=args.case_set,
                      elapsed_seconds=time.monotonic() - started, full_pytorch_rewrite_complete=False)
        (args.output / "observations.json").write_text(json.dumps(observations, indent=2, sort_keys=True) + "\n")
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if run is not None:
            run.failure()
        (args.output / "failure.txt").write_text(traceback.format_exc())
        (args.output / "completed.json").write_text(json.dumps(observations, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
