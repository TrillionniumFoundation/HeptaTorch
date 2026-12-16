"""Independent frozen release C10 device-value specification for source checks.

This pure specification is separate from the actual PyTorch/C++ runtime oracle.
"""
import re

U64 = (1 << 64) - 1
NAMES = ("cpu", "cuda", "mkldnn", "opengl", "opencl", "ideep", "hip",
         "fpga", "maia", "xla", "vulkan", "metal", "xpu", "mps", "meta",
         "hpu", "ve", "lazy", "ipu", "mtia", "privateuseone")
PARSE_TYPES = {name: index for index, name in enumerate(NAMES) if name != "metal"}
INDEX_BYTES = (0, 1, 9, 10, 99, 100, 127, 128, 129, 156, 157, 254, 255)
BOUNDARIES = (0, 1, 20, 21, 31, 32, 63, 64, 127, 128, 255, 256,
              65535, 65536, 2**31-1, 2**31, 2**32-1, 2**32, 2**63-1, 2**63, U64)
INVALID_DESCRIPTORS = (256, 257, 65535, 21 << 16, 31 << 16, 1 << 21,
                       1 << 32, 1 << 63, U64)
BAD_STATE = (1 << 63) | 13
BAD_BYTE = (1 << 63) | 9
STATE_ALLOWED = (1 << 60) - 1


def status(code):
    return code << 32


def parse(raw):
    if not raw:
        return status(2)
    found = re.fullmatch(rb"([A-Za-z_]+)(?::(0|[1-9][0-9]*))?", raw)
    if found is None:
        return status(3)
    name, index = found.groups()
    if index is not None and (len(index) > 10 or int(index) > 2**31-1):
        return status(4)
    name = name.decode("ascii")
    if name not in PARSE_TYPES:
        return status(5)
    return (PARSE_TYPES[name] << 16) | (255 if index is None else int(index) & 255)


def descriptor_valid(value):
    return (value & ~((31 << 16) | 255)) == 0 and (value >> 16) < 21


def parts(kind, index, mode):
    if kind >= 21:
        return status(1)
    if mode >= 3:
        return status(8)
    if mode == 1 and index >= 2**63:
        return status(7)
    return (kind << 16) | (255 if mode == 2 else index & 255)


def explicit(descriptor, index, present):
    if not descriptor_valid(descriptor):
        return status(10)
    if present > 1:
        return status(8)
    if descriptor & 255 != 255:
        return status(6)
    return parts(descriptor >> 16, index, 2 if present == 0 else 1)


def strings(descriptor):
    kind, byte = descriptor >> 16, descriptor & 255
    name = NAMES[kind]
    signed = byte if byte < 128 else byte - 256
    text = name if byte == 255 else name + ":" + str(signed)
    representation = "device(type='" + name + "'"
    if byte != 255:
        representation += ", index=" + str(signed & 65535)
    return text, representation + ")", name, name.upper()


def property_value(descriptor, operation):
    if not descriptor_valid(descriptor):
        return status(10)
    if operation >= 9:
        return status(11)
    kind, byte = descriptor >> 16, descriptor & 255
    signed = byte if byte < 128 else byte - 256
    text, representation, name, _ = strings(descriptor)
    return (kind, signed & U64, int(byte != 255), descriptor,
            int(kind not in (18, 9, 17)), len(text), len(representation),
            len(name), int(kind == 2))[operation]


def format_byte(descriptor, style, offset):
    if not descriptor_valid(descriptor):
        return status(10)
    if style >= 4:
        return status(11)
    value = strings(descriptor)[style]
    return ord(value[offset]) if offset < len(value) else status(12)


def compare(left, right, operation):
    if not descriptor_valid(left) or not descriptor_valid(right):
        return status(10)
    if operation == 0:
        return int(left == right)
    if operation == 1:
        return int(left != right)
    return status(14 if operation < 6 else 11)


def parser_cases():
    result = [b"", b":", b"0", b"_", b"CPU", b"metal", b"unknown",
              b"unknown:2147483648", b"unknown:2147483648x",
              b"privateuseone" * 8, b"cuda:" + b"9" * 1024]
    endings = (b"", b":0", b":1", b":9", b":10", b":99", b":127",
               b":128", b":254", b":255", b":256", b":511", b":65535",
               b":2147483647", b":2147483648", b":4294967296",
               b":", b":00", b":01", b":-1", b":+1", b": 1", b":1x", b"::1")
    for name in NAMES:
        for ending in endings:
            result.append(name.encode("ascii") + ending)
    for byte in range(256):
        for prefix, suffix in ((b"", b""), (b"cu", b"da"), (b"cuda:", b""),
                               (b"cuda:1", b""), (b"cuda:0", b"")):
            result.append(prefix + bytes((byte,)) + suffix)
    return tuple(dict.fromkeys(result))
