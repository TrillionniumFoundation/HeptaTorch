"""Unchanged independent layout/zero-bit predicates from the completed earlier archive audit."""
import itertools,math
from REPLAY975 import need,pin
DTYPES = {"torch.float16": (2, "float"), "torch.bfloat16": (2, "float"),
          "torch.float32": (4, "float"), "torch.float64": (8, "float"),
          "torch.complex64": (8, "complex"), "torch.complex128": (16, "complex"),
          "torch.bool": (1, "integer"), "torch.uint8": (1, "integer"),
          "torch.int8": (1, "integer"), "torch.int16": (2, "integer"),
          "torch.int32": (4, "integer"), "torch.int64": (8, "integer")}

def snapshot(raw):
    need(type(raw) is dict and raw["dtype"] in DTYPES, "known fixed snapshot dtype")
    width, kind = DTYPES[raw["dtype"]]
    shape, strides = raw["shape"], raw["strides"]
    need(type(shape) is list and len(shape) == len(strides)
         and all(type(x) is int and x >= 0 for x in shape)
         and all(type(x) is int for x in strides)
         and type(raw["offset"]) is int and raw["width"] == width,
         "complete snapshot geometry")
    physical, logical = bytes.fromhex(raw["physical_hex"]), bytes.fromhex(raw["logical_hex"])
    count = math.prod(shape)
    need(count == raw["numel"] and len(logical) == count * width
         and len(physical) == raw["storage_bytes"], "complete physical and logical storage")
    reconstructed = bytearray()
    for indices in itertools.product(*(range(x) for x in shape)):
        offset = (raw["offset"] + sum(i * s for i, s in zip(indices, strides))) * width
        need(0 <= offset <= len(physical) - width, "every nonempty logical address is in storage")
        reconstructed.extend(physical[offset:offset + width])
    need(bytes(reconstructed) == logical, "all shape/stride/offset logical bytes independently reconstructed")
    return logical, width, kind

def is_zero(word, kind):
    if kind == "integer":
        return int.from_bytes(word, "little") == 0
    if kind == "complex":
        half = len(word) // 2
        return is_zero(word[:half], "float") and is_zero(word[half:], "float")
    mask = (1 << (8 * len(word) - 1)) - 1
    return (int.from_bytes(word, "little") & mask) == 0

def numeric_check(samples, observations):
    rows, total = [], 0
    for sample in samples:
        actual = observations[sample["id"]]
        sources = [snapshot(x) for x in actual["sources"]]
        source, width, kind = sources[0]
        expected = bytes(int(is_zero(source[i:i + width], kind))
                         for i in range(0, len(source), width))
        need(len(actual["results"]) == 1 and actual["calls"] == 1,
             "one exact original logical-not call per case")
        result = actual["results"][0]
        output, out_width, out_kind = snapshot(result["snapshot"])
        need(result["operation"] == "logical_not" and result["status"] == "success"
             and result["native_status"] == 0 and result["snapshot"]["dtype"] == "torch.bool"
             and result["snapshot"]["shape"] == actual["sources"][0]["shape"]
             and out_width == 1 and out_kind == "integer" and output == expected,
             "every observed Bool equals independent bit-level zero classification")
        total += len(output)
        rows.append({"id": sample["id"], "dtype": actual["sources"][0]["dtype"],
                     "logical_values": len(output), "input": pin(source), "output": pin(output),
                     "complete_physical_layout_reconstructed": True})
    return {"cases": len(rows), "logical_values": total, "rows": rows}

