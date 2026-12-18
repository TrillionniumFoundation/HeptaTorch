"""The thirteen unchanged finite recipes and their original public request order."""
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def load():
    value = json.loads((HERE / "fixtures.json").read_text("ascii"))
    assert value["schema"] == "heptatorch.current-f32-small-reduce.native-fixtures.v1"
    assert len(value["cases"]) == 13
    return value


def command_count(recipe):
    return 1 + int(bool(recipe.get("strided"))) + (1 if "refusal" in recipe else 8 + (5 if recipe["requires_grad"] and not recipe.get("strided") else 0))


def execute(run, item):
    """run transports original commands; it never evaluates a Tensor operation."""
    recipe = item["recipe"]
    wire = run.wire
    handles = {}
    rows = [run.observe("initialize", handles)]
    def call(label, words, status=0):
        replies = run.call([tuple(words)], label, status)
        return replies
    def mark(label, replies):
        row = run.observe(label, handles)
        row["replies"] = [dict(opcode=value["opcode"], value=value["value"],
                               payload_hex=value["payload"].hex()) for value in replies]
        rows.append(row)
        return row
    shape = recipe["shape"]
    raw = b"".join(struct.pack("<I", int(word, 0)) for word in recipe["words"])
    base = call("create", [1, len(shape), int(recipe["requires_grad"]), *shape,
                           *([0] * (4 - len(shape))), wire.Payload(raw, 4)])
    handles["base"] = handles["input"] = base[0]["value"]
    mark("create", base)
    if recipe.get("strided"):
        view = recipe["strided"]
        data = struct.pack("<10Q", 1, view["count"], 0, 0, 0, view["stride"], 0, 0, 0, view["offset"])
        answer = call("strided-view", [view["opcode"], handles["base"], wire.Payload(data), 80])
        handles["input"] = answer[0]["value"]
        mark("strided-view", answer)
    if "refusal" in recipe:
        words = [handles["input"] if word == "$input" else word for word in recipe["refusal"]]
        mark("refused", call("refused", words, recipe["expected_status"]))
    else:
        axis = recipe.get("axis", 0)
        reductions = [
            ("sum", [4, 7, handles["input"]], "read-sum"),
            ("mean", [4, 8, handles["input"]], "read-mean"),
            ("axis-sum", [20, 18, handles["input"], axis, 0], "read-axis-sum"),
            ("axis-mean-keep", [20, 19, handles["input"], -1 if axis == 0 else axis, 1], "read-axis-mean")]
        for label, words, read_label in reductions:
            reply = call(label, words)
            handles[label] = reply[0]["value"]
            mark(label, reply)
            reading = call(read_label, [10, handles[label]])
            observed = mark(read_label, reading)
            tensor = observed["tensors"][label]
            assert reading[0]["value"] == tensor["numel"]
            assert reading[0]["payload"].hex() == tensor["logical_bytes_hex"]
        if recipe["requires_grad"] and not recipe.get("strided"):
            mark("backward-mean", call("backward-mean", [7, handles["mean"]]))
            reading = call("read-mean-gradient", [11, handles["base"]])
            mark("read-mean-gradient", reading)
            assert reading[0]["value"] == len(recipe["words"]) and len(reading[0]["payload"]) == 4 * len(recipe["words"])
            mark("zero-gradient", call("zero-gradient", [8, handles["base"]]))
            mark("backward-axis-sum", call("backward-axis-sum", [7, handles["axis-sum"]]))
            reading = call("read-axis-sum-gradient", [11, handles["base"]])
            mark("read-axis-sum-gradient", reading)
            assert reading[0]["value"] == len(recipe["words"]) and len(reading[0]["payload"]) == 4 * len(recipe["words"])
    assert len(rows) == command_count(recipe) + 1
    return dict(name=recipe["name"], recipe=recipe, selected=item["selected"], observations=rows,
                public_frames=len(rows), nonempty_public_frames=len(rows) - 1,
                rollback_frames=int("refusal" in recipe),
                observer_scope="whole actual Owner bytes; full public Tensor layout; public gradient payloads")
