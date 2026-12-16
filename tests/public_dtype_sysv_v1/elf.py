#!/usr/bin/env python3
"""Full ELF64 readback for the closed pure-text scalar object and static callers."""
import struct


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def header(raw, kind):
    need(type(raw) is bytes and 64 <= len(raw) <= 8 << 20
         and raw[:16] == b"\x7fELF\x02\x01\x01" + bytes(9), "complete canonical little-endian ELF64")
    fields = struct.unpack_from("<HHIQQQIHHHHHH", raw, 16)
    need(fields[0:3] == (kind,62,1) and fields[6] == 0 and fields[7] == 64,
         "exact x86-64 object kind/version and header")
    return fields


def extent(raw, offset, size):
    need(type(offset) is type(size) is int and offset >= 0 and size >= 0
         and offset <= len(raw) and size <= len(raw)-offset, "complete in-file ELF extent")
    return raw[offset:offset+size]


def cstring(raw, offset):
    need(type(offset) is int and 0 <= offset < len(raw), "in-range ELF string offset")
    end = raw.find(b"\0", offset)
    need(end >= offset, "complete NUL-terminated ELF name")
    return raw[offset:end].decode("ascii")


def scalar_object(raw):
    fields = header(raw,1)
    kind,machine,version,entry,phoff,shoff,flags,ehsize,phentsize,phnum,shentsize,shnum,shstr = fields
    need(entry == phoff == phentsize == phnum == 0 and shentsize == 64
         and shnum == 7 and shstr == 4 and shoff % 8 == 0 and shoff >= 64
         and shoff + 64*shnum == len(raw), "entire closed scalar object header and section-table tail")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, shoff+64*i) for i in range(shnum)]
    need(sections[0] == (0,)*10, "complete null section")
    strings = extent(raw, sections[shstr][4], sections[shstr][5])
    names = [cstring(strings,row[0]) for row in sections]
    need(names == ["",".text",".symtab",".strtab",".shstrtab",".note.GNU-stack",".rela.text"],
         "complete actual scalar-export section inventory")
    regions = [(0,64),(shoff,len(raw))]
    for index,row in enumerate(sections[1:],1):
        name,typ,flg,addr,offset,size,link,info,align,entsize = row
        need(addr == 0 and align > 0 and align & (align-1) == 0 and offset % align == 0,
             "object section address/alignment")
        extent(raw,offset,size)
        if size:
            regions.append((offset,offset+size))
    occupied = sorted(regions)
    need(all(a[1] <= b[0] for a,b in zip(occupied,occupied[1:])),
         "all full ELF sections/header/table are disjoint")
    text,symbols,strtab,shnames,stack,relocations = sections[1:]
    need(text[1:4] == (1,6,0) and text[4] == 64 and text[5] > 0
         and text[6:10] == (0,0,16,0), "complete pure read-execute text, no writable allocation")
    need(symbols[1:4] == (2,0,0) and symbols[5] == 96 and symbols[6:10] == (3,2,8,24),
         "exact local-section plus two-global scalar symbol table")
    need(strtab[1:4] == shnames[1:4] == (3,0,0)
         and strtab[6:10] == shnames[6:10] == (0,0,1,0),
         "complete object string table roles")
    need(stack[1:4] == (1,0,0) and stack[5:10] == (0,0,0,1,0),
         "nonexecuting GNU stack declaration")
    need(relocations[1:4] == (4,0,0) and relocations[5:10] == (0,2,1,8,24),
         "zero external relocations: all internal PC-relative fixups already resolved")
    table = extent(raw,strtab[4],strtab[5])
    entries = [struct.unpack_from("<IBBHQQ",raw,symbols[4]+24*i) for i in range(4)]
    need(entries[0] == (0,)*6 and entries[1] == (0,3,0,1,0,0),
         "exact null and local text-section symbols")
    exports = []
    for row in entries[2:]:
        name,info,other,section,value,size = row
        name = cstring(table,name)
        need(info == 18 and other == 0 and section == 1 and size > 0
             and value < text[5] and size <= text[5]-value,
             "every public scalar symbol is a full bounded global function in actual text")
        exports.append(dict(name=name,section=1,value=value,bytes=size))
    need([row["name"] for row in exports] == ["heptatorch_can_cast","heptatorch_promote_types"],
         "both exact public SysV symbols in original export order")
    need(table == b"\0heptatorch_can_cast\0heptatorch_promote_types\0",
         "all scalar symbol names and no undefined/library imports")
    return dict(kind="ET_REL",machine="EM_X86_64",sections=[
        dict(index=i,name=names[i],type=row[1],flags=row[2],offset=row[4],bytes=row[5],
             link=row[6],info=row[7],alignment=row[8],entry_bytes=row[9])
        for i,row in enumerate(sections)],exports=exports,undefined_symbols=[],
        external_relocations=0,text_bytes=text[5],closed_pure_text_object=True,
        position_independent_internal_calls_claim="compiler-source property; actual object and two typed callers separately checked")


def static_executable(raw):
    fields = header(raw,2)
    kind,machine,version,entry,phoff,shoff,flags,ehsize,phentsize,phnum,shentsize,shnum,shstr = fields
    need(phoff == 64 and phentsize == 56 and phnum in (2,3)
         and shoff == shentsize == shnum == shstr == 0,
         "complete sectionless native HIA static executable")
    rows = [struct.unpack_from("<IIQQQQQQ",raw,64+56*i) for i in range(phnum)]
    need(len([row for row in rows if row[0] == 0x6474e551]) == 1
         and all(row[0] in (1,0x6474e551) for row in rows),
         "no dynamic loader, interpreter or unadmitted program header")
    loads = []
    for typ,flg,offset,vaddr,paddr,filesz,memsz,align in rows:
        if typ == 0x6474e551:
            need(flg == 6 and offset == vaddr == paddr == filesz == memsz == 0
                 and align == 16, "exact nonexecuting writable stack")
        else:
            extent(raw,offset,filesz)
            need(flg in (5,6) and memsz >= filesz and vaddr == paddr
                 and align == 4096 and vaddr % align == offset % align,
                 "full W^X static load extent and page congruence")
            loads.append(dict(flags=flg,offset=offset,vaddr=vaddr,filesz=filesz,memsz=memsz))
    need(any(row["flags"] == 5 and row["vaddr"] <= entry < row["vaddr"]+row["filesz"]
             for row in loads), "actual entry falls within initialized executable text")
    need(all(a["vaddr"]+a["memsz"] <= b["vaddr"] for a,b in zip(
        sorted(loads,key=lambda row:row["vaddr"]),sorted(loads,key=lambda row:row["vaddr"])[1:])),
        "all static load virtual extents are disjoint")
    return dict(kind="ET_EXEC",machine="EM_X86_64",entry=entry,loads=loads,
                dynamic_loader=False,interpreter=None,libc_imports=False,nonexecuting_stack=True)
