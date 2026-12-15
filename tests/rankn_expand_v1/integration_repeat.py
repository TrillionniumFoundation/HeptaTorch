#!/usr/bin/env python3
"""Native expand225 aliases consumed by repeat226 after public root release."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("expand_repeat_support", HERE / "run.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def check(run, handle, expected, label):
    replies = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label + ":query")
    memory = run.memory(label + ":owner")
    tensor = memory.tensor(handle)
    for key, value in expected.items():
        s.need(tensor[key] == value, (label, key, tensor[key], value))
    s.need(not tensor["is_view"] and not tensor["requires_grad"]
           and tensor["base_handle"] == 0, "copy owns independent root")
    words = (1, tensor["dtype"], tensor["rank"], tensor["numel"], 0, tensor["numel"],
             tensor["storage"], tensor["version_handle"], 0, 0, 0, 0,
             tensor["geometry_hold"], tensor["geometry_bytes"],
             *tensor["shape"], *tensor["strides"])
    s.need(s.query_words(replies[0]) == words and replies[0]["value"] == replies[1]["value"] == handle
           and replies[1]["payload"].hex() == expected["logical_hex"], "complete public metadata and bytes")
    return memory, tensor


def execute(run, dtype, rank, action):
    label = f"d{dtype}:r{rank}:a{action}"
    row = s.fixed.source(dtype, [1, 3], [13, 2], 1, 6)
    root = run.call([s.create(row)], label + ":create")[0]["value"]
    shape = [1] * (rank - 2) + [2, 3]
    view = run.call([s.expand(root, shape)], label + ":expand")[0]["value"]
    run.call([(147, 1, 5, root)], label + ":release-public-root")
    before = run.memory(label + ":retained-root")
    before.population([root, view], [view])
    source = before.tensor(view)
    s.need(source["is_view"] and source["base_handle"] == root and source["shape"] == shape
           and source["strides"] == [0] * (rank - 1) + [2] and source["offset"] == 1,
           "actual zero-stride alias retains original root")
    witness = s.observer.source_witness(before, view)
    factors = [1] * (rank - 2) + [2, 2] if action == 1 else [2, 2]
    payload = struct.pack("<" + "q" * len(factors), *factors)
    output = run.call([(226, 1, action, view, s.wire.Payload(payload), len(factors), 0, 0)],
                      label + ":copy")[0]["value"]
    width = s.fixed.WIDTH[dtype]
    raw = bytes.fromhex(row["physical_hex"])
    copied = b"".join(raw[i * width:(i + 1) * width] for i in (1, 3, 5)) * 8
    expected = dict(dtype=dtype, shape=[1] * (rank - 2) + [4, 6],
                    strides=[24] * (rank - 2) + [6, 1], offset=0, numel=24, width=width,
                    storage_bytes=24 * width, version=0, physical_hex=copied.hex(), logical_hex=copied.hex())
    memory, result = check(run, output, expected, label + ":copied")
    memory.population([root, view, output], [view, output])
    s.need(s.observer.source_witness(memory, view) == witness, "entire retained input unchanged")
    s.need(result["storage"] != source["storage"] and result["version_handle"] != source["version_handle"],
           "independent Storage and Version")
    output_witness = s.observer.source_witness(memory, output)
    run.call([(204, 1, 2, view, 2, 9, 0, 0)], label + ":mutate-alias")
    changed = run.memory(label + ":mutated")
    s.need(changed.tensor(view)["version"] == source["version"] + 1
           and s.observer.source_witness(changed, output) == output_witness,
           "source mutation leaves entire output unchanged")
    run.call([(147, 1, 5, view)], label + ":release-last-alias")
    survived, _ = check(run, output, expected, label + ":survived")
    survived.population([output], [output])
    run.call([(147, 1, 5, output)], label + ":release-output")
    run.memory(label + ":reclaimed").population([], [])
    return dict(dtype=dtype, rank=rank, action=action, status="PASS",
                copy_survives_source_mutation_and_release=True, all_owners_reclaimed=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    binary = args.runtime.resolve(strict=True)
    binary_sha = s.sha(binary.read_bytes())
    sources = {str(path.relative_to(s.ROOT)): s.sha(path.read_bytes()) for path in (
        Path(__file__).resolve(), HERE / "run.py", HERE / "fixed_cases.py",
        s.ROOT / "tests/differentiable_view_native_review/protocol.py",
        s.ROOT / "tests/rankn_views/observer.py")}
    run = s.Runner(binary, args.output)
    completed = []
    try:
        for dtype in s.fixed.WIDTH:
            for rank in (2, 5, 64):
                for action in (1, 2):
                    completed.append(execute(run, dtype, rank, action))
        run.finish()
        s.need(s.sha(binary.read_bytes()) == binary_sha, "selected executable unchanged")
        s.need(all(s.sha((s.ROOT / path).read_bytes()) == digest for path, digest in sources.items()),
               "complete test source unchanged")
        report = dict(schema="heptatorch.expand-repeat.integration.v1",
                      status="PASS_NATIVE_EXPAND_REPEAT_INTEGRATION", cases=completed,
                      native_sha256=binary_sha, source_sha256=sources, frames=run.calls,
                      owner_observations=run.owners, native_executed=True, torch_executed=False,
                      whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
                      exit_code=run.session.exit_code, stdout_EOF=True, stderr_EOF=True)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(dict(status=report["status"], cases=len(completed), frames=run.calls,
                              owner_observations=run.owners)))
    except BaseException:
        run.session.close_input()
        run.frames.close()
        run.witnesses.close()
        (args.output / "failure.json").write_text(json.dumps(dict(
            cases_completed=len(completed), traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
