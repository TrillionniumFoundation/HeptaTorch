"""Protocol60018 driver, exact physical Tensor checks and independent output ownership."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("to_copy_original_physical_predicates", HERE.parent / "rankn_join/run_recovered.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
s, wire, observe, Run, create = d.s, d.wire, d.observe, d.Run, d.create


def command(run, handle, target=0, memory_format=0):
    return (60018, 1, 1, handle, target, memory_format, 0, 0)


def execute(run, sample):
    row, label = sample["input"], sample["input"]["id"]
    records = run.call([create(run, row["tensors"][0]), (147, 1, 2, run.wire.reference(1)),
                        (147, 1, 3, run.wire.reference(1))], label=label + "-create")
    handle = records[0]["value"]
    q = s.metadata(records[1], records[2], handle, sample["tensors"][0])
    before = run.observe.Memory(run.owner(label + "-before", True)["bytes"])
    original = s.tensor(before, handle, sample["tensors"][0], q)
    witness = s.witness(before, handle)
    s.need(sample["status"] == "success", "complete conversion matrix expects actual successful conversions")
    value, query, read = run.call([command(run, handle, row["target"], row["memory_format"]),
        (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + "-to-copy")
    s.need(value["opcode"] == 60018 and not value["payload"], "new copy Tensor identity")
    output = value["value"]
    q = s.metadata(query, read, output, sample["result"])
    after = run.observe.Memory(run.owner(label + "-after", True)["bytes"])
    s.need(witness == s.witness(after, handle), "complete source-owned bytes unchanged")
    actual = s.tensor(after, output, sample["result"], q)
    for field in ("token", "storage", "version_handle"):
        s.need(actual[field] != original[field], "copy=True fresh output " + field)
    run.call([(147, 1, 5, handle), (147, 1, 5, output)], label=label + "-release")
    s.empty(run.observe.Memory(run.owner(label + "-released", True)["bytes"]))
    return dict(id=label, input_handle=handle, output_handle=output, elements=sample["result"]["numel"],
                complete_physical_archive=True, end_frame=run.session.frames, status="PASS")
