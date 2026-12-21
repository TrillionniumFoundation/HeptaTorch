"""Unchanged complete bounded ELF relocation reader, rebound to this profile."""
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "114c309a02a5b37b7d1f5963aa94a9cb10feeb064121dd23c49a8ec9aebb8988":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)

import collections
import re
import struct
need = C.need

ROW_COLUMNS = ("ordinal", "file_offset", "text_offset", "symbol_index",
               "relocation_type", "signed_addend", "target")
SECTION_COLUMNS = ("name_offset", "type", "flags", "address", "offset", "bytes",
                   "link", "info", "alignment", "entry_bytes")


def bounded(raw, at, size, reason):
    need(type(at) is int and type(size) is int and 0 <= at <= len(raw)
         and 0 <= size <= len(raw) - at, reason)
    return raw[at:at + size]


def audit_object(raw, parsed, expected):
    need(len(raw) <= 1048576 and bounded(raw, 0, 7, "complete ELF identification") == b"\x7fELF\x02\x01\x01",
         "unchanged bounded64-bit little-endian ELF")
    need(struct.unpack_from("<HHI", raw, 16) == (1, 62, 1)
         and struct.unpack_from("<H", raw, 52)[0] == 64
         and struct.unpack_from("<HHH", raw, 58) == (64, 9, 4),
         "original canonical ET_REL x86-64 nine-section header")
    table = struct.unpack_from("<Q", raw, 40)[0]
    need(table >= 64 and table % 8 == 0 and table + 9 * 64 == len(raw),
         "entire original ELF section table ends at EOF")
    bounded(raw, table, 9 * 64, "whole section table")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, table + i * 64) for i in range(9)]
    need(sections[0] == (0,) * 10, "whole zero null section")
    exact_sections = ((1, 1, 1, 6, 16, 0), (2, 7, 2, 0, 8, 24),
                      (3, 15, 3, 0, 1, 0), (4, 23, 3, 0, 1, 0),
                      (5, 33, 1, 0, 1, 0), (6, 49, 4, 0, 8, 24),
                      (7, 60, 1, 0, 8, 0), (8, 75, 1, 0, 8, 0))
    for ordinal, name, kind, flags, alignment, entry in exact_sections:
        row = sections[ordinal]
        need((row[0], row[1], row[2], row[3], row[8], row[9]) ==
             (name, kind, flags, 0, alignment, entry), "original canonical section fields")
        bounded(raw, row[4], row[5], "whole declared section")
        need(row[4] + row[5] <= table, "section is before complete section table")
    need(sections[2][6:8] == (3, 2) and sections[6][6:8] == (2, 1)
         and all(row[6:8] == (0, 0) for i, row in enumerate(sections) if i not in (2, 6)),
         "original symtab and relocation section links")
    text_at, text_bytes = sections[1][4:6]
    symbol_at, symbol_bytes = sections[2][4:6]
    string_at, string_bytes = sections[3][4:6]
    names_at, names_bytes = sections[4][4:6]
    rela_at, rela_bytes = sections[6][4:6]
    metadata_at, metadata_bytes = sections[7][4:6]
    stack_at, stack_bytes = sections[8][4:6]
    align8 = lambda value: (value + 7) & ~7
    need(text_at == 64 and text_bytes > 0 and symbol_at == align8(text_at + text_bytes)
         and symbol_bytes % 24 == 0 and string_at == symbol_at + symbol_bytes
         and names_at == string_at + string_bytes and names_bytes == 86
         and sections[5][4:6] == (names_at + 86, 0)
         and rela_at == align8(names_at + 86) and rela_bytes % 24 == 0
         and metadata_at == rela_at + rela_bytes and stack_at == metadata_at + metadata_bytes
         and table == stack_at + stack_bytes and metadata_bytes >= 64 and stack_bytes >= 64,
         "entire original section layout without unexplained trailing bytes")
    need(raw[names_at:names_at + names_bytes] ==
         b"\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0.hia.interface\0.hia.stack\0",
         "whole fixed original section names")
    need(raw[text_at + text_bytes:symbol_at] == b"\0" * (symbol_at - text_at - text_bytes)
         and raw[names_at + names_bytes:rela_at] == b"\0" * (rela_at - names_at - names_bytes),
         "original alignment padding")
    symbols = [struct.unpack_from("<IBBHQQ", raw, symbol_at + i * 24)
               for i in range(symbol_bytes // 24)]
    need(len(symbols) == len(parsed["exports"]) + len(parsed["imports"]) + 2
         and symbols[0] == (0, 0, 0, 0, 0, 0) and symbols[1] == (0, 3, 0, 1, 0, 0),
         "complete original interface symbol count and local text symbol")
    strings = bounded(raw, string_at, string_bytes, "whole symbol strings")
    need(strings[:1] == b"\0", "leading null string")
    names, cursor = {}, 1
    exports, imports = set(parsed["exports"]), set(parsed["imports"])
    for ordinal, row in enumerate(symbols[2:], 2):
        name_at, info, other, section, value, extent = row
        need(name_at == cursor and 0 < cursor < len(strings), "contiguous original symbol names")
        end = strings.find(b"\0", cursor)
        need(end > cursor, "complete terminated interface name")
        name = strings[cursor:end].decode("ascii", "strict")
        need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None
             and name not in names.values() and info == 18 and other == 0,
             "unique complete original global function interface")
        imported = ordinal >= len(parsed["exports"]) + 2
        need(section == (0 if imported else 1)
             and name in (imports if imported else exports),
             "source-bound actual import or export")
        if imported:
            need(value == extent == 0, "original undefined imported function symbol")
        else:
            need(extent > 0 and value <= text_bytes and extent <= text_bytes - value,
                 "complete defined function machine-code range")
        names[ordinal] = name
        cursor = end + 1
    need(cursor == len(strings) and set(names.values()) == exports | imports,
         "complete original string and interface population")
    actual, rows, previous = collections.Counter(), [], -1
    for ordinal in range(rela_bytes // 24):
        at = rela_at + ordinal * 24
        offset, combined, addend = struct.unpack_from("<QQq", raw, at)
        kind, symbol = combined & 0xffffffff, combined >> 32
        need(kind == 4 and addend == -4 and len(parsed["exports"]) + 2 <= symbol < len(symbols),
             "only exact original imported call PLT32/-4 relocation")
        need(0 < offset and offset > previous and offset + 4 <= text_bytes
             and raw[text_at + offset - 1] == 0xe8
             and raw[text_at + offset:text_at + offset + 4] == b"\0\0\0\0",
             "strictly ordered unique actual call operand and original zero displacement")
        target = names[symbol]
        need(target in imports, "all actual relocations name an actual source import")
        rows.append([ordinal, at, offset, symbol, kind, addend, target])
        actual[target] += 1
        previous = offset
    need(dict(sorted(actual.items())) == dict(sorted(expected.items())),
         "every actual imported call relocation equals the full source-call multiset")
    return dict(section_table_offset=table, section_columns=list(SECTION_COLUMNS),
                complete_sections=[list(row) for row in sections],
                symbol_table_bytes=dict(offset=symbol_at, bytes=symbol_bytes),
                complete_symbol_names={str(key):value for key,value in names.items()},
                relocation_columns=list(ROW_COLUMNS), complete_relocation_rows=rows,
                relocation_table=dict(offset=rela_at, bytes=rela_bytes, entry_bytes=24),
                actual_relocation_count=len(rows), actual_imported_calls=dict(sorted(actual.items())),
                whole_ELF_EOF_checked=True, original_canonical_PLT32_calls_only=True)

