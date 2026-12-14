"""The three unchanged dense-two opcode19 requests in the old dtype gates."""
import hashlib
import json
import struct

CONTROLS = {
    "f64": "16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8",
    "half": "5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b",
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cases():
    rows = []
    for dtype, name, width, words, label, group in (
        (4, "float64", 8, [0x3ff0000000000000, 0x8000000000000000], "unsupported-F64-detach", "f64"),
        (5, "float16", 2, [0x3c00, 0x8000], "unsupported-half5-detach", "half"),
        (6, "bfloat16", 2, [0x3f80, 0x8000], "unsupported-half6-detach", "half"),
    ):
        raw = b"".join(word.to_bytes(width, "little") for word in words)
        rows.append(dict(label=label, group=group, original_controls_sha256=CONTROLS[group],
                         dtype=dtype, dtype_name=name, width=width, shape=[2], strides=[1],
                         offset=0, storage_elements=2, physical_hex=raw.hex(),
                         original_opcode=19, original_expected_status=7,
                         companion_alias_fill=0.75, companion_root_fill=-0.5))
    return rows
