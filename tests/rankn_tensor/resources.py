#!/usr/bin/env python3
"""Exercise real RLIMIT_AS allocation failure and reuse with rank-64 Tensors."""
import argparse
import importlib.util
import json
from pathlib import Path
import resource
import sys
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rankn_native_qualification_support", HERE/"qualify.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


def create_until_full(test, sample, phase):
    source = test.one(test.create_command(sample["input"]), label=phase+"-source")["value"]
    if phase == "initial":
        # The first reply proves the forked child has applied its limits and
        # executed the native image. Sampling immediately after fork can race
        # with the child's setrlimit and capture the parent's inherited limit.
        limits = resource.prlimit(test.session.pid, resource.RLIMIT_AS)
        q.need(limits == (56 << 20, 56 << 20), "native child has the actual fixed address-space limit")
        (test.directory.parent/"child-limits.txt").write_bytes(
            Path(f"/proc/{test.session.pid}/limits").read_bytes())
        (test.directory.parent/"limit-observation.json").write_text(json.dumps(dict(
            observed_after_native_response=True, frame=test.session.frames,
            address_limit_soft=limits[0], address_limit_hard=limits[1]),
            indent=2, sort_keys=True)+"\n")
    alias_input = q.inputs.alias_recipe(sample["input"])
    alias = test.one(test.alias_command(source, alias_input), label=phase+"-alias")["value"]
    fillers = []
    baseline = q.observe.Memory(test.owner(phase+"-baseline")["bytes"])
    # The same rank-64 logical tensor retains a larger backing Storage. Its
    # untouched tail consumes real arena space without a large logical result.
    initial_data = bytes.fromhex(sample["input"]["physical_hex"])
    filler_input = dict(sample["input"], storage_elements=65536,
                        physical_hex=(initial_data+bytes(262144-len(initial_data))).hex())
    for ordinal in range(80):
        label = f"{phase}-filler-{ordinal}"
        before = test.owner(label+"-before")
        request = test.wire.packet([test.create_command(filler_input)])
        response = test.session.exchange(request)
        status, rows = test.wire.parse(response)
        q.need(status in (0, 3), (label, "only success or actual Owner exhaustion", status))
        test.frame_checks.append(dict(frame=test.session.frames, label=label,
                                      request_sha256=q.sha(request), response_sha256=q.sha(response),
                                      expected_status=status, commands=1))
        if status == 3:
            after = test.owner(label+"-after")
            q.need(not rows and before == after, "real allocation refusal restores full Owner mapping and bytes")
            test.rollback_bytes += before["length"]
            break
        q.need(len(rows) == 1 and rows[0]["opcode"] == 147 and not rows[0]["payload"],
               "filler request returns one real Tensor handle")
        fillers.append(rows[0]["value"])
    else:
        raise AssertionError("real 56 MiB address-space limit did not refuse bounded filler allocation")
    q.need(fillers, "actual live allocations precede real allocation refusal")
    source_state = test.check_tensor(source, sample["source"], phase+"-source-after-oom")
    last_state = test.check_tensor(alias, sample["alias"], phase+"-alias-after-oom")
    q.need(source_state["storage"] == last_state["storage"]
           and source_state["storage_references"] == 2,
           "live detached alias is a real strong data Storage owner")
    memory = q.observe.Memory(test.owner(phase+"-peak")["bytes"])
    q.need(memory.live_tensor_count() == len(fillers)+2
           and len(memory.geometry_holds()) == len(fillers)+2,
           "each live extended Tensor retains exactly one geometry owner at exhaustion")
    filler = memory.tensor(fillers[-1])
    q.need(filler["physical_hex"] == filler_input["physical_hex"]
           and filler["logical_hex"] == sample["source"]["logical_hex"],
           "large actual backing Storage preserves every input byte and logical addresses")
    handles = [source, alias, *fillers]
    test.release(source, phase+"-release-source")
    test.check_tensor(alias, sample["alias"], phase+"-survive-source")
    # Free interior geometry allocations before the last alias. This exercises
    # independent geometry ownership and coalescing across non-LIFO release.
    for handle in fillers[::2]+fillers[1::2]:
        test.release(handle, phase+"-release-filler")
    test.release(alias, phase+"-release-last-alias")
    released = q.observe.Memory(test.owner(phase+"-all-released")["bytes"])
    q.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
           "all failed and committed geometry allocations are reclaimed")
    return dict(handles=handles, tensor_count=len(handles), initial_slots=baseline.slots,
                peak_slots=memory.slots, peak_pool_bytes=memory.pool, storage=source_state["storage"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    ap.add_argument("--build-report", type=Path, required=True)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    q.need(not sys.flags.optimize, "unoptimized assertions")
    args.output.mkdir(parents=True, exist_ok=False)
    build = q.bind_build(args.build_report.resolve(), args.binary.resolve())
    raw = (args.reference/"observations.jsonl").read_bytes()
    reference_report = json.loads((args.reference/"report.json").read_text())
    q.need(q.sha(raw) == reference_report["observations_sha256"]
           and reference_report["sources"]["cases.py"] == q.sha((HERE/"cases.py").read_bytes()),
           "actual independent reference and exact recipes")
    records = [json.loads(line) for line in raw.splitlines()]
    sample = next(row for row in records if row["input"]["id"] == "d0-r64-dense")
    wire = q.module(args.repository/"tests/retained_nonleaf_review/protocol.py", "rankn_resource_transport")
    limited_wire = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload,
                                  Session=lambda binary, directory: wire.Session(binary, directory=directory,
                                                                                address_limit=56 << 20))
    test = q.Test(limited_wire, args.binary.resolve(), args.output/"transactions")
    identity = dict(build=build, reference_sha256=q.sha(raw),
                    sources={name:q.sha((HERE/name).read_bytes()) for name in
                             ("resources.py", "qualify.py", "observer.py", "cases.py")})
    started = time.monotonic()
    try:
        first = create_until_full(test, sample, "initial")
        second = create_until_full(test, sample, "recovered")
        q.need(first["tensor_count"] == second["tensor_count"],
               "full committed capacity recovers after actual allocation failure and non-LIFO release")
        q.need(not set(first["handles"]) & set(second["handles"]),
               "reused Tensor slots receive fresh generations")
        fresh = test.one(test.create_command(sample["input"]), label="fresh-after-two-exhaustions")["value"]
        for handle in first["handles"]+second["handles"]:
            test.one((147, 1, 2, handle), error=1, label="reclaimed-generation-never-resurrects")
        test.check_tensor(fresh, sample["source"], "fresh-after-stale-refusals")
        test.release(fresh, "last-release")
        test.finish()
        q.need(q.sha(args.binary.read_bytes()) == build["native_sha256"], "image unchanged")
        report = dict(status="PASS_RANKN_ACTUAL_OWNER_EXHAUSTION_AND_RECOVERY", identity=identity,
                      phases=[first,second], real_oom_refusals=2,
                      stale_handle_refusals=len(first["handles"])+len(second["handles"]),
                      frames=test.session.frames, owner_observations=len(test.owners),
                      rollback_bytes=test.rollback_bytes, readonly_bytes=test.readonly_bytes,
                      child_exit_code=test.session.exit_code, native_executed=True,
                      address_limit_bytes=56 << 20,
                      elapsed_seconds=time.monotonic()-started, full_pytorch_rewrite_complete=False)
        (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
        print(json.dumps(report,sort_keys=True))
    except BaseException:
        exit_code = test.failure()
        (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_RANKN_RESOURCE_CONTROLS",
                identity=identity,child_exit_code=exit_code,traceback=traceback.format_exc()),indent=2)+"\n")
        raise


if __name__ == "__main__":
    main()
