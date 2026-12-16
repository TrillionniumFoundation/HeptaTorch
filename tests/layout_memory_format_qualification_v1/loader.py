#!/usr/bin/env python3
"""Whole eleven-symbol foreign loader and original complete mapping predicates."""
import os
from pathlib import Path
import re


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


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


def verify_maps(snapshots,library,inspection,base,mapped_lines=None):
    library = Path(library).resolve(strict=True)
    info = library.stat()
    need(set(snapshots) == {"before","loaded","after"}
         and type(base) is int and base > 0 and base % 4096 == 0,
         "entire actual three-snapshot library lifetime and loader base")
    selected = {when:[row for row in maps(raw) if row["path"].startswith(str(library))]
                for when,raw in snapshots.items()}
    need(selected["before"] == selected["after"] == [],
         "actual HIA library absent before dlopen and after full dlclose")
    loaded = selected["loaded"]
    need((mapped_lines is None or len(loaded) == mapped_lines)
         and all(row["path"] == str(library) and row["inode"] == info.st_ino
                 and row["major"] == os.major(info.st_dev)
                 and row["minor"] == os.minor(info.st_dev) for row in loaded),
         "every real mapping belongs to the exact current whole native library")
    dynamic = inspection["dynamic_offset"]
    expected = [
        dict(first=base,last=base+4096,permissions="r--p",offset=0),
        dict(first=base+4096,last=base+dynamic,permissions="r-xp",offset=4096),
        dict(first=base+dynamic,last=base+dynamic+4096,permissions="r--p",offset=dynamic),
    ]
    need([{key:row[key] for key in ("first","last","permissions","offset")} for row in loaded] == expected,
         "entire real R/RX/R mapping and full-page GNU_RELRO without writable executable pages")
    return dict(base=base,loaded=loaded,all_mapping_bytes_bound=True,
        actual_before_absent=True,actual_after_absent=True,actual_full_RELRO=True)


def verify_foreign(directory,library,fixture,inspection,count,inputs):
    directory = Path(directory).resolve(strict=True)
    library = Path(library).resolve(strict=True)
    fixture = Path(fixture).resolve(strict=True)
    result = inputs.json(directory / "loader.json")
    need(set(result) == {"schema","library","fixture","glibc","phases","actual_dlopen_calls",
                         "actual_dlclose_calls","actual_dlsym_export_calls","actual_scalar_calls"}
         and result["schema"] == "heptatorch.layout-memory-format.actual-dlopen.v1"
         and result["library"] == str(library) and result["fixture"] == str(fixture)
         and type(result["glibc"]) is str and re.fullmatch(r"[0-9]+\.[0-9]+",result["glibc"])
         and result["actual_dlopen_calls"] == result["actual_dlclose_calls"] == 2
         and result["actual_dlsym_export_calls"] == 22
         and result["actual_scalar_calls"] == count*2 and len(result["phases"]) == 2,
         "entire actual C/C++ eleven-export loader report")
    names = [row["name"] for row in inspection["exports"]]
    need(names == ["heptatorch_can_cast","heptatorch_promote_types","heptatorch_dtype_bind",
                   "heptatorch_dtype_keyword","heptatorch_dtype_finish",
                   "heptatorch_native_can_cast","heptatorch_native_promote_types",
                   "heptatorch_dtype_property","heptatorch_dtype_object",
                   "heptatorch_layout_value","heptatorch_memory_format_value"],
         "every real native wrapper export including seven-argument binding")
    observed = []
    for index,phase in enumerate(result["phases"]):
        need(set(phase) == {"phase","base","symbols","mapped_lines","calls","missing_symbol_refused"}
             and phase["phase"] == index and phase["calls"] == count
             and phase["missing_symbol_refused"] is True
             and all(type(phase[key]) is int for key in ("phase","base","mapped_lines","calls"))
             and phase["symbols"] == [dict(name=row["name"],address=phase["base"]+row["value"])
                                     for row in inspection["exports"]],
             "all eleven actual dlsym/dladdr wrapper origins and exact call count")
        snapshots = {when:inputs.read(directory / ("maps-%d-%s.txt" % (index,when)))
                     for when in ("before","loaded","after")}
        observed.append(verify_maps(snapshots,library,inspection,phase["base"],phase["mapped_lines"]))
    return dict(original_report=result,actual_maps=observed)


def verify_bridge(directory,library,inspection,report,inputs):
    directory = Path(directory).resolve(strict=True)
    library = Path(library).resolve(strict=True)
    exports = inspection["exports"]
    need([row["name"] for row in exports] == ["heptatorch_can_cast","heptatorch_promote_types",
        "heptatorch_dtype_bind","heptatorch_dtype_keyword","heptatorch_dtype_finish",
        "heptatorch_native_can_cast","heptatorch_native_promote_types",
        "heptatorch_dtype_property","heptatorch_dtype_object",
                   "heptatorch_layout_value","heptatorch_memory_format_value"],
        "whole eleven-export HIA image remains independently inspected")
    selected = exports[:5] + exports[7:9]
    actual = report["loaded_symbol_addresses"]
    need(type(actual) is dict and set(actual) == {row["name"] for row in selected}
         and len(actual) == 7 and all(type(value) is int for value in actual.values()),
         "all seven actual frontend dlsym addresses remain bound, including property and metadata")
    bases = {actual[row["name"]]-row["value"] for row in selected}
    need(len(bases) == 1, "all frontend wrappers belong to the same complete eleven-export native image")
    snapshots = {when:inputs.read(directory / ("maps-"+when+".txt"))
                 for when in ("before","loaded","after")}
    return verify_maps(snapshots,library,inspection,bases.pop())
