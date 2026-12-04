#!/usr/bin/env python3
"""Qualify original PR118 abs kernels in a complete freshly built common image."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
OP = 26
PINS = {
    "tools/current_runtime/opt_in_abs/project_common.py": "bb54ac4478e79bce6ca6beca9e2f0ecf4c675b61",
    "tools/current_runtime/opt_in_abs/qualify.py": "5cac3ecd7055917a730321309e4854f85d2011e5",
    "tools/current_runtime/opt_in_integral_prod/qualify.py": "f14690e00072f6dc8f130195acac37f3b8293889",
    "tools/current_runtime/build.py": "106d213559e790b619a54801f45b61a06d8cb7da",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name, git_blob=None):
    raw = path.read_bytes()
    if git_blob:
        require(blob(raw) == git_blob, "pinned Python input changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)


def bind_build(a, projector, builder):
    """Re-run the frozen source admission and bind all actual cold-build outputs."""
    report_raw = (a.build / "build.json").read_bytes()
    report = json.loads(report_raw)
    source = builder.read_file(a.build / "runtime.hepta", report["source_sha256"])
    image = builder.read_file(a.build / "heptatorch", report["native_sha256"])
    require(report["status"] == "PASS_NATIVE_BUILD_ONLY", "actual successful cold build required")
    require(report["all_inputs_unchanged"] and not report["objects_reused"], "cold build custody")
    require(report["compiler_sha256"] == builder.COMPILER and report["linker_sha256"] == builder.LINKER,
            "fixed native compiler and linker")
    manifest_raw = builder.read_file(a.build / "manifest.json", report["manifest_sha256"])
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    manifests = []
    for name, expected in report["inputs"].items():
        path = Path(name)
        raw = builder.read_file(path, expected["sha256"])
        require(len(raw) == expected["bytes"], "build input length: " + name)
        if path.name == "manifest.json" and sha(raw) == report["manifest_sha256"]:
            manifests.append(path)
    require(len(manifests) == 1, "one original source manifest required")
    reread, units, source_proof = builder.check_sources(manifest, manifests[0].parent, builder.read_file)
    require(reread == source and len(units) == len(report["units"]), "complete source readmission")
    processes = report["processes"]
    require(len(processes) == len(units) + 1, "one actual process per unit and link")
    objects = []
    for (entry, unit_source, parsed), unit, process in zip(units, report["units"], processes[:-1], strict=True):
        name = entry["name"]
        require(unit["name"] == process["name"] == name, "unit process order")
        copied = builder.read_file(a.build / (name + ".hepta"), unit["source_sha256"])
        require(copied == unit_source and unit["functions"] == parsed["functions"], "unit source coverage")
        obj = builder.read_file(a.build / (name + ".o"), unit["object_sha256"])
        require(len(obj) == unit["object_bytes"], "object size")
        require(process["input_sha256"] == sha(copied) and process["input_bytes"] == len(copied),
                "actual compiler stdin binding")
        require(process["stdout_sha256"] == sha(obj) and process["stdout_bytes"] == len(obj),
                "actual compiler stdout binding")
        objects.append(obj)
    for process in processes:
        require(process["started"] and process["exit_code"] == 0 and process["stdout_EOF"]
                and process["stderr_EOF"] and process["stderr_bytes"] == 0,
                "completed successful native process required")
        stderr = builder.read_file(a.build / (process["name"] + ".stderr"), process["stderr_sha256"])
        require(stderr == b"", "native stderr must be empty")
    linker_input = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    linker_input += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    require((a.build / "link.request.bin").read_bytes() == linker_input, "link object sequence changed")
    link = processes[-1]
    require(link["name"] == "link" and link["input_sha256"] == sha(linker_input)
            and link["input_bytes"] == len(linker_input) and link["stdout_sha256"] == sha(image)
            and link["stdout_bytes"] == len(image), "actual linker/image binding")
    for name, expected in (("stack-module-compiler", builder.COMPILER), ("stack-linker-session", builder.LINKER)):
        builder.read_file(a.build / "toolchain" / name, expected)
    return {"source_sha256": sha(source), "native_sha256": sha(image),
            "build_receipt_sha256": sha(report_raw), "manifest_sha256": sha(manifest_raw),
            "complete_source_readmission": source_proof, "component": projector.admit_component(source),
            "cold_native_processes": len(processes), "all_bound_inputs_rechecked": len(report["inputs"])}


def inputs(helper, width):
    result = [("original-frac-matrix", shape, words) for shape, words in helper.cases()]
    sign = 1 << (width - 1)
    inf = 0x7F800000 if width == 32 else 0x7FF0000000000000
    quiet = 1 << (22 if width == 32 else 51)
    words = (sign, sign | inf | 1, sign | inf | quiet | 7, inf | 3, sign | 1, sign | inf, inf)
    for count in (*range(1, 35), 63, 64, 65):
        result.append(("original-abs-vector-tail", (count,), tuple(words[i % len(words)] for i in range(count))))
    require(len(result) == {32: 346, 64: 632}[width], "original PR118 positive input matrix changed")
    fraction = 23 if width == 32 else 52
    exponent_bits = 8 if width == 32 else 11
    frac_mask = (1 << fraction) - 1
    for label, fractions in (("all-exponents-boundary", (0, 1, frac_mask)),
                             ("all-exponents-quiet-bit", (quiet, quiet | 7))):
        values = tuple((exponent << fraction) | piece | signed
                       for exponent in range(1 << exponent_bits)
                       for piece in fractions for signed in (0, sign))
        result.append((label, (len(values),), values))
    rng = random.Random(261204 + width)
    for shape in ((4096,), (2, 3, 257), (1, 1, 3, 17)):
        result.append(("recovery-random-words", shape, tuple(rng.getrandbits(width) for _ in range(math.prod(shape)))))
    return result


def torch_tensor(torch, helper, width, shape, words):
    raw = helper.raw(words)
    dtype = torch.float32 if width == 32 else torch.float64
    seed = torch.frombuffer(bytearray(raw), dtype=dtype) if raw else torch.empty(0, dtype=dtype)
    return seed.reshape(shape).clone()


def observe(a, torch, helpers):
    data, expected, records = {}, {}, []
    with (a.output / "reference.frames.bin").open("xb") as stream:
        for width, helper in helpers.items():
            data[width], expected[width] = inputs(helper, width), []
            for index, (label, shape, words) in enumerate(data[width]):
                raw = helper.raw(words)
                x = torch_tensor(torch, helper, width, shape, words)
                y = torch.ops.aten.abs.default(x)
                result = bytes(y.untyped_storage())
                require(tuple(y.shape) == shape and y.dtype == x.dtype and not y.requires_grad, "Torch output metadata")
                require(y.storage_offset() == y._version == x._version == 0, "Torch output/input version")
                require(y.untyped_storage()._cdata != x.untyped_storage()._cdata, "Torch fresh storage")
                require(bytes(x.untyped_storage()) == raw, "Torch input unchanged")
                signless = (1 << (width - 1)) - 1
                require(result == helper.raw(tuple(word & signless for word in words)), "Torch abs sign-mask contract")
                offset = stream.tell()
                stream.write(struct.pack("<4Q", width, index, len(raw), len(result)) + raw + result)
                expected[width].append((tuple(y.stride()), result))
                records.append({"width": width, "index": index, "label": label, "shape": shape,
                                "strides": list(y.stride()), "offset": offset,
                                "input_sha256": sha(raw), "output_sha256": sha(result), "elements": len(words)})
    save(a.output / "reference.json", {"actual_torch": True, "cases": records,
         "frames_sha256": sha((a.output / "reference.frames.bin").read_bytes())})
    return data, expected


def terminal(session, decoder):
    require(session.run([(53,)])[0]["value"] == 1, "native ownership audit")
    counts = decoder(session.owner()["bytes"]).live_counts()
    require(all(counts[i] == 0 for i in (0, 2, 3, 6)), "live Tensor/Version/Hold/Generator at terminal")
    session.finish()
    return counts


def result(a, prod, wire, decoder, helper, width, session, token, reference, parents=()):
    old = prod.meta(wire, session, token)
    n = reference.numel()
    read = 39 if width == 32 else 98
    observed = session.run([(read, token, 0, n)])[0]
    expected = bytes(reference.untyped_storage())
    require(tuple(old["shape"][:old["rank"]]) == tuple(reference.shape)
            and tuple(old["strides"][:old["rank"]]) == tuple(reference.stride()), "shape/strides")
    require(old["numel"] == n and old["storage_bytes"] == n * (width // 8), "extent")
    require(old["storage_offset"] == old["requires_grad"] == old["version"] == 0, "fresh result metadata")
    require(observed["value"] == n and observed["payload"] == expected, "bitwise result")
    require(helper.physical(session, decoder, token, old) == expected, "physical output storage")
    for prior in parents:
        require(old["storage_id"] != prior["storage_id"] and old["version_id"] != prior["version_id"],
                "fresh Storage and Version")
    return old, expected


def positives(a, wire, decoder, helpers, data, expected):
    session = wire.Session(a.build / "heptatorch", directory=a.output / "positive")
    rows = []
    for width, helper in helpers.items():
        for (label, shape, words), (stride, wanted) in zip(data[width], expected[width], strict=True):
            row = helper.run_positive(wire, decoder, session, shape, words, stride, wanted, OP)
            row.update(width=width, label=label)
            rows.append(row)
    counts = terminal(session, decoder)
    return rows, counts


def controls(a, prod, wire, decoder, torch, helpers):
    session = wire.Session(a.build / "heptatorch", directory=a.output / "controls")
    report = {"invalid_stale_dtype_or_prefix_controls": 0, "F32_unary_layout_refusals": 0,
              "F32_unary_grad_refusals": 0, "inherited_F64_view_constructor_refusals": 0,
              "inherited_F64_grad_constructor_refusals": 0, "F32_contiguous_alias_positives": 0,
              "local_reference_chains": 0, "local_reference_edges": 0}
    for bad in (0, 1):
        session.error([(3, OP, bad)], 1)
        report["invalid_stale_dtype_or_prefix_controls"] += 1
    layouts = (((3, 2), (1, 3), 0), ((2,), (1,), 1),
               ((2, 2), (1, 1), 0), ((2, 3), (0, 1), 0))
    aliases = (((2, 3), (3, 1), 0), ((1, 6), (99, 1), 0))
    for width, helper in helpers.items():
        values = tuple(helper.WORDS[:6])
        (source_row,) = session.run([helper.tensor(wire, (2, 3), values)])
        source = source_row["value"]
        before = prod.meta(wire, session, source)
        original = helper.raw(values)
        for shape, stride, offset in (*layouts, *aliases):
            cfg = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                              *stride, *([0] * (4 - len(shape))), offset)
            command = (111, source, wire.Payload(cfg), 80)
            if width == 64:
                # This reviewed candidate retains the inherited constructor refusal.
                # An accepted constructor must cause this assertion to fail; it is
                # never automatically relabeled a passed unary-layout test.
                session.error([command], 7)
                report["inherited_F64_view_constructor_refusals"] += 1
                continue
            (view_row,) = session.run([command])
            view = view_row["value"]
            vm = prod.meta(wire, session, view)
            require((vm["storage_id"], vm["version_id"]) ==
                    (before["storage_id"], before["version_id"]), "view must share backing")
            if (shape, stride, offset) in layouts:
                session.error([(3, OP, view)], 7)
                report["F32_unary_layout_refusals"] += 1
            else:
                reference = torch_tensor(torch, helper, width, (2, 3), values)
                reference = torch.as_strided(reference, shape, stride, offset).abs()
                (row,) = session.run([(3, OP, view)])
                result(a, prod, wire, decoder, helper, width, session, row["value"], reference, (before, vm))
                session.run([(41, row["value"])])
                report["F32_contiguous_alias_positives"] += 1
            require(prod.meta(wire, session, source) == before, "source metadata changed")
            require(prod.physical(session, decoder, source, before)[0] == original, "source bytes changed")
            session.run([(41, view)])
        if width == 32:
            (grad,) = session.run([helper.tensor(wire, (2,), values[:2], requires=1)])
            session.error([(3, OP, grad["value"])], 5)
            session.run([(41, grad["value"])])
            report["F32_unary_grad_refusals"] += 1
        else:
            session.error([helper.tensor(wire, (2,), values[:2], requires=1)], 5)
            report["inherited_F64_grad_constructor_refusals"] += 1
        session.error([(3, OP, source), (3, OP, 0)], 1)
        report["invalid_stale_dtype_or_prefix_controls"] += 1
        reference = torch_tensor(torch, helper, width, (2, 3), values)
        references = []
        for _ in range(3):
            reference = reference.abs()
            references.append(reference)
        records = session.run([(3, OP, source), (3, OP, wire.reference(1)), (3, OP, wire.reference(2))])
        previous = [before]
        for row, ref in zip(records, references, strict=True):
            meta, _ = result(a, prod, wire, decoder, helper, width, session, row["value"], ref, previous)
            previous.append(meta)
        require(prod.meta(wire, session, source) == before
                and prod.physical(session, decoder, source, before)[0] == original, "chain input unchanged")
        session.run([(41, source)])
        for row, ref in zip(records, references, strict=True):
            result(a, prod, wire, decoder, helper, width, session, row["value"], ref)
            session.run([(41, row["value"])])
        session.error([(3, OP, records[-1]["value"])], 1)
        report["invalid_stale_dtype_or_prefix_controls"] += 1
        report["local_reference_chains"] += 1
        report["local_reference_edges"] += 2
    for dtype, raw in ((1, b"\x00\x01"), (2, struct.pack("<2q", -1, 2)),
                       (3, struct.pack("<2H", 0x3C00, 0xBC00)), (5, struct.pack("<2H", 0x3F80, 0xBF80))):
        token = prod.create(wire, session, dtype, (2,), raw)
        session.error([(3, OP, token)], 7)
        session.run([(41, token)])
        report["invalid_stale_dtype_or_prefix_controls"] += 1
    require(report["invalid_stale_dtype_or_prefix_controls"] == 10, "control matrix count")
    report["terminal_live_counts"] = terminal(session, decoder)
    return report


def exhaustion(a, prod, wire, decoder, torch, helpers):
    rows = []
    for width, helper in helpers.items():
        directory = a.output / f"resource-f{width}"
        session = wire.Session(a.build / "heptatorch", directory=directory)
        words = (0xC0200000 if width == 32 else 0xC004000000000000,) * 16384
        reference = torch_tensor(torch, helper, width, (16384,), words).abs()
        source = session.run([helper.tensor(wire, (16384,), words)])[0]["value"]
        before_input = prod.meta(wire, session, source)
        command = wire.packet([(3, OP, source)])
        owner = session.owner()
        statm = Path(f"/proc/{session.pid}/statm").read_bytes()
        limits = Path(f"/proc/{session.pid}/limits").read_bytes()
        virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
        previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
        page = lambda size: (size + 4095) & ~4095
        limit = virtual + page(owner["length"] + 16) + page(5056 + 16) + 65536
        require(previous[1] == resource.RLIM_INFINITY or limit <= previous[1], "safe child limit")
        (directory / "before.statm").write_bytes(statm)
        (directory / "before.limits").write_bytes(limits)
        live, refused = [], None
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, previous[1]))
        require(resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, previous[1]), "actual applied limit")
        try:
            for attempt in range(32):
                before = session.owner()
                status, records = wire.parse(session.exchange(command))
                if status:
                    require(status == 3 and records == [] and session.owner() == before, "actual OOM rollback")
                    refused = {"attempt": attempt + 1, "status": status,
                               "owner_sha256": sha(before["bytes"]), "full_owner_rollback": True}
                    break
                require(len(records) == 1, "successful resource attempt")
                live.append(records[0]["value"])
            require(refused is not None, "an actual native allocation must fail")
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid, resource.RLIMIT_AS, previous)
                require(resource.prlimit(session.pid, resource.RLIMIT_AS) == previous, "actual restored limit")
        status, records = wire.parse(session.exchange(command))
        require(status == 0 and len(records) == 1, "identical request recovers after restore")
        live.append(records[0]["value"])
        previous_outputs = [before_input]
        for token in live:
            meta, expected = result(a, prod, wire, decoder, helper, width, session, token, reference, previous_outputs)
            previous_outputs.append(meta)
        require(prod.meta(wire, session, source) == before_input
                and prod.physical(session, decoder, source, before_input)[0] == helper.raw(words), "OOM input unchanged")
        for token in live:
            session.run([(41, token)])
        session.run([(41, source)])
        counts = terminal(session, decoder)
        rows.append({"width": width, "refusal": refused, "successful_outputs_checked": len(live),
                     "applied_soft_limit": limit, "prior_limit": previous, "restored_limit": previous,
                     "request_sha256": sha(command), "original_statm_sha256": sha(statm),
                     "original_limits_sha256": sha(limits), "output_sha256": sha(expected),
                     "identical_request_recovers_after_limit_restore": True, "terminal_live_counts": counts})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    require(not sys.flags.optimize, "assertions must be enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        modules = {path: load(a.repository / path, "abs_common_" + str(i), pin)
                   for i, (path, pin) in enumerate(PINS.items())}
        projector, original, prod, builder = [modules[path] for path in PINS]
        initial = bind_build(a, projector, builder)
        install_hash = sha(a.install_report.read_bytes())
        helpers = {}
        for width, (digest, _) in original.HELPERS.items():
            helper = original.load(a.repository / f"tools/current_runtime/opt_in_frac_f{width}/qualify.py",
                                   f"abs_common_f{width}", digest)
            helper.OPERATIONS = {OP: "abs"}
            helpers[width] = helper
        wire = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "abs_common_wire", prod.WIRE)
        prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        _, checks = prod.observe(a.repository, a.output, a.install_report, [])
        import torch
        data, expected = observe(a, torch, helpers)
        rows, counts = positives(a, wire, Memory, helpers, data, expected)
        guard_rows = controls(a, prod, wire, Memory, torch, helpers)
        resource_rows = exhaustion(a, prod, wire, Memory, torch, helpers)
        require(bind_build(a, projector, builder) == initial, "build/source/component custody changed")
        require(sha(a.install_report.read_bytes()) == install_hash, "pip report changed")
        transports = []
        for name in ("positive", "controls", "resource-f32", "resource-f64"):
            directory = a.output / name
            raw = (directory / "transport.json").read_bytes()
            receipt = json.loads(raw)
            require(receipt["executable_sha256"] == initial["native_sha256"]
                    and receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"], "actual session closure")
            transports.append({"session": name, "frames": receipt["frames"],
                               "receipt_sha256": sha(raw),
                               "requests_sha256": sha((directory / "requests.frames.bin").read_bytes()),
                               "responses_sha256": sha((directory / "responses.frames.bin").read_bytes())})
        report = {"schema": "heptatorch.abs-common-recovery-qualification.v1", "status": "SCOPED_PASS",
                  **initial, "qualifier_sha256": sha(Path(__file__).read_bytes()),
                  "install_report_sha256": install_hash, "oracle_checks": checks,
                  "torch": torch.__version__, "torch_git": torch.version.git_version,
                  "python": sys.version, "torch_cpu_capability": torch.backends.cpu.get_cpu_capability(),
                  "torch_threads": torch.get_num_threads(), "torch_config": torch.__config__.show(),
                  "cases": len(rows), "original_PR118_cases": 978, "new_recovery_coverage_cases": 10,
                  "per_width_cases": {str(w): sum(r["width"] == w for r in rows) for w in helpers},
                  "elements": sum(r["elements"] for r in rows), "rows": rows,
                  "native_executed": True, "pytorch_executed": True, "canonical_credit": False,
                  "full_dtype_or_autograd_contract_closed": False,
                  "old_unavailable_adapter_evidence_reused": False,
                  "physical_storage_compared": True, "fresh_storage_and_version": True,
                  "input_unchanged": True, "outputs_survive_input_release": True,
                  "positive_terminal_live_counts": counts, "controls": guard_rows,
                  "actual_resource_controls": resource_rows, "transports": transports,
                  "frames": sum(t["frames"] for t in transports)}
        save(a.output / "qualification.json", report)
        print(json.dumps({k: v for k, v in report.items() if k not in ("rows", "torch_config")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error_type": type(error).__name__,
             "error": str(error), "traceback": traceback.format_exc(), "qualified": False})
        raise


if __name__ == "__main__":
    main()
