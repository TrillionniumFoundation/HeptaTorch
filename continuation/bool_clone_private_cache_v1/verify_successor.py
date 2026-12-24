#!/usr/bin/env python3
"""Whole immutable Bool reference/direct/public successor checks; SOURCE only."""
import ast
from pathlib import Path
import sys

DERIVATION = {
    "path": "continuation/bool_clone_private_cache_v1/complete-successor-derivation.json",
    "blob_sha": "8211e3cc23a423f998f24df533e276831aabe722",
    "bytes": 46395,
    "sha256": "fc89c42031c000445ddd0068eb8071a693d42b2872796b2bd8bccdb0c8b5d0b5"
}

def function_sources(raw,path):
    text=raw.decode("utf-8");lines=text.splitlines(keepends=True)
    tree=ast.parse(text,filename=path)
    result={}
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            if node.name in result:raise ValueError("duplicate top-level source function")
            start=min([node.lineno]+[d.lineno for d in node.decorator_list])
            result[node.name]="".join(lines[start-1:node.end_lineno])
    return result

def verify(A,custody,repository):
    A.need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
           and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1
           and sys.flags.optimize==0 and __debug__,"actual isolated CPython3.12 successor SOURCE")
    root=Path(repository).absolute();A.no_links(root)
    body=custody.read(A.relative(root,DERIVATION["path"]),DERIVATION)
    proof=A.decode(body)
    A.need(proof["schema"]=="heptatorch.bool-clone.explicit-cache.complete-successor.v1"
           and len(proof["programs"])==5 and len(proof["inputs"])==4
           and sum(len(row["literals"]) for row in proof["programs"])==13
           and sum(len(row["changes"]) for row in proof["inputs"])==12,
           "exact complete original-diagnostic/cache/reader propagation population")
    programs=[];inputs=[];required={}
    def read(pin):
        old=required.get(pin["path"])
        A.need(old is None or A.same(old,pin),"one exact immutable source identity per path")
        required[pin["path"]]=pin
        return custody.read(A.relative(root,pin["path"]),pin)
    for row in proof["programs"]:
        before,after=read(row["before"]),read(row["after"])
        forward=before
        for edit in row["literals"]:
            old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
            A.need(forward.count(old)==1,"unique complete original literal")
            forward=forward.replace(old,new,1)
        A.need(forward==after,"whole source forward derivation")
        inverse=after
        for edit in reversed(row["literals"]):
            old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
            A.need(inverse.count(new)==1,"unique complete successor literal")
            inverse=inverse.replace(new,old,1)
        A.need(inverse==before,"whole original source recovered without omission")
        left=function_sources(before,row["before"]["path"])
        right=function_sources(after,row["after"]["path"])
        A.need(set(right)==set(left)|set(row["added_functions"])
               and not (set(left)&set(row["added_functions"]))
               and set(row["unchanged_functions_except"])<=set(left),
               "exact original and added top-level function domains")
        names=sorted(set(left)-set(row["unchanged_functions_except"]))
        A.need(all(left[name]==right[name] for name in names),
               "every unchanged complete function remains literal-identical")
        compile(after,row["after"]["path"],"exec",dont_inherit=True,optimize=0)
        programs.append(dict(role=row["role"],before=row["before"],after=row["after"],
            complete_literals=len(row["literals"]),whole_forward_and_inverse=True,
            whole_unchanged_functions=names,explicit_changed_functions=row["unchanged_functions_except"],
            explicit_added_functions=row["added_functions"]))
    for row in proof["inputs"]:
        before=A.decode(read(row["before"]));after=A.decode(read(row["after"]))
        forward=A.decode(A.encode(before))
        for change in row["changes"]:
            parent=forward
            for key in change["path"][:-1]:parent=parent[key]
            key=change["path"][-1]
            A.need(A.same(parent[key],change["before"]),"exact complete original input field")
            parent[key]=change["after"]
        A.need(A.same(forward,after),"all input fields equal after exact declared pin changes")
        inverse=A.decode(A.encode(after))
        for change in reversed(row["changes"]):
            parent=inverse
            for key in change["path"][:-1]:parent=parent[key]
            key=change["path"][-1]
            A.need(A.same(parent[key],change["after"]),"exact complete successor input field")
            parent[key]=change["before"]
        A.need(A.same(inverse,before),"entire original input recovered with all other fields unchanged")
        inputs.append(dict(role=row["role"],before=row["before"],after=row["after"],
                           exact_changed_paths=[change["path"] for change in row["changes"]],
                           whole_forward_and_inverse=True))
    read(proof["shared_private"]);read(proof["shared_source"])
    original=A.decode(read(proof["original_diagnostic_derivation"]))
    A.need(A.same(original["complete_literal_edits"],proof["programs"][0]["literals"])
           and A.same(original["original"],proof["programs"][0]["before"])
           and A.same(original["candidate"],proof["programs"][0]["after"]),
           "original whole failure-retention derivation remains independently bound")
    for pin in proof["actual_failure_evidence"]:read(pin)
    for pin in proof["payload_files"]:read(pin)
    custody.stable()
    return dict(schema="heptatorch.bool-clone.explicit-cache.successor-source.v1",
        status="PASS_COMPLETE_BOOL_CACHE_SUCCESSOR_SOURCE_ONLY",complete_derivation=DERIVATION,
        complete_original_proof=proof,programs=programs,inputs=inputs,
        whole_dependencies=[required[name] for name in sorted(required)],
        actual_CPython=True,actual_Torch=False,actual_HIA=False,
        numerical_qualification=False,full_PyTorch_qualification=False)
