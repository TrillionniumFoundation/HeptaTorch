"""Two literal initial F64 clone diagnostics, with no calculated gradient expectations."""
import hashlib
import json
import struct


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cases():
    return [
        dict(id="vector/generic-clone/held-explicit", target="clone", seed="held-explicit",
             opcode=18, memory_format=1,
             recipe=dict(shape=[2], strides=[1], offset=0,
                         physical_hex=struct.pack("<2d", 1.0, -2.0).hex()),
             actions=["backward0", "backward1", "clear", "backward2"]),
        dict(id="scalar/preserve-clone/implicit", target="clone", seed="implicit",
             opcode=143, memory_format=1,
             recipe=dict(shape=[], strides=[], offset=0,
                         physical_hex=struct.pack("<d", 1.0).hex()),
             actions=["backward0", "backward1", "clear", "backward2"]),
    ]
