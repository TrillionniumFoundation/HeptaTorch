#!/usr/bin/env python3
"""Execute actual rank64 Bool-allocation failures and post-failure recovery."""
import argparse
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

qualify = load(HERE / "qualify.py", "comparison_resource_qualification")
inputs, need, sha = qualify.inputs, qualify.need, qualify.sha
create_pair, operation_commands, output_records = qualify.create_pair, qualify.operation_commands, qualify.output_records

def resource_case(run, sample):
    # Each source has only four physical bytes. Their legal broadcast result
    # has 16,777,216 Bool elements (16 MiB), exhausting this child's actual
    # 24 MiB RLIMIT_AS with the runtime mapping and transaction buffers. This does not assume that the Owner's slot table is fixed.
    template = dict(dtype=7, width=4, offset=0, storage_elements=1, strides=[0]*64,
                    physical_hex=(1).to_bytes(4, "little").hex())
    left, right = dict(template, shape=[1]*62+[4096, 1]), dict(template, shape=[1]*62+[1, 4096])
    records = run.call([run.create(left), run.create(right)], label="resource-operands")
    # The first native response proves the forked child has applied its limit
    # and executed the ELF; an immediate post-fork read can observe the parent
    # limits before the child's pre-exec setup has run.
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(24 << 20)]*2, "observed native child soft/hard RLIMIT_AS")
    (run.path / "child-maps.txt").write_bytes(Path(f"/proc/{run.session.pid}/maps").read_bytes())
    (run.path / "child-status.txt").write_bytes(Path(f"/proc/{run.session.pid}/status").read_bytes())
    handles = [record["value"] for record in records]
    before = run.owner("resource-live-inputs", True)
    need(run.observe.Memory(before["bytes"]).live_tensor_count() == 2, "two actual tiny broadcast inputs")
    for action in inputs.ACTIONS:
        run.call([(153, 1, action, *handles)], label=f"resource-failure-action-{action}", error=3)
    run.call([(147, 1, 5, handle) for handle in handles], label="resource-release-all")
    final = run.observe.Memory(run.owner("resource-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no failed allocation ownership leak")
    handles, _ = create_pair(run, sample, "resource-recovery")
    records = run.call(operation_commands(run, handles, sample["results"]), label="resource-recovery-operations")
    outputs = output_records(run, records, sample["results"], "resource-recovery")
    run.call([(147, 1, 5, h) for h in handles+[o["handle"] for o in outputs]], label="resource-recovery-release")
    recovered = run.observe.Memory(run.owner("resource-recovered", True)["bytes"])
    need(recovered.live_tensor_count() == 0 and not recovered.geometry_holds(), "small operations and cleanup recover after real allocation failure")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows, reference = qualify.bind_reference(args.reference)
    binding = load(HERE / "build_binding.py", "comparison_resource_build").bind_build(args.build_report, args.binary)
    for path, digest in qualify.PINS.items():
        need(sha((HERE.parents[1]/path).read_bytes()) == digest, (path, "unchanged native observer"))
    wire = load(HERE.parent / "differentiable_view_native_review/protocol.py", "comparison_resource_wire")
    observe = load(HERE.parent / "rankn_int32_logical_v1/observer.py", "comparison_resource_observer")
    limited = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload,
        reference=wire.reference, Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
    args.output.mkdir(parents=True, exist_ok=False)
    run = qualify.Run(limited, observe, args.binary, args.output / "native")
    try:
        sample = next(r for r in rows if r["input"]["id"] == "r64-permuted-wrap")
        resource_case(run, sample)
        run.finish()
        need(sha(args.binary.read_bytes()) == binding["native_sha256"], "executed image unchanged")
        report = dict(schema="heptatorch.rankn-int32-compare.resource-native.v1",
            status="PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY", native_executed_here=True,
            torch_executed_here=False, source_and_build=binding, reference=reference,
            rank=64, output_elements=4096*4096, output_payload_bytes=4096*4096,
            actual_address_limit_bytes=24 << 20, failed_actions=list(range(1,7)),
            recovery_case=sample["input"]["id"], recovery_successes=6,
            frames=run.session.frames, exit_code=run.session.exit_code,
            rollback_bytes=run.rollback_bytes, owner_records=len(run.owners),
            recorder_sha256=sha(Path(__file__).read_bytes()), full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
        print(json.dumps(report,sort_keys=True))
    except BaseException:
        run.failure()
        raise

if __name__ == "__main__":
    main()
