#!/usr/bin/env python3
"""Generate pure integer HIA lookups for a pinned RSQRT primitive profile."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def table_source(raw):
    assert len(raw) == 8192 * 4
    seeds = struct.unpack("<8192I", raw)
    assert all(0x3f000000 <= word < 0x3f800000 and word & 2047 == 0 for word in seeds)
    packed = []
    for index in range(0, len(seeds), 5):
        group = seeds[index:index + 5]
        packed.append(sum(((word - 0x3f000000) >> 11) << (12 * offset)
                          for offset, word in enumerate(group)))
    assert all(word < 1 << 60 for word in packed)
    # Five twelve-bit seeds per constant; selection has logarithmic depth.
    # No memory allocation, host helper, float instruction, or syscall occurs.
    functions = []

    def tree(name, entries):
        blocks = []
        next_block = 0

        def node(items):
            nonlocal next_block
            number = next_block
            next_block += 1
            label = "b" + str(number)
            argument = "index_" + str(number)
            lines = ["block " + label + "(" + argument + ":u64)"]
            if len(items) == 1:
                index, value = items[0]
                if isinstance(value, str):
                    lines += ['  answer_' + str(number) + ':u64 = call(' + argument + ') {"function":"' + value + '"}',
                              '  ret(answer_' + str(number) + ')']
                else:
                    lines += ['  answer_' + str(number) + ':u64 = const() {"value":' + str(value) + '}',
                              '  ret(answer_' + str(number) + ')']
            else:
                middle = len(items) // 2
                left = node(items[:middle])
                right = node(items[middle:])
                boundary = items[middle][0]
                lines += ['  boundary_' + str(number) + ':u64 = const() {"value":' + str(boundary) + '}',
                          '  choose_' + str(number) + ':bool = compare.lt(' + argument + ',boundary_' + str(number) + ')',
                          '  branch choose_' + str(number) + ' ' + left + '(' + argument + ') ' + right + '(' + argument + ')']
            blocks.append((number, "\n".join(lines)))
            return label

        node(entries)
        functions.append('fn ' + name + '(index_0:u64) -> (u64) effects(read,write,trap) entry(b0)\n' +
                         "\n".join(body for _, body in sorted(blocks)) + "\nend\n")

    groups = []
    for start in range(0, len(packed), 64):
        name = "exha_amd_seed_group_" + str(start // 64)
        tree(name, list(enumerate(packed[start:start + 64], start)))
        groups.append((start, name))
    tree("exha_amd_seed_packed", groups)
    functions.append('''fn exha_amd_seed(word:u64) -> (u64) effects(read,write,trap) entry(entry)
block entry(word:u64)
  origin:u64 = const() {"value":1065353216}
  distance:u64 = int.sub.wrap(word,origin)
  eleven:u64 = const() {"value":11}
  index:u64 = int.shr.checked(distance,eleven)
  five:u64 = const() {"value":5}
  group:u64 = int.div.checked(index,five)
  offset:u64 = int.rem.checked(index,five)
  twelve:u64 = const() {"value":12}
  shift:u64 = int.mul.wrap(offset,twelve)
  packed:u64 = call(group) {"function":"exha_amd_seed_packed"}
  shifted:u64 = int.shr.checked(packed,shift)
  mask:u64 = const() {"value":4095}
  significand:u64 = bit.and(shifted,mask)
  fraction:u64 = int.shl.checked(significand,eleven)
  base:u64 = const() {"value":1056964608}
  answer:u64 = bit.or(base,fraction)
  ret(answer)
end
''')
    return "".join(functions).encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "rsqrt-seeds.bin")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    generated = table_source(raw)
    args.output.write_bytes(generated)
    print(json.dumps({"entries": 8192, "packed_words": 1639, "source_bytes": len(generated),
                      "primitive_sha256": hashlib.sha256(raw).hexdigest(),
                      "source_sha256": hashlib.sha256(generated).hexdigest()}, sort_keys=True))
