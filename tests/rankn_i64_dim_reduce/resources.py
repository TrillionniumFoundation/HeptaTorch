#!/usr/bin/env python3
"""Actual bounded native allocation failure and post-failure recovery for 151."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    qualified = module(HERE / "qualify.py", "dim_resource_qualification_support")
    need, sha = qualified.need, qualified.sha
    rows, reference = qualified.bind_reference(args.reference)
    sample = next(row for row in rows if row["input"]["id"] == "r05-gapped-wrap")
    args.binary = args.binary.resolve()
    identity = dict(build=qualified.binder.bind_build(args.build_report.resolve(), args.binary),
                    reference=reference, qualification_source_sha256=sha((HERE / "qualify.py").read_bytes()),
                    resource_source_sha256=sha(Path(__file__).read_bytes()))
    wire = qualified.module(qualified.REPO / "tests/differentiable_view_native_review/protocol.py", "dim_resource_wire")
    observe = qualified.module(qualified.REPO / "tests/rankn_tensor/observer.py", "dim_resource_observer")
    bounded_wire = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload,
        reference=wire.reference, Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=56 << 20))
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    run = qualified.support.Run(bounded_wire, observe, args.binary, args.output / "native")
    failures = []
    try:
        for rank in (3, 64):
            shape = [1, 4096, 4096] + [1] * (rank - 3)
            row = dict(dtype=2, width=8, shape=shape, strides=[0] * rank, offset=0,
                       storage_elements=1, physical_hex=(1).to_bytes(8, "little").hex())
            handle = run.call([run.create(row)], label=f"rank-{rank}-tiny-broadcast-storage")[0]["value"]
            # Read RLIMIT_AS only after a native response: the child has now
            # completed its pre-exec setup and executed the actual ELF.
            limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
            (run.path / f"rank-{rank}-child-limits.txt").write_bytes(limits)
            limit_line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
            need(limit_line.split()[-3:-1] == [str(56 << 20)] * 2, "observed child hard and soft address-space limit")
            before = run.owner(f"rank-{rank}-input-before", True)
            witness = qualified.support.input_witness(observe.Memory(before["bytes"]), handle)
            for action in range(1, 5):
                for keepdim in (0, 1):
                    label = f"rank-{rank}-action-{action}-keep-{keepdim}-actual-allocation-refusal"
                    run.call([(151, 1, action, handle, 0, keepdim)], label=label, error=3)
                    failures.append(dict(rank=rank, action=action, keepdim=keepdim, status=3,
                                         required_output_bytes=134217728, label=label))
            after = run.owner(f"rank-{rank}-input-after", True)
            need(witness == qualified.support.input_witness(observe.Memory(after["bytes"]), handle), "input survives actual failed allocation")
            run.call([(147, 1, 5, handle)], label=f"rank-{rank}-release-input")
            state = observe.Memory(run.owner(f"rank-{rank}-released", True)["bytes"])
            need(state.live_tensor_count() == 0 and not state.geometry_holds(), "temporary and input geometry reclaimed")
        recovery = qualified.numerical_case(run, sample)
        run.finish()
        need(run.session.exit_code == 0, "native process terminated successfully after OOM recovery")
        report = dict(status="PASS_RANKN_I64_DIM_REDUCE_ACTUAL_OOM_RECOVERY", identity=identity,
                      address_limit_bytes=56 << 20, refused_output_bytes=134217728,
                      actual_allocation_refusals=len(failures), failures=failures, recovery=recovery,
                      frames=run.session.frames, rollback_bytes=run.rollback_bytes,
                      owner_records=len(run.owners), native_process_exit_code=run.session.exit_code,
                      native_executed=True, full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        code = run.failure()
        (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL_NATIVE_DIM_RESOURCE", identity=identity,
            actual_child_exit=code, traceback=traceback.format_exc()), indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
