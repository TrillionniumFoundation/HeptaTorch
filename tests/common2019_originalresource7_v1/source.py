#!/usr/bin/env python3
"""Read every current producer and restore every whole original resource adapter."""
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
INVERSES_SHA="cb8773fca3b8a01cde18c0da925c859b9517a0b9db57c41c51b93ed631e0bf44"
SOURCE_PATH_SHA="cf48e7d5f186965954aa712a5de58514aff32d9d139d977d177a1aedd8288840"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
class Inputs:
    def __init__(self):self.files={}
    def bind(self,path,pin=None):
        requested=Path(path)
        need(not requested.is_symlink(),"no substituted source symlink")
        path=requested.resolve(strict=True);before=path.stat()
        need(stat.S_ISREG(before.st_mode),"complete regular input")
        raw=path.read_bytes();after=path.stat()
        fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
        need(fields(before)==fields(after) and len(raw)==before.st_size,"whole stable input")
        row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode))
        need(pin is None or row["sha256"]==pin,"fixed complete input identity: "+str(path))
        need(str(path) not in self.files or self.files[str(path)]==row,"already-bound input changed")
        self.files[str(path)]=row
        return raw
    def recheck(self):
        for p,row in list(self.files.items()):self.bind(Path(p),row["sha256"])
        return dict(self.files)

def verify(inputs,repository):
    repository=Path(repository).resolve()
    doc=json.loads(inputs.bind(HERE/"source-inverses.json",INVERSES_SHA))
    need(doc["original_cases"]==7 and doc["original_native_sessions"]==7
         and doc["original_allocation_controls"]==3 and doc["numeric_predicate_edits"]==[]
         and doc["owner_equation_edits"]==[] and doc["allocation_threshold_edits"]==[],
         "original resource scope and all predicates")
    names=set(doc["current_files"])|{"source-inverses.json","source.py","run.py","README.md"}
    need({p.name for p in HERE.iterdir() if p.is_file()}==names
         and all(p.is_file() and not p.is_symlink() for p in HERE.iterdir()),"complete independent producer census")
    for name,pin in doc["current_files"].items():
        raw=inputs.bind(HERE/name,pin["sha256"])
        need(len(raw)==pin["bytes"],"complete generated producer bytes")
        if name.endswith(".py"):ast.parse(raw)
    restored=[]
    for name,row in doc["inverses"].items():
        original=inputs.bind(repository/row["original_path"],row["original_sha256"])
        need(len(original)==row["original_bytes"] and hashlib.sha1(b"blob "+str(len(original)).encode()+b"\0"+original).hexdigest()==row["original_git_blob_sha1"],
             "whole frozen Git source identity")
        derived=original
        for edit in row["edits"]:
            before,after=bytes.fromhex(edit["before_hex"]),bytes.fromhex(edit["after_hex"])
            need(derived.count(before)==edit["count"] and edit["count"]>0,"one explicit complete original source edit")
            derived=derived.replace(before,after,edit["count"])
        observed=inputs.bind(HERE/name,row["derived_sha256"])
        if name=="fixture_gate.py":
            need(sha(derived)==row["whole_derived_source_sha256"],"whole original coordinator derivation")
            text=derived.decode();tree=ast.parse(text)
            node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==row["extracted_function"])
            body=ast.get_source_segment(text,node)
            need(sha(body.encode())==row["derived_function_sha256"]
                 and observed==(row["module_prefix"]+body+"\n").encode(),"entire original final qualifier, with source admission only")
        else:
            need(derived==observed,"entire actual derived adapter")
        inverse=derived
        for edit in reversed(row["edits"]):
            after,before=bytes.fromhex(edit["after_hex"]),bytes.fromhex(edit["before_hex"])
            need(inverse.count(after)==edit["count"],"unique complete inverse")
            inverse=inverse.replace(after,before,edit["count"])
        need(inverse==original,"whole original file byte inverse")
        restored.append(dict(path=name,original_sha256=sha(original),actual_sha256=sha(observed),
                             whole_file_inverse_exact=True,explicit_edits=len(row["edits"])))
    frozen=json.loads(inputs.bind(HERE/"sources.json",doc["current_files"]["sources.json"]["sha256"]))
    for relative,pin in frozen["files"].items():
        raw=inputs.bind(repository/relative,pin["sha256"])
        need(len(raw)==pin["bytes"] and (repository/relative).stat().st_mode&511==pin["mode"],"entire fixed original source mode and bytes")
    helper=repository/"tools/current_runtime/resource7_common2019_v1/source_paths.py"
    inputs.bind(helper,SOURCE_PATH_SHA)
    for name in ("source.py","run.py","README.md"):inputs.bind(HERE/name)
    return dict(schema="heptatorch.common2019.originalresource7.producer-source-admission.v1",
        complete_producer_census=True,whole_original_files_restored=restored,
        frozen_original_files=len(frozen["files"]),source_path_helper_sha256=SOURCE_PATH_SHA,
        numeric_predicate_edits=[],owner_equation_edits=[],allocation_threshold_edits=[],native_executed=False)
