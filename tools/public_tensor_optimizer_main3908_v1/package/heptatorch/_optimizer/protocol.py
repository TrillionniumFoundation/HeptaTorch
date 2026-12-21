"""Bounded optimizer packets for the original HIA Owner session.

Only encoding is performed here. No tensor, moment, parameter, or bias-correction
arithmetic is implemented in Python. HTOPT067 remains an explicit route.
"""
import operator
import struct

MIB = 1 << 20
MAX_COMMANDS = (MIB - 32) // 64
MASK64 = (1 << 64) - 1


class Payload:
    __slots__ = ("data", "alignment")

    def __init__(self, data, alignment=8):
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("optimizer payload must be bytes-like")
        if type(alignment) is not int or alignment not in (1, 2, 4, 8):
            raise ValueError("optimizer payload alignment")
        self.data, self.alignment = bytes(data), alignment


def qwords(values):
    return struct.pack("<" + "Q" * len(values), *values)


def word(value):
    if isinstance(value, bool):
        raise TypeError("encode optimizer booleans explicitly")
    value = operator.index(value)
    if not 0 <= value <= MASK64:
        raise ValueError("optimizer command word is outside uint64")
    return value


def packet(commands, *, versioned=False):
    if type(versioned) is not bool:
        raise TypeError("optimizer protocol selector must be bool")
    commands = tuple(tuple(command) for command in commands)
    if not 1 <= len(commands) <= MAX_COMMANDS:
        raise ValueError("optimizer packet requires bounded complete commands")
    if any(not 1 <= len(command) <= 8 for command in commands):
        raise ValueError("optimizer command requires one through eight words")
    opcodes = tuple(word(command[0]) for command in commands)
    if any(opcode not in range(71, 80) and opcode not in (60201, 60202) for opcode in opcodes):
        raise ValueError("optimizer commands are restricted to 71..79, 60201 and 60202")
    wide = versioned
    if wide and (len(commands) != 1 or opcodes[0] not in (71, 72, 79)):
        raise ValueError("one exact HTOPT067 create/step/add command per frame")
    end = 32 + 64 * len(commands)
    data, records = bytearray(), bytearray()
    for command in commands:
        words = []
        for value in command:
            if isinstance(value, Payload):
                padding = (-(end + len(data))) % value.alignment
                if end + len(data) + padding + len(value.data) > MIB:
                    raise ValueError("optimizer payload exceeds the original 1 MiB bound")
                data.extend(b"\0" * padding)
                words.append(end + len(data))
                data.extend(value.data)
            else:
                words.append(word(value))
        records.extend(qwords(words + [0] * (8 - len(words))))
    body = ((b"HTOPT067" if wide else b"HTORCH03")
            + qwords([len(commands), end + len(data), int(wide)])
            + records + data)
    if len(body) > MIB:
        raise ValueError("optimizer packet exceeds the original 1 MiB bound")
    return bytes(body)
