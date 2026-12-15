#!/usr/bin/env python3
"""Full-inverse adaptation of the original36-unit reader to all43 select_scatter60006 six-dtype units; original reader format and bodies retained."""
import hashlib
from pathlib import Path
import stat
import types

ORIGINAL = "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
FUNCTIONS = 2387
PREFIX = 'select_scatter60006_sixdtype_v2'
EDITS = (
    (b'report["units_planned"] == 36', b'report["units_planned"] == 43', 1),
    (b'"complete fresh declared-profile, 36-unit native build receipt"',
     b'"complete fresh declared-profile, 43-unit native build receipt"', 1),
    (b'range(34)', b'range(41)', 1),
    (b'len(report["processes"]) == 37', b'len(report["processes"]) == 44', 1),
    (b'struct.pack("<3Q", 36, 4, 0)', b'struct.pack("<3Q", 43, 4, 0)', 1),
    (b'units=36', b'units=43', 2),
    (b'LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"',
     b'LINKER_SHA = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"', 1),
)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary frozen artifact reader")
    raw = path.read_bytes()
    signature = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "frozen reader remains unchanged")
    return raw

def derive(repository):
    path = Path(repository).resolve(strict=True) / ORIGINAL
    original = read(path)
    need(identity(original)["sha256"] == ORIGINAL_SHA, "whole fixed original artifact reader")
    derived = original
    for before, after, count in EDITS:
        need(derived.count(before) == count, "exact declared unit/count adaptation")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(EDITS):
        need(inverse.count(after) == count, "exact declared inverse count")
        inverse = inverse.replace(after, before)
    need(inverse == original and read(path) == original, "entire original reader inverse")
    proof = dict(schema="heptatorch.select-scatter60006.sixdtype-artifact-reader-inverse.v2",
        original=identity(original), derived=identity(derived),
        complete_original_reader_inverse=True, original_file_unchanged=True,
        original_total_units=36, current_total_units=43, current_core_units=41,
        current_compile_and_link_processes=44, current_artifacts=135,
        edits=[dict(before=a.decode(),after=b.decode(),count=n) for a,b,n in EDITS],
        all_original_stream_object_tool_inode_and_byte_comparison_predicates_preserved=True,
        native_executed=False, runtime_qualified=False)
    return path, derived, proof

def proof(repository):
    return derive(repository)[2]

def module(repository):
    path, source, _ = derive(repository)
    result = types.ModuleType("complete_frozen_artifact_reader_43_units")
    result.__file__ = str(path) + ":declared43unit-adaptation"
    exec(compile(source,result.__file__,"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result

def bind(directory, functions, prefix, repository):
    need(functions == FUNCTIONS and prefix == PREFIX, "exact bounded select_scatter60006 six-dtype image")
    result = module(repository).bind(Path(directory),functions,prefix)
    need(result["units"] == 43 and len(result["artifacts"]) == 135,
         "every complete actual43-unit artifact")
    return result

def check(first, second, functions, prefix, repository):
    need(functions == FUNCTIONS and prefix == PREFIX, "exact bounded select_scatter60006 six-dtype image")
    result = module(repository).check(Path(first),Path(second),functions,prefix)
    need(result["units"] == 43 and result["compared_files"] == 135
         and result["actual_artifacts_compared_byte_for_byte"]
         and result["shared_artifact_inodes_rejected"],
         "all135 complete artifacts compared with separate physical inodes")
    return result
