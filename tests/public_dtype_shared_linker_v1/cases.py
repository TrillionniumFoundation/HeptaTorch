#!/usr/bin/env python3
"""Exact original6728 inputs and typed C/C++ calls through actual dlopen/dlsym."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
BASE_PATH = ROOT / "tests/public_dtype_sysv_v1/cases.py"
BASE_SHA = "98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f"
CALLER_IDENTITIES = {"original":{"bytes":318612,"sha256":"a468d95c9197e2f24277a310266e426a9629bc4fe6ad65671b0c5dbdebad834c"},"changed":{"bytes":318719,"sha256":"b11bb866446b4e3581cbe368619fad5b1c6ba704cff81c92b22df5b9d617b741"},"whole":{"bytes":323757,"sha256":"2aa2f04c372bce4c471e81c968c25b0ee28d1b3439af74392f83299a3be9c1da"},"prefix":{"bytes":199,"sha256":"550b94dedb205ea386a9d81ff2cd195b02a93baa43050d91bdec03bce0ee80c9"},"main":{"bytes":4839,"sha256":"7d6ae0cdd815f5b50c4093692e8a43404cfc0fe5049ddc490b16506c3558ab91"}}
CALLER_EDITS = [{"old":"struct request { uint64_t api, left, right; };","new":"static uint64_t (*actual_can_cast)(uint64_t,uint64_t);\nstatic uint64_t (*actual_promote_types)(uint64_t,uint64_t);\nstruct request { uint64_t api, left, right; };"},{"old":"heptatorch_can_cast(r->left, r->right)","new":"actual_can_cast(r->left, r->right)"},{"old":"heptatorch_promote_types(r->left, r->right)","new":"actual_promote_types(r->left, r->right)"}]
PREFIX = "#ifndef _GNU_SOURCE\n#define _GNU_SOURCE 1\n#endif\n#include <dlfcn.h>\n#include <gnu/libc-version.h>\n#include <inttypes.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <unistd.h>\n"
MAIN = "\nstatic int probe_fail(const char *label) {\n    const char *message=dlerror();\n    fprintf(stderr,\"public dtype shared probe: %s%s%s\\n\",label,message?\": \":\"\",message?message:\"\");\n    return 92;\n}\nstatic int record_maps(const char *directory,unsigned phase,const char *when,const char *library) {\n    char target[4096],line[8192];\n    int length=snprintf(target,sizeof(target),\"%s/maps-%u-%s.txt\",directory,phase,when);\n    if (length<=0 || (size_t)length>=sizeof(target)) return -1;\n    FILE *source=fopen(\"/proc/self/maps\",\"r\"),*output=fopen(target,\"wx\");\n    if (!source || !output) {\n        if (source) fclose(source);\n        if (output) fclose(output);\n        return -1;\n    }\n    int found=0,ok=1;\n    while (fgets(line,sizeof(line),source)) {\n        if (!strchr(line,'\\n')) { ok=0; break; }\n        if (strstr(line,library)) ++found;\n        if (fputs(line,output)==EOF) { ok=0; break; }\n    }\n    if (ferror(source) || fflush(output)!=0) ok=0;\n    if (fclose(source)!=0) ok=0;\n    if (fclose(output)!=0) ok=0;\n    return ok?found:-1;\n}\nint main(int argc,char **argv) {\n    if (argc!=3) return 64;\n    const char *library=argv[1],*directory=argv[2];\n    const char *safe=\"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_./-\";\n    if (library[0]!='/' || directory[0]!='/' ||\n        strspn(library,safe)!=strlen(library) || strspn(directory,safe)!=strlen(directory)) return 64;\n    char path[4096];\n    int length=snprintf(path,sizeof(path),\"%s/loader.json\",directory);\n    if (length<=0 || (size_t)length>=sizeof(path)) return 64;\n    FILE *report=fopen(path,\"wx\");\n    if (!report) return probe_fail(\"fresh loader report\");\n    if (fprintf(report,\"{\\\"schema\\\":\\\"heptatorch.public-dtype.actual-dlopen.v1\\\",\"\n        \"\\\"library\\\":\\\"%s\\\",\\\"glibc\\\":\\\"%s\\\",\\\"phases\\\":[\",library,gnu_get_libc_version())<0)\n        return probe_fail(\"loader report header\");\n    for (unsigned phase=0;phase<2;phase++) {\n        if (record_maps(directory,phase,\"before\",library)!=0) return probe_fail(\"prior mapping absent\");\n        dlerror();\n        void *handle=dlopen(library,RTLD_LOCAL|RTLD_NOW);\n        if (!handle) return probe_fail(\"dlopen actual HIA library\");\n        dlerror();\n        void *can_cast=dlsym(handle,\"heptatorch_can_cast\");\n        if (!can_cast || dlerror()!=NULL) return probe_fail(\"can_cast symbol\");\n        void *promote_types=dlsym(handle,\"heptatorch_promote_types\");\n        if (!promote_types || dlerror()!=NULL) return probe_fail(\"promote_types symbol\");\n        if (sizeof(actual_can_cast)!=sizeof(can_cast) ||\n            sizeof(actual_promote_types)!=sizeof(promote_types)) return probe_fail(\"function pointer widths\");\n        memcpy(&actual_can_cast,&can_cast,sizeof(can_cast));\n        memcpy(&actual_promote_types,&promote_types,sizeof(promote_types));\n        Dl_info left={0},right={0};\n        if (!dladdr(can_cast,&left) || !dladdr(promote_types,&right) ||\n            !left.dli_fname || !right.dli_fname || !left.dli_sname || !right.dli_sname ||\n            strcmp(left.dli_fname,library) || strcmp(right.dli_fname,library) ||\n            strcmp(left.dli_sname,\"heptatorch_can_cast\") ||\n            strcmp(right.dli_sname,\"heptatorch_promote_types\") ||\n            left.dli_fbase!=right.dli_fbase || left.dli_saddr!=can_cast || right.dli_saddr!=promote_types)\n            return probe_fail(\"actual shared object and symbol origins\");\n        dlerror();\n        void *missing=dlsym(handle,\"__heptatorch_missing_dtype_rule__\");\n        const char *missing_error=dlerror();\n        if (missing || !missing_error) return probe_fail(\"real missing symbol refusal\");\n        int mapped=record_maps(directory,phase,\"loaded\",library);\n        if (mapped<=0) return probe_fail(\"actual library mapping\");\n        if (heptatorch_dtype_abi_probe()!=UINT64_C(0)) return probe_fail(\"complete original scalar loop\");\n        if (fprintf(report,\"%s{\\\"phase\\\":%u,\\\"base\\\":%\" PRIu64 \",\\\"can_cast\\\":%\" PRIu64\n                    \",\\\"promote_types\\\":%\" PRIu64 \",\\\"mapped_lines\\\":%d,\\\"calls\\\":6728,\"\n                    \"\\\"missing_symbol_refused\\\":true}\",phase?\",\":\"\",phase,\n                    (uint64_t)(uintptr_t)left.dli_fbase,(uint64_t)(uintptr_t)can_cast,\n                    (uint64_t)(uintptr_t)promote_types,mapped)<0)\n            return probe_fail(\"phase report\");\n        actual_can_cast=NULL;\n        actual_promote_types=NULL;\n        if (dlclose(handle)!=0) return probe_fail(\"dlclose\");\n        if (record_maps(directory,phase,\"after\",library)!=0) return probe_fail(\"all library mappings released\");\n    }\n    if (fputs(\"],\\\"actual_dlopen_calls\\\":2,\\\"actual_dlclose_calls\\\":2,\"\n              \"\\\"actual_scalar_calls\\\":13456}\\n\",report)==EOF || fflush(report)!=0)\n        return probe_fail(\"complete report\");\n    if (fclose(report)!=0) return probe_fail(\"closed complete report\");\n    return 0;\n}\n"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw),sha256=sha(raw))


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def original():
    raw = BASE_PATH.read_bytes()
    need(sha(raw) == BASE_SHA,"whole original raw input/caller/decoder source")
    spec = importlib.util.spec_from_file_location("shared_original_scalar_cases",BASE_PATH)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE_PATH),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(BASE_PATH.read_bytes() == raw,"whole original source unchanged during import")
    return value


def caller():
    parent = original().caller()
    need(identity(parent) == CALLER_IDENTITIES["original"],"entire original real foreign caller")
    current = parent
    positions = []
    for item in CALLER_EDITS:
        before,after = item["old"].encode(),item["new"].encode()
        need(current.count(before) == 1,"one complete typed function-pointer receiving edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at]+after+current[at+len(before):]
    need(identity(current) == CALLER_IDENTITIES["changed"],"whole adapted original scalar loop")
    reverse = current
    for item,at in reversed(list(zip(CALLER_EDITS,positions))):
        before,after = item["old"].encode(),item["new"].encode()
        need(reverse[at:at+len(after)] == after,"positioned entire caller inverse")
        reverse = reverse[:at]+before+reverse[at+len(after):]
    need(reverse == parent,"every original caller byte restored")
    prefix,main = PREFIX.encode(),MAIN.encode()
    need(identity(prefix) == CALLER_IDENTITIES["prefix"] and identity(main) == CALLER_IDENTITIES["main"],
         "entire explicit actual loader/lifetime observation source")
    result = prefix+current+main
    need(identity(result) == CALLER_IDENTITIES["whole"],"complete real C/C++ shared-library caller")
    return result,dict(schema="heptatorch.public-dtype.dlopen-caller-inverse.v1",
        original=CALLER_IDENTITIES["original"],current=CALLER_IDENTITIES["whole"],
        original_loop_inverse=True,literal_edits=3,original_raw_cases=6728,
        actual_dlopen_phases=2,actual_calls_per_process=13456,
        expected_type_rule_results_generated=False)


def decode(raw):
    base = original()
    one = len(base.requests())*40
    need(len(raw) == 2*one,"two complete actual loaded scalar populations")
    phases = [base.decode(raw[index*one:(index+1)*one]) for index in range(2)]
    need(same(phases[0],phases[1]),"every returned scalar word agrees after complete unload/reload")
    return phases


def maps(raw):
    text = raw.decode("utf-8")
    need(text.endswith("\n") and "\0" not in text,"entire actual proc maps")
    result = []
    for line in text.splitlines():
        match = re.fullmatch(r"([0-9a-f]+)-([0-9a-f]+) ([rwxps-]{4}) ([0-9a-f]+) "
                            r"([0-9a-f]+):([0-9a-f]+) ([0-9]+)(?:\s+(.*))?",line)
        need(match is not None,"every original maps row parsed")
        first,last,permissions,offset,major,minor,inode,path = match.groups()
        row = dict(first=int(first,16),last=int(last,16),permissions=permissions,
            offset=int(offset,16),major=int(major,16),minor=int(minor,16),inode=int(inode),
            path=path or "")
        need(row["first"] < row["last"],"actual nonempty mapped interval")
        result.append(row)
    return result


def verify_loader(directory, library, inspection, inputs):
    directory,library = Path(directory).resolve(strict=True),Path(library).resolve(strict=True)
    result = inputs.json(directory / "loader.json")
    need(set(result) == {"schema","library","glibc","phases","actual_dlopen_calls",
                         "actual_dlclose_calls","actual_scalar_calls"}
         and result["schema"] == "heptatorch.public-dtype.actual-dlopen.v1"
         and result["library"] == str(library)
         and type(result["glibc"]) is str and re.fullmatch(r"[0-9]+\.[0-9]+",result["glibc"])
         and result["actual_dlopen_calls"] == result["actual_dlclose_calls"] == 2
         and result["actual_scalar_calls"] == 13456 and len(result["phases"]) == 2,
         "complete actual loader report and call populations")
    info = library.stat()
    for index,phase in enumerate(result["phases"]):
        need(set(phase) == {"phase","base","can_cast","promote_types","mapped_lines","calls",
                           "missing_symbol_refused"}
             and phase["phase"] == index and phase["calls"] == 6728
             and phase["missing_symbol_refused"] is True
             and all(type(phase[key]) is int for key in
                     ("phase","base","can_cast","promote_types","mapped_lines","calls"))
             and phase["base"] > 0 and phase["base"] % 4096 == 0,
             "one complete real load/call/unload phase")
        need([phase["can_cast"]-phase["base"],phase["promote_types"]-phase["base"]] ==
             [row["value"] for row in inspection["exports"]]
             and [row["name"] for row in inspection["exports"]] ==
                 ["heptatorch_can_cast","heptatorch_promote_types"],
             "actual dlsym/dladdr addresses equal complete native dynamic symbols")
        snapshots = {}
        for when in ("before","loaded","after"):
            rows = maps(inputs.read(directory / ("maps-%d-%s.txt" % (index,when))))
            snapshots[when] = [row for row in rows if row["path"].startswith(str(library))]
        need(snapshots["before"] == snapshots["after"] == [],
             "no library mapping before load or after real dlclose")
        loaded = snapshots["loaded"]
        need(len(loaded) == phase["mapped_lines"]
             and all(row["path"] == str(library) and row["inode"] == info.st_ino
                     and row["major"] == os.major(info.st_dev)
                     and row["minor"] == os.minor(info.st_dev) for row in loaded),
             "every actual shared mapping belongs to the complete retained object inode")
        base,dynamic = phase["base"],inspection["dynamic_offset"]
        expected = [
            dict(first=base,last=base+4096,permissions="r--p",offset=0),
            dict(first=base+4096,last=base+dynamic,permissions="r-xp",offset=4096),
            dict(first=base+dynamic,last=base+dynamic+4096,permissions="r--p",offset=dynamic),
        ]
        need([{key:row[key] for key in ("first","last","permissions","offset")}
              for row in loaded] == expected,
             "real loader maps exact R/RX/R segments and applies full-page GNU_RELRO")
    return result

def refused_objects(raw):
    """Mutate actual object inputs only; never construct a production shared ELF."""
    import struct
    sh = struct.unpack_from("<Q",raw,40)[0]
    sections = [list(struct.unpack_from("<IIQQQQIIQQ",raw,sh+64*i)) for i in range(7)]
    sym,strings,string_bytes,names = sections[2][4],sections[3][4],sections[3][5],sections[4][4]
    result = []
    def put(label,at,value,width=8):
        value = int(value).to_bytes(width,"little")
        changed = bytearray(raw)
        changed[at:at+width] = value
        need(len(changed) == len(raw) and bytes(changed) != raw,"actual source mutation: "+label)
        result.append((label,bytes(changed)))
    for label,at,value,width in (
        ("magic",0,0,1),("class",4,1,1),("endianness",5,2,1),("type",16,3,2),
        ("machine",18,3,2),("version",20,2,4),("entry",24,1,8),("program-headers",32,64,8),
        ("section-table-overflow",40,(1<<64)-1,8),("flags",48,1,4),("header-size",52,63,2),
        ("program-count",56,1,2),("section-count",60,8,2),("section-strings-index",62,3,2)):
        put(label,at,value,width)
    for label,at,value,width in (
        ("ident-padding",8,1,1),("text-zero",sh+96,0,8),
        ("text-over-bound",sh+96,262145,8),("symbol-null",sym,1,1),
        ("undefined-symbol",sym+54,0,2),("symbol-type",sym+52,17,1),
        ("symbol-name-gap",sym+48,2,4),("symbol-size-overflow",sym+64,(1<<64)-1,8),
        ("symbol-overlap",sym+80,0,8),("symbol-last-tail",sym+88,7,8),
        ("relocation",sh+6*64+32,24,8),("writable-text",sh+64+8,7,8),
        ("executable-stack",sh+5*64+8,4,8),("bad-name",strings+1,48,1),
        ("nonascii-name",strings+2,128,1),("no-terminator",strings+string_bytes-1,95,1),
        ("section-names",names+1,65,1),("section-null",sh,1,1),
        ("string-zero",sh+3*64+32,0,8),("string-too-wide",sh+3*64+32,2049,8),
        ("export-count-zero",sh+2*64+32,48,8),("export-count-over32",sh+2*64+32,840,8)):
        put(label,at,value,width)
    result += [("truncated",raw[:-1]),("trailing-byte",raw+b"\0"),
               ("empty",b""),("header-only",raw[:64])]
    # Preserve every actual text/value/size byte while changing only the two
    # symbol names and the canonical metadata positions needed for equal names.
    first_end = raw.index(b"\0",strings+1)
    first = raw[strings+1:first_end]
    table = b"\0"+first+b"\0"+first+b"\0"
    altered = bytearray(raw[:strings])
    struct.pack_into("<I",altered,sym+72,len(first)+2)
    altered += table
    new_names = len(altered)
    altered += raw[names:names+60]
    while len(altered)%8:
        altered.append(0)
    new_sh = len(altered)
    struct.pack_into("<Q",altered,40,new_sh)
    sections[3][5] = len(table)
    sections[4][4] = new_names
    sections[5][4] = new_names+60
    sections[6][4] = new_sh
    for section in sections:
        altered += struct.pack("<IIQQQQIIQQ",*section)
    result.append(("duplicate-name",bytes(altered)))
    need(len(result) == len({name for name,_ in result}) == 41
         and all(value != raw for _,value in result),
         "all forty-one complete explicit original-object refusal controls")
    return result
