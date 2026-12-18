"""Four literal F64 factory/lifetime cases. No expected gradient arithmetic."""
import hashlib
import json
import struct

SCHEMA = "heptatorch.common2699.f64-factory-successor.input-lock.v1"
DTYPES = {4: "float64"}
ACTIONS = ("backward0", "backward1", "clear-first", "backward2", "release-lifetime")
SEEDS = ((0x3ff0000000000000, 0xc000000000000000),
         (0x4008000000000000, 0xc010000000000000),
         (0xbff0000000000000, 0x4014000000000000))

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def recipe(words):
    return dict(dtype=4, shape=[2], strides=[1], offset=0, numel=2,
                physical_hex=struct.pack("<2Q", *words).hex())

def snapshot(value):
    return dict(dtype="torch.float64", width=8, shape=[2], strides=[1], offset=0,
                numel=2, storage_bytes=16, physical_hex=value["physical_hex"],
                logical_hex=value["physical_hex"], version=0, is_view=False)

def cases():
    result = []
    for name, words in (("one-negative-zero", (0x3ff0000000000000, 0x8000000000000000)),
                        ("positive-negative-zero", (0, 0x8000000000000000))):
        for lifetime in ("held-after-leaf", "private-gradient-republish"):
            result.append(dict(id=name + "/" + lifetime, packet=name, lifetime=lifetime,
                input=recipe(words), seeds=[recipe(x) for x in SEEDS], actions=list(ACTIONS),
                actual_gradient_expectations_embedded=False))
    return result

def factory(sample, requires=True, suffix=None):
    raw = bytes.fromhex(sample["input"]["physical_hex"])
    count = 1 + int(suffix is not None)
    end = 32 + count * 64
    command = struct.pack("<8Q", 97, 4, end, 0, 0, 0, 0, 0)
    if suffix is not None:
        if len(suffix) != 8:
            raise ValueError("complete eight-word suffix")
        command += struct.pack("<8Q", *suffix)
    config = struct.pack("<8Q", 1, int(requires), 2, 0, 0, 0, end + 64, len(raw))
    return b"HTORCH03" + struct.pack("<3Q", count, end + 64 + len(raw), 0) + command + config + raw

def ad_factory(sample, requires=True, suffix=None):
    """Explicit F64 AD route, retaining every byte of the original payload."""
    packet = factory(sample, requires, suffix)
    if int(requires) != 1:
        return packet
    return packet[:32] + struct.pack("<Q", 60029) + packet[40:]
