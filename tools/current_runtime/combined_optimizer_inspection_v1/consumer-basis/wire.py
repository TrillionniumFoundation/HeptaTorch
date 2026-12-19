"""Complete original ordinary packet definitions; no Owner transport is imported."""
import struct
MIB=1<<20
class Payload:
    def __init__(self, data, alignment=8):
        self.data = bytes(data); self.alignment = alignment


def packet(commands):
    end = 32 + 64 * len(commands)
    data = bytearray(); records = bytearray()
    for command in commands:
        assert 1 <= len(command) <= 8
        words = []
        for word in command:
            if isinstance(word, Payload):
                while (end + len(data)) % word.alignment: data.append(0)
                words.append(end + len(data)); data.extend(word.data)
            else:
                words.append(int(word) & ((1 << 64) - 1))
        records.extend(struct.pack('<8Q', *words, *([0] * (8 - len(words)))))
    body = b'HTORCH03' + struct.pack('<3Q', len(commands), end + len(data), 0) + records + data
    assert len(body) <= MIB
    return bytes(body)


def parse(raw):
    assert len(raw) >= 32
    magic, version, count, status = struct.unpack_from('<8s3Q', raw)
    assert magic == b'HTORSP03' and version == 3
    if status:
        assert count == 0 and len(raw) == 32
        return status, []
    result = []; at = 32
    for _ in range(count):
        assert at + 32 <= len(raw)
        opcode, error, value, size = struct.unpack_from('<4Q', raw, at); at += 32
        assert error == 0 and at + size <= len(raw)
        result.append({'opcode': opcode, 'value': value, 'payload': raw[at:at + size]})
        at += size
    assert at == len(raw)
    return 0, result

