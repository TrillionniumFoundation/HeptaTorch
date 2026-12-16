#!/usr/bin/env python3
"""Complete bounded object/shared ELF readback, independent of the native writer."""
import re
import struct


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def extent(raw, offset, size):
    need(type(raw) is bytes and type(offset) is type(size) is int and offset >= 0 and size >= 0
         and offset <= len(raw) and size <= len(raw)-offset, "entire in-file ELF extent")
    return raw[offset:offset+size]


def align(value, alignment):
    return (value + alignment - 1) // alignment * alignment


def header(raw, kind):
    need(type(raw) is bytes and 64 <= len(raw) <= 524288
         and raw[:16] == b"\x7fELF\x02\x01\x01" + bytes(9), "canonical complete ELF64 identity")
    row = struct.unpack_from("<HHIQQQIHHHHHH", raw, 16)
    need(row[0:3] == (kind,62,1) and row[6] == 0 and row[7] == 64,
         "exact x86-64 ELF type, version, flags and header extent")
    return row


def scalar_object(raw):
    row = header(raw,1)
    kind,machine,version,entry,phoff,shoff,flags,ehsize,phsize,phnum,shsize,shnum,shstr = row
    need(entry == phoff == phsize == phnum == 0 and shsize == 64 and shnum == 7 and shstr == 4
         and shoff >= 64 and shoff % 8 == 0 and shoff + 448 == len(raw),
         "whole canonical stock section-table tail and no program headers")
    sections = [struct.unpack_from("<IIQQQQIIQQ",raw,shoff+64*i) for i in range(7)]
    text_bytes, symbol_bytes, string_bytes = sections[1][5], sections[2][5], sections[3][5]
    need(1 <= text_bytes <= 262144 and 72 <= symbol_bytes <= 816
         and symbol_bytes % 24 == 0 and 3 <= string_bytes <= 2048,
         "entire bounded text, symbol and string domains")
    count = symbol_bytes//24-2
    symbols = align(64+text_bytes,8)
    strings = symbols+symbol_bytes
    names = strings+string_bytes
    need(align(names+60,8) == shoff, "entire canonical stock section layout")
    expected = [
        (0,0,0,0,0,0,0,0,0,0),
        (1,1,6,0,64,text_bytes,0,0,16,0),
        (7,2,0,0,symbols,symbol_bytes,3,2,8,24),
        (15,3,0,0,strings,string_bytes,0,0,1,0),
        (23,3,0,0,names,60,0,0,1,0),
        (33,1,0,0,names+60,0,0,0,1,0),
        (49,4,0,0,shoff,0,2,1,8,24),
    ]
    need(sections == expected, "every full stock section field, no imports or relocation bytes")
    need(extent(raw,names,60) == b"\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0"
         and not any(extent(raw,64+text_bytes,symbols-64-text_bytes))
         and not any(extent(raw,names+60,shoff-names-60)),
         "whole section names and every original alignment byte")
    table = extent(raw,strings,string_bytes)
    need(table[0] == 0
         and struct.unpack_from("<IBBHQQ",raw,symbols) == (0,0,0,0,0,0)
         and struct.unpack_from("<IBBHQQ",raw,symbols+24) == (0,3,0,1,0,0),
         "complete null and local text symbols")
    next_name,last_end,unique,exports = 1,0,set(),[]
    for index in range(count):
        name,info,other,section,value,size = struct.unpack_from("<IBBHQQ",raw,symbols+48+24*index)
        need(name == next_name and info == 18 and other == 0 and section == 1
             and size > 0 and last_end <= value <= text_bytes and size <= text_bytes-value,
             "every complete global bounded function and exact ordered name offset")
        end = table.find(b"\0",name)
        need(end > name,"entire nonempty terminated scalar symbol")
        name_bytes = table[name:end]
        need(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*",name_bytes) is not None
             and name_bytes not in unique,"whole unique ASCII scalar symbol")
        unique.add(name_bytes)
        next_name,last_end = end+1,value+size
        exports.append(dict(name=name_bytes.decode("ascii"),name_offset=name,value=value,bytes=size))
    need(next_name == string_bytes and last_end == text_bytes,
         "all original symbol-string bytes and final wrapper text extent consumed")
    return dict(kind="ET_REL",machine="EM_X86_64",text_offset=64,text_bytes=text_bytes,
        symbol_offset=symbols,string_offset=strings,string_bytes=string_bytes,
        exports=exports,sections=sections,undefined_symbols=[],external_relocations=0,
        all_bytes_bound=True)


def shared_library(raw, original):
    source = scalar_object(original)
    row = header(raw,3)
    kind,machine,version,entry,phoff,shoff,flags,ehsize,phsize,phnum,shsize,shnum,shstr = row
    count,text_bytes,string_bytes = len(source["exports"]),source["text_bytes"],source["string_bytes"]
    symbols = 512
    strings = symbols+(count+1)*24
    hashed = align(strings+string_bytes,4)
    names = hashed+4*(count+4)
    dynamic = align(4096+text_bytes,4096)
    expected_shoff = dynamic+4096
    size = expected_shoff+448
    need(len(raw) == size <= 270784 and names+48 <= 4096
         and (entry,phoff,shoff,phsize,phnum,shsize,shnum,shstr) ==
             (0,64,expected_shoff,56,6,64,7,6),
         "entire bounded shared file, program/section tables and metadata page")
    program_headers = [struct.unpack_from("<IIQQQQQQ",raw,64+56*i) for i in range(6)]
    expected_programs = [
        (1,4,0,0,0,4096,4096,4096),
        (1,5,4096,4096,4096,text_bytes,text_bytes,4096),
        (1,6,dynamic,dynamic,dynamic,4096,4096,4096),
        (2,6,dynamic,dynamic,dynamic,96,96,8),
        (0x6474e552,4,dynamic,dynamic,dynamic,4096,4096,1),
        (0x6474e551,6,0,0,0,0,0,16),
    ]
    need(program_headers == expected_programs, "all complete W^X LOAD/DYNAMIC/RELRO/STACK headers")
    sections = [struct.unpack_from("<IIQQQQIIQQ",raw,shoff+64*i) for i in range(7)]
    expected_sections = [
        (0,0,0,0,0,0,0,0,0,0),
        (1,1,6,4096,4096,text_bytes,0,0,16,0),
        (7,11,2,symbols,symbols,(count+1)*24,3,1,8,24),
        (15,3,2,strings,strings,string_bytes,0,0,1,0),
        (23,5,2,hashed,hashed,4*(count+4),2,0,4,4),
        (29,6,3,dynamic,dynamic,96,3,0,8,16),
        (38,3,0,0,names,48,0,0,1,0),
    ]
    need(sections == expected_sections, "all full dynamic section fields and exact links")
    tags = [struct.unpack_from("<QQ",raw,dynamic+16*i) for i in range(6)]
    need(tags == [(4,hashed),(5,strings),(6,symbols),(10,string_bytes),(11,24),(0,0)],
         "complete dynamic table with no NEEDED, relocations, GOT, init or fini entries")
    need(extent(raw,4096,text_bytes) == extent(original,64,text_bytes),
         "all original machine-code and internal PC-relative call bytes unchanged")
    need(extent(raw,strings,string_bytes) ==
         extent(original,source["string_offset"],string_bytes),
         "complete exact original public symbol strings")
    need(struct.unpack_from("<IBBHQQ",raw,symbols) == (0,0,0,0,0,0),
         "entire null dynamic symbol")
    exports = []
    for index, original_symbol in enumerate(source["exports"]):
        actual = struct.unpack_from("<IBBHQQ",raw,symbols+24*(index+1))
        expected = (original_symbol["name_offset"],18,0,1,
                    4096+original_symbol["value"],original_symbol["bytes"])
        need(actual == expected,"whole real global dynamic symbol bound to original wrapper")
        exports.append(dict(name=original_symbol["name"],value=actual[4],bytes=actual[5]))
    hashes = list(struct.unpack_from("<"+"I"*(count+4),raw,hashed))
    need(hashes == [1,count+1,1,0]+[i+1 if i < count else 0 for i in range(1,count+1)],
         "complete one-bucket SysV hash chain reaches every unique symbol once")
    need(extent(raw,names,48) == b"\0.text\0.dynsym\0.dynstr\0.hash\0.dynamic\0.shstrtab\0",
         "entire output section-name table")
    used = bytearray(len(raw))
    for first,last in ((0,400),(symbols,strings+string_bytes),(hashed,hashed+4*(count+4)),
                       (names,names+48),(4096,4096+text_bytes),(dynamic,dynamic+96),(shoff,len(raw))):
        used[first:last] = b"\1"*(last-first)
    need(all(marked or value == 0 for marked,value in zip(used,raw)),
         "every other output byte is exact zero padding")
    return dict(kind="ET_DYN",machine="EM_X86_64",bytes=len(raw),text_bytes=text_bytes,
        text_offset=4096,dynamic_offset=dynamic,exports=exports,sections=sections,
        program_headers=program_headers,dynamic_tags=tags,hash_words=hashes,
        zero_undefined_symbols=True,zero_external_relocations=True,
        complete_text_preserved=True,complete_file_read=True,
        GNU_RELRO_bytes=4096,GNU_stack="RW-nonexecuting")
