"""Retain all450 old inputs and append354 mixed LogSigmoid graph inputs."""
import hashlib
import importlib.util
import itertools
from pathlib import Path
import struct

PARENT_SHA256 = "5211c024026d9940a52169d2291a96f0f8ffbc482ab94b01afd4a3aaea6ac81d"
path = Path(__file__).resolve().parent.parent / "integrated_activation_f32/composition_cases.py"
raw = path.read_bytes()
if hashlib.sha256(raw).hexdigest() != PARENT_SHA256:
    raise ValueError("complete original450 composition generator")
module_spec = importlib.util.spec_from_file_location("composition1036_original450", path)
parent = importlib.util.module_from_spec(module_spec)
exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parent.__dict__)
ORIGINAL_CHAINS = parent.ORIGINAL_CHAINS
GEOMETRIES = parent.GEOMETRIES
VALUES = parent.VALUES
NAMES = parent.NAMES + ("logsigmoid",)
NEW_NAMES = parent.NEW_NAMES + ("logsigmoid",)
ADDITIONAL_CHAINS = tuple(row for row in itertools.product(NAMES, repeat=2) if "logsigmoid" in row) + tuple(
    row for row in itertools.permutations(NEW_NAMES, 3) if "logsigmoid" in row
) + tuple(itertools.permutations(NEW_NAMES, 4))
CHAINS = parent.CHAINS + ADDITIONAL_CHAINS


def cases():
    original = parent.cases()
    result = list(original)
    for label, shape, strides, offset, span in GEOMETRIES:
        for ordinal, chain in enumerate(ADDITIONAL_CHAINS):
            data = struct.pack("<" + "f" * span,
                *(VALUES[(element + ordinal) % len(VALUES)] for element in range(span)))
            result.append(dict(index=len(result), geometry=label, shape=list(shape),
                input_strides=list(strides), input_offset=offset, span=span, chain=list(chain),
                root_hex=data.hex(), original_exact_case=False, requires_grad=True))
    assert len(ADDITIONAL_CHAINS) == 59 and len(set(CHAINS)) == len(CHAINS) == 134
    assert len(result) == 804 and result[:450] == original
    assert sum(row["original_exact_case"] for row in result) == 180
    assert all("logsigmoid" in row["chain"] for row in result[450:])
    return result
