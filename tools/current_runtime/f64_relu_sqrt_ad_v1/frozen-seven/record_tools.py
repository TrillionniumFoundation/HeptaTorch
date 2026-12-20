"""Fixed independent F64 mean lifecycle regression.

All expected values come from the frozen rational matrix. No Torch is imported,
and no values from the implementation under test form the reference.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback
from fractions import Fraction

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def physical(stat):
    return dict(device=stat.st_dev, inode=stat.st_ino, mode=stat.st_mode,
                links=stat.st_nlink, bytes=stat.st_size,
                mtime_ns=stat.st_mtime_ns, ctime_ns=stat.st_ctime_ns)

def pin(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        before = physical(os.fstat(stream.fileno()))
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
        after = physical(os.fstat(stream.fileno()))
    assert before == after and size == before["bytes"], (str(path), before, after)
    return dict(bytes=size, sha256=digest.hexdigest(), physical=before)

def pack(values):
    values = [float(Fraction(x)) for x in values]
    return struct.pack("<" + str(len(values)) + "d", *values)

def unpack(raw):
    assert len(raw) % 8 == 0
    return struct.unpack("<" + str(len(raw) // 8) + "d", raw)

def verify_transport(directory, binary_pin):
    terminal = json.loads((directory / "transport.json").read_bytes())
    assert terminal["clean_eof"] and terminal["process_stopped"], terminal
    assert terminal["exit_code"] == 0 and not terminal["cleanup_errors"], terminal
    content = {key: binary_pin[key] for key in ("bytes", "sha256")}
    assert terminal["binary_before"] == terminal["binary_after"] == content
    count = 0
    with (directory / "frames.jsonl").open("r") as records, \
            (directory / "requests.frames.bin").open("rb") as requests, \
            (directory / "responses.frames.bin").open("rb") as responses:
        for line in records:
            frame = json.loads(line)
            for kind, stream in (("request", requests), ("response", responses)):
                piece = stream.read(frame[kind]["bytes"])
                assert len(piece) == frame[kind]["bytes"]
                assert hashlib.sha256(piece).hexdigest() == frame[kind]["sha256"]
                assert len(piece) >= 16 and struct.unpack_from("<Q", piece, 8)[0] + 16 == len(piece)
            count += 1
        assert not requests.read(1) and not responses.read(1)
    assert count == terminal["completed_frames"], (count, terminal)
    return dict(frames=count, terminal=terminal,
                originals={name: pin(directory / name) for name in (
                    "frames.jsonl", "requests.frames.bin", "responses.frames.bin", "transport.json")})

class Checks:
    def __init__(self, row):
        self.row = row
        row["checks"] = []
        row["observations"] = []

    def check(self, condition, label, detail=None):
        self.row["checks"].append(dict(label=label, passed=bool(condition)))
        assert condition, (label, detail)

    def tensor(self, tensor, expected, label, shape, dtype):
        raw = tensor.to_bytes()
        metadata = tensor.metadata()
        self.row["observations"].append(dict(
            label=label, data_hex=raw.hex(), shape=list(metadata.shape),
            dtype=str(metadata.dtype), requires_grad=metadata.requires_grad,
            is_leaf=metadata.is_leaf))
        self.check(metadata.dtype is dtype and metadata.shape == tuple(shape), label + "/dtype-shape")
        actual = unpack(raw)
        if expected == "nan":
            self.check(len(actual) == 1 and math.isnan(actual[0]), label + "/nan")
            return
        self.check(len(actual) == len(expected), label + "/length")
        for index, (value, rational) in enumerate(zip(actual, expected)):
            wanted = float(Fraction(rational))
            self.check(math.isclose(value, wanted, rel_tol=2e-15, abs_tol=0.0),
                       label + "/value/" + str(index),
                       dict(actual=value.hex(), expected=wanted.hex(), rational=rational))

    def gradient(self, tensor, expected, label, shape, dtype):
        gradient = tensor.grad
        self.check((gradient is None) == (expected is None), label + "/presence")
        if gradient is not None:
            self.tensor(gradient, expected, label, shape, dtype)

def run_case(ht, session, spec, row):
    checks = Checks(row)
    seed = session.from_bytes(pack([spec["seed"]]), (), dtype=ht.float64)
    seed_raw, seed_meta = seed.to_bytes(), seed.metadata()
    seed_handle = seed._handle
    graphs = []
    for index, graph in enumerate(spec["graphs"]):
        name = "graph/" + str(index)
        leaf = session.from_bytes(pack(graph["values"]), tuple(graph["shape"]),
                                  dtype=ht.float64, requires_grad=True)
        leaf_bytes = leaf.to_bytes()
        parent = leaf
        if "view" in graph:
            geometry = graph["view"]
            parent = leaf.as_strided(tuple(geometry["shape"]), tuple(geometry["strides"]),
                                     geometry["offset"])
            checks.tensor(parent, [graph["values"][i] for i in graph["logical_indices"]],
                          name + "/parent-view", geometry["shape"], ht.float64)
        output = getattr(parent, graph["operation"])()
        expected_forward = graph["expected_forward"]
        checks.tensor(output, expected_forward, name + "/forward", (), ht.float64)
        checks.check(output.requires_grad and not output.is_leaf, name + "/tracked-result")
        released = None
        if graph.get("nested"):
            released = output
            output = output.mean()
            checks.tensor(output, expected_forward, name + "/nested-forward", (), ht.float64)
        output.retain_grad()
        checks.check(output.retains_grad, name + "/retains-grad")
        if "prebind_input" in graph:
            leaf.grad = session.from_bytes(pack(graph["prebind_input"]),
                                            tuple(graph["shape"]), dtype=ht.float64)
        if "prebind_output" in graph:
            output.grad = session.from_bytes(pack([graph["prebind_output"]]), (), dtype=ht.float64)
        if graph.get("release_parent"):
            released = released if released is not None else parent
            checks.check(released is not leaf and released is not output, name + "/distinct-released-parent")
            token = released._handle
            released.release()
            checks.check(released._released, name + "/public-parent-released")
            row["observations"].append(dict(label=name + "/release", handle=token))
        graphs.append((leaf, output, leaf_bytes))

    for step_index, step in enumerate(spec["steps"]):
        prefix = "step/" + str(step_index)
        leaf, output, _ = graphs[step["graph"]]
        output.backward(seed, retain_graph=step["retain_graph"])
        checks.check(seed._handle == seed_handle, prefix + "/same-seed-handle")
        checks.check(seed.to_bytes() == seed_raw, prefix + "/seed-bytes-unchanged")
        checks.check(seed.metadata() == seed_meta, prefix + "/seed-metadata-unchanged")
        checks.check(seed.grad is None, prefix + "/seed-grad-remains-none")
        for graph_index, ((item, result, original), graph, expectation) in enumerate(
                zip(graphs, spec["graphs"], step["expected_graphs"])):
            label = prefix + "/graph/" + str(graph_index)
            checks.check(item.to_bytes() == original, label + "/leaf-data-unchanged")
            checks.gradient(item, expectation["input_gradient"], label + "/input-gradient",
                            graph["shape"], ht.float64)
            checks.gradient(result, expectation["output_gradient"], label + "/retained-output-gradient",
                            (), ht.float64)
            checks.tensor(result, graph["expected_forward"], label + "/forward-preserved", (), ht.float64)
        checks.check(session.audit(), prefix + "/native-audit")
    checks.check(seed.to_bytes() == seed_raw and seed.metadata() == seed_meta, "final/seed-preserved")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--matrix-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve()
    bindings = args.bindings.resolve()
    matrix_path = args.matrix.resolve()
    native = pin(binary)
    assert native["sha256"] == args.sha256
    matrix_pin = pin(matrix_path)
    assert matrix_pin["sha256"] == args.matrix_sha256
    matrix = json.loads(matrix_path.read_bytes())
    assert matrix["schema"] == "heptatorch.mean.f64.independent.rational-matrix.v1"
    assert matrix["torch_executed"] is False and len(matrix["cases"]) == 8
    sources = {str(path): pin(path) for path in sorted((bindings / "heptatorch").glob("*.py"))}
    sources[str(matrix_path)] = matrix_pin
    sources[str(Path(__file__).resolve())] = pin(Path(__file__).resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    snapshots = args.output / "executed-inputs"
    snapshots.mkdir()
    for number, name in enumerate(sources):
        (snapshots / ("%02d-" % number + Path(name).name)).write_bytes(Path(name).read_bytes())
    (args.output / "inputs-before.json").write_bytes(encoded(dict(native=native, sources=sources)))
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / "heptatorch/__init__.py"
    rows = []
    journal = args.output / "cases.jsonl"
    for spec in matrix["cases"]:
        row = dict(name=spec["name"], status="FAIL", reference="frozen exact rational expectations",
                   torch_executed=False)
        directory = args.output / spec["name"]
        try:
            with ht.TensorSession(binary, expected_sha256=args.sha256,
                                  trace_directory=directory) as session:
                try:
                    run_case(ht, session, spec, row)
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
                    try:
                        row["audit_after_failure"] = session.audit()
                    except BaseException:
                        row["audit_after_failure_error"] = traceback.format_exc()
        except BaseException:
            row["transport_context_error"] = traceback.format_exc()
            row["status"] = "FAIL"
        try:
            row["transport"] = verify_transport(directory, native)
        except BaseException:
            row["transport_verification_error"] = traceback.format_exc()
            row["status"] = "FAIL"
        rows.append(row)
        with journal.open("ab") as stream:
            stream.write(json.dumps(row, sort_keys=True, allow_nan=False).encode() + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        print(json.dumps(dict(name=row["name"], status=row["status"],
                              checks=len(row.get("checks", [])),
                              frames=row.get("transport", {}).get("frames")), sort_keys=True), flush=True)
    after = {name: pin(Path(name)) for name in sources}
    native_after = pin(binary)
    immutable = sources == after and native == native_after
    report = dict(schema="heptatorch.mean.f64.independent.actual.v1",
        status="PASS" if immutable and all(row["status"] == "PASS" for row in rows) else "FAIL",
        passed=sum(row["status"] == "PASS" for row in rows), total=len(rows),
        total_checks=sum(len(row.get("checks", [])) for row in rows),
        total_frames=sum(row.get("transport", {}).get("frames", 0) for row in rows),
        cases=rows, native_before=native, native_after=native_after,
        sources_before=sources, sources_after=after, input_identities_unchanged=immutable,
        reference="Finite independent rational mean/Jacobian; explicit binary64 comparison",
        torch_executed=False, full_numerical_interoperability_qualified=False,
        source33_qualified=False, original35_qualified=False,
        global_ownership_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in (
        "status", "passed", "total", "total_checks", "total_frames", "input_identities_unchanged")},
        sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
