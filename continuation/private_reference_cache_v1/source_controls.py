#!/usr/bin/env python3
"""Actual file SOURCE controls for the explicit private cache, with no Torch or HIA."""
import ast
import copy
import json
import os
from pathlib import Path
import stat
import sys
import types
PRIVATE = json.loads("{\"path\":\"continuation/private_reference_cache_v1/private_reference.py\",\"blob_sha\":\"ad322ccd68ea9a246f8b9c735e0cea3648f50fe8\",\"bytes\":11370,\"sha256\":\"8f8bc97122579c0ae52155c775e8873d818ab040df1bbf16a4841321fc333e7f\"}")
SCHEMA="heptatorch.private-reference.explicit-cache-source.v1"
STATUS="PASS_ACTUAL_PRIVATE_CACHE_DECLARATION_SOURCE_ONLY"
BASE={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
NAMES=[
 "fresh-owned-private-cache","per-output-cache-separation","cache-content-does-not-change-directory-identity",
 "relative-output-refused","parent-traversal-output-refused","output-symlink-refused","writable-output-refused",
 "preexisting-cache-directory-refused","preexisting-cache-file-refused","preexisting-cache-symlink-refused",
 "cache-mode-change-refused","cache-replacement-refused","cache-symlink-replacement-refused",
 "wrong-output-refused","changed-declaration-bytes-refused","same-value-declaration-types-refused",
 "declared-extra-environment-refused","declared-wrong-cache-refused",
 "original-exact-process-guard-positive","undeclared-environment-refused",
 "wrong-actual-cache-path-refused","changed-original-environment-value-refused",
 "changed-process-identity-refused","different-receipt-process-refused"]
STAT_FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
DIR_FIELDS=("st_dev","st_ino","st_mode","st_uid","st_gid")


def load_private(A,custody,root):
    raw=custody.read(A.relative(root,PRIVATE["path"]),PRIVATE,1<<20)
    C=types.ModuleType("common")
    C.need,C.identity,C.decode=A.need,A.identity,A.decode
    C.save=lambda path,value:A.put(path,A.encode(value))
    marker=object();previous=sys.modules.get("common",marker);sys.modules["common"]=C
    try:P=A.load_module(raw,root/PRIVATE["path"],"_private_cache_actual_source")
    finally:
        if previous is marker:del sys.modules["common"]
        else:sys.modules["common"]=previous
    A.need(P.C is C,"exact complete private module with SOURCE-only physical adapter")
    tree=ast.parse(raw.decode("utf-8"),filename=PRIVATE["path"])
    begin=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="begin")
    matches=[n for n in ast.walk(begin) if isinstance(n,ast.Call)
        and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
        and n.func.value.id=="C" and n.func.attr=="need" and len(n.args)==2
        and isinstance(n.args[1],ast.Constant)
        and n.args[1].value=="complete process identity and only explicit environment updates"]
    A.need(len(matches)==1,"one exact original final process guard expression")
    expression=compile(ast.Expression(matches[0].args[0]),PRIVATE["path"],"eval",dont_inherit=True,optimize=0)
    return P,expression


def inventory(A,output):
    rows=[];directories=[]
    for path in sorted(output.rglob("*"),key=lambda p:p.as_posix()):
        if path==output/"report.json":continue
        first=path.lstat()
        A.need(not stat.S_ISLNK(first.st_mode),"no retained SOURCE fixture symlink")
        if stat.S_ISDIR(first.st_mode):
            directories.append(dict(path=path.relative_to(output).as_posix(),
                stat={n:str(getattr(first,n)) for n in DIR_FIELDS}))
            continue
        A.need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and first.st_size<=1<<20,
               "complete bounded regular SOURCE fixture")
        raw=path.read_bytes();last=path.lstat()
        before={n:str(getattr(first,n)) for n in STAT_FIELDS}
        after={n:str(getattr(last,n)) for n in STAT_FIELDS}
        A.need(before==after and len(raw)==last.st_size,"stable complete SOURCE fixture read")
        rows.append(dict(path=path.relative_to(output).as_posix(),identity=A.identity(raw),stat=after))
    return dict(files=rows,directories=directories)


def read_source(A,custody,repository,output):
    root=Path(repository).absolute();output=Path(output).absolute()
    A.no_links(root);A.no_links(output)
    P,expression=load_private(A,custody,root)
    raw=custody.read(output/"report.json",limit=4<<20);value=A.decode(raw)
    A.need(value["schema"]==SCHEMA and value["status"]==STATUS and A.same(value["private_program"],PRIVATE)
        and value["actual_CPython"] is True and value["actual_file_IO"] is True
        and value["actual_Torch"] is value["actual_HIA"] is value["native_qualification"] is False
        and value["synthetic_process_fixtures_only"] is True
        and type(value["control_count"]) is int and value["control_count"]==len(value["controls"])==24
        and type(value["positive_count"]) is int and value["positive_count"]==4
        and type(value["rejection_count"]) is int and value["rejection_count"]==20
        and [r["name"] for r in value["controls"]]==NAMES
        and all(r["status"]=="PASS" for r in value["controls"])
        and value["environment_before"]==value["environment_after"]
        and type(value["same_value_type_variants"]) is int and value["same_value_type_variants"]==5,
        "whole explicit-cache SOURCE report, without reference qualification")
    for row in value["controls"]:
        saved=A.decode(custody.read(output/"controls"/(row["name"]+".json"),limit=1<<20))
        A.need(A.same(saved,row),"every complete original cache SOURCE control result")
    A.need(A.same(inventory(A,output),value["complete_output_inventory"]),
           "entire retained cache SOURCE file and directory inventory")
    custody.stable()
    return dict(report=dict(path=str(output/"report.json"),**A.identity(raw)),value=value,
                complete_output_inventory=value["complete_output_inventory"],
                actual_Torch=False,actual_HIA=False,native_qualification=False)


def run_source(A,custody,repository,output):
    A.need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
        and sys.flags.isolated==1 and sys.flags.no_site==1 and sys.flags.dont_write_bytecode==1
        and sys.flags.optimize==0 and __debug__,"actual isolated CPython3.12 cache SOURCE")
    root=Path(repository).absolute();output=Path(output).absolute()
    A.no_links(root);A.no_links(output.parent)
    A.need(root.resolve(strict=True)==root and not output.exists() and not output.is_symlink()
        and not output.is_relative_to(root),"fresh external cache SOURCE output")
    output.mkdir(mode=0o700);(output/"controls").mkdir(mode=0o700)
    before=dict(os.environ)
    A.need("torch" not in sys.modules,"cache SOURCE imports no Torch")
    P,guard=load_private(A,custody,root)
    initial=dict(schema="EXPLICIT_SYNTHETIC_SOURCE_PROCESS_FIXTURE",pid=17,ppid=11,
        environment=dict(BASE),argv=["source-fixture"],nested=[True,3])
    controls=[]
    def record(name,detail):
        row=dict(name=name,status="PASS",detail=detail)
        A.put(output/"controls"/(name+".json"),A.encode(row));controls.append(row)
    def refusal(name,operation):
        try:operation()
        except ValueError as error:
            record(name,dict(error_type=type(error).__name__,error_message=str(error)))
        else:raise ValueError("SOURCE refusal did not reach the strict cache validator: "+name)
    def fixture(name,create=False):
        directory=output/name;directory.mkdir(mode=0o700)
        (directory/"private-reference-custody").mkdir(mode=0o700)
        if not create:return directory
        declaration,pin=P.prepare_cache(directory,copy.deepcopy(initial))
        raw=(directory/"private-reference-custody"/P.CACHE_DECLARATION).read_bytes()
        A.need(P.cache_same(P.verify_cache_declaration(directory,initial,raw,pin),declaration),
               "whole positive physical cache fixture")
        return directory,declaration,pin,raw

    area,declaration,pin,raw=fixture("positive",True)
    A.need(P.environment_updates(area)==dict(P.ENVIRONMENT_UPDATES,
        TORCHINDUCTOR_CACHE_DIR=str(area/"private-torchinductor-cache"))
        and len(P.environment_updates(area))==5,"all and only five explicit updates")
    record(NAMES[0],dict(declaration=declaration,whole_declaration=pin))
    second,other,other_pin,other_raw=fixture("second-positive",True)
    A.need(declaration["directory"]["path"]!=other["directory"]["path"]
        and declaration["directory"]["st_ino"]!=other["directory"]["st_ino"],
        "two separately created output cache directories")
    record(NAMES[1],dict(first=declaration["directory"],second=other["directory"]))
    A.put(area/P.CACHE_NAME/"source-only-content.txt",b"explicit SOURCE cache content\n")
    A.need(P.verify_cache_declaration(area,initial,raw,pin)==declaration,
           "cache contents may grow while stable directory identity is unchanged")
    record(NAMES[2],dict(directory=P.cache_identity(area),contents_qualification=False))
    refusal(NAMES[3],lambda:P.environment_updates(Path("relative-output")))
    refusal(NAMES[4],lambda:P.environment_updates(area/".."/"elsewhere"))
    alias=output/"output-alias";alias.symlink_to(area,target_is_directory=True)
    try:refusal(NAMES[5],lambda:P.canonical_output(alias))
    finally:alias.unlink()
    writable=fixture("writable-output");writable.chmod(0o777)
    try:refusal(NAMES[6],lambda:P.canonical_output(writable))
    finally:writable.chmod(0o700)
    existing=fixture("existing-directory");(existing/P.CACHE_NAME).mkdir(mode=0o700)
    refusal(NAMES[7],lambda:P.prepare_cache(existing,initial))
    existing_file=fixture("existing-file")
    A.put(existing_file/P.CACHE_NAME,b"original SOURCE refusal fixture\n")
    refusal(NAMES[8],lambda:P.prepare_cache(existing_file,initial))
    existing_link=fixture("existing-link");(existing_link/P.CACHE_NAME).symlink_to(area/P.CACHE_NAME,target_is_directory=True)
    try:refusal(NAMES[9],lambda:P.prepare_cache(existing_link,initial))
    finally:(existing_link/P.CACHE_NAME).unlink()
    cache=area/P.CACHE_NAME;cache.chmod(0o755)
    try:refusal(NAMES[10],lambda:P.verify_cache_declaration(area,initial,raw,pin))
    finally:cache.chmod(0o700)
    moved=area/"detached-original-cache";cache.rename(moved);cache.mkdir(mode=0o700)
    try:refusal(NAMES[11],lambda:P.verify_cache_declaration(area,initial,raw,pin))
    finally:cache.rmdir();moved.rename(cache)
    cache.rename(moved);cache.symlink_to(moved,target_is_directory=True)
    try:refusal(NAMES[12],lambda:P.verify_cache_declaration(area,initial,raw,pin))
    finally:cache.unlink();moved.rename(cache)
    refusal(NAMES[13],lambda:P.verify_cache_declaration(second,initial,raw,pin))
    refusal(NAMES[14],lambda:P.verify_cache_declaration(area,initial,raw+b" ",pin))

    variants=[]
    mutations=[("declared-before-import-type",("created_before_Torch_import",),1),
        ("initial-pid-type",("initial_process","pid"),17.0),
        ("initial-nested-bool-type",("initial_process","nested",0),1),
        ("initial-nested-int-type",("initial_process","nested",1),3.0)]
    for label,path,replacement in mutations:
        changed=A.decode(A.encode(declaration));target=changed
        for part in path[:-1]:target=target[part]
        target[path[-1]]=replacement;changed_raw=A.encode(changed)
        try:P.verify_cache_declaration(area,initial,changed_raw,A.identity(changed_raw))
        except ValueError as error:variants.append(dict(name=label,error=str(error)))
        else:raise ValueError("same-value declaration type was accepted")
    changed_pin=dict(pin,bytes=float(pin["bytes"]))
    try:P.verify_cache_declaration(area,initial,raw,changed_pin)
    except ValueError as error:variants.append(dict(name="identity-bytes-type",error=str(error)))
    else:raise ValueError("same-value identity type was accepted")
    A.need(len(variants)==5,"all five independent same-value type refusals")
    record(NAMES[15],dict(variants=variants))
    changed=A.decode(A.encode(declaration));changed["environment_updates"]["UNDECLARED_SOURCE_ONLY"]="x"
    changed_raw=A.encode(changed)
    refusal(NAMES[16],lambda:P.verify_cache_declaration(area,initial,changed_raw,A.identity(changed_raw)))
    changed=A.decode(A.encode(declaration));changed["environment_updates"]["TORCHINDUCTOR_CACHE_DIR"]=str(second/P.CACHE_NAME)
    changed_raw=A.encode(changed)
    refusal(NAMES[17],lambda:P.verify_cache_declaration(area,initial,changed_raw,A.identity(changed_raw)))

    actual=dict(initial,environment=dict(initial["environment"],**P.environment_updates(area)))
    def exact_process(observed,receipt):
        namespace=dict(P.__dict__,initial=initial,actual=observed,receipt={"actual_process":receipt},output=area)
        P.C.need(eval(guard,namespace,namespace),"complete process identity and only explicit environment updates")
    exact_process(copy.deepcopy(actual),copy.deepcopy(actual))
    record(NAMES[18],dict(exact_original_begin_predicate=True,synthetic_process_fixture=True,
                          explicit_environment_updates=P.environment_updates(area)))
    changed=copy.deepcopy(actual);changed["environment"]["UNDECLARED_SOURCE_ONLY"]="x"
    refusal(NAMES[19],lambda:exact_process(changed,copy.deepcopy(changed)))
    changed=copy.deepcopy(actual);changed["environment"]["TORCHINDUCTOR_CACHE_DIR"]=str(second/P.CACHE_NAME)
    refusal(NAMES[20],lambda:exact_process(changed,copy.deepcopy(changed)))
    changed=copy.deepcopy(actual);changed["environment"]["OMP_NUM_THREADS"]="2"
    refusal(NAMES[21],lambda:exact_process(changed,copy.deepcopy(changed)))
    changed=copy.deepcopy(actual);changed["pid"]+=1
    refusal(NAMES[22],lambda:exact_process(changed,copy.deepcopy(changed)))
    receipt=copy.deepcopy(actual);receipt["ppid"]+=1
    refusal(NAMES[23],lambda:exact_process(actual,receipt))
    A.need([row["name"] for row in controls]==NAMES and len(controls)==24,"all exact physical and original-predicate controls")
    after=dict(os.environ)
    A.need(after==before and "torch" not in sys.modules,"SOURCE does not alter environment or import Torch")
    report=dict(schema=SCHEMA,status=STATUS,private_program=PRIVATE,control_count=24,controls=controls,
        positive_count=4,rejection_count=20,same_value_type_variants=5,actual_CPython=True,actual_file_IO=True,synthetic_process_fixtures_only=True,
        actual_Torch=False,actual_HIA=False,native_qualification=False,environment_before=before,
        environment_after=after,complete_output_inventory=inventory(A,output))
    A.put(output/"report.json",A.encode(report))
    return read_source(A,custody,root,output)
