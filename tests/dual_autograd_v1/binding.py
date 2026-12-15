#!/usr/bin/env python3
"""Explicit 2154/39-unit selection retaining the complete original artifact gate."""
import hashlib
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
PROFILES = {"dual2154":dict(functions=2154,units=39,prefix="hiadual",
    source_sha256="96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9",
    elf_sha256="82de1da5493849ae5393a536727619cd039268a60192a6746fb9388a29654b93",
    elf_bytes=8245248)}
ORIGINAL = "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
EDITS = (
    (b'report["units_planned"] == 36',b'report["units_planned"] == 39',1),
    (b'"complete fresh declared-profile, 36-unit native build receipt"',
     b'"complete fresh declared-profile, 39-unit native build receipt"',1),
    (b'range(34)',b'range(37)',1),
    (b'len(report["processes"]) == 37',b'len(report["processes"]) == 40',1),
    (b'struct.pack("<3Q", 36, 4, 0)',b'struct.pack("<3Q", 39, 4, 0)',1),
    (b'units=36',b'units=39',2),
)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link complete input")
    raw=path.read_bytes()
    signature=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(signature(before)==signature(path.lstat()) and len(raw)==before.st_size,"stable complete input")
    return raw


def reader(repository):
    path=Path(repository)/ORIGINAL
    original=read(path)
    need(identity(original)["sha256"]==ORIGINAL_SHA,"whole fixed original artifact gate")
    derived=original
    for before,after,count in EDITS:
        need(derived.count(before)==count,"exact declared unit adaptation")
        derived=derived.replace(before,after)
    inverse=derived
    for before,after,count in reversed(EDITS):
        need(inverse.count(after)==count,"exact declared unit inverse")
        inverse=inverse.replace(after,before)
    need(inverse==original and read(path)==original,"whole original artifact reader inverse")
    value=types.ModuleType("dual_autograd_complete_artifact_reader39")
    value.__file__=str(path)+":explicit39unit-scope"
    exec(compile(derived,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    proof=dict(schema="heptatorch.dual-autograd.artifact-reader-inverse.v1",original=identity(original),
        derived=identity(derived),complete_original_reader_inverse=True,original_file_unchanged=True,
        original_total_units=36,current_total_units=39,current_core_units=37,
        current_compile_and_link_processes=40,current_artifacts=123,
        edits=[dict(before=a.decode(),after=b.decode(),count=n) for a,b,n in EDITS],
        all_original_stream_object_tool_inode_and_byte_predicates_preserved=True)
    return value,proof


def bind_build(repository,build,profile,inputs):
    need(profile in PROFILES,"explicit fixed dual-engine image profile")
    selected=PROFILES[profile]
    module,inverse=reader(repository)
    proof=module.bind(build,selected["functions"],selected["prefix"])
    need(proof["units"]==39 and len(proof["artifacts"])==123,"all complete selected artifacts")
    need(proof["source_sha256"]==selected["source_sha256"] and proof["native_sha256"]==selected["elf_sha256"],
         "exact selected complete source and application ELF")
    elf=read(build/"heptatorch")
    need(len(elf)==selected["elf_bytes"] and len(elf)<=8<<20,"unchanged original 8 MiB application limit")
    inputs.read(HERE/"binding.py")
    inputs.read(repository/ORIGINAL,dict(sha256=ORIGINAL_SHA))
    inputs.read(build/"build.json",proof["build_report"])
    inputs.read(build/"manifest.json",proof["manifest"])
    for name,pin in proof["artifacts"].items():
        inputs.read(build/name,pin)
    return proof,inverse,build/"heptatorch"
