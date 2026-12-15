#!/usr/bin/env python3
"""New independent SOURCE gate for the durable diagonal60005 successor."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback

CANDIDATE = {"bytes":7403374,"sha256":"1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f"}
PARENT = {"bytes":7358521,"sha256":"ed53cd57c3806cf24de54abe94ca9caeebca480fac75ccd4458dd2824ceec9fb"}
MANIFEST = {"bytes":9654,"sha256":"1208cb4fde69bfe00d2f42866c602a670618abaf408240fb3d5957e719a9f5d9"}
PREFIX = "diagonal_backward60005_successor_v2"
NAME = "diagonal-backward60005-successor-v2"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",re.M)

def need(ok,message):
    if not ok:raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def signature(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def read(path,expected=None):
    path=Path(path).absolute();before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"canonical single-link input")
    with path.open("rb") as f:
        need(signature(os.fstat(f.fileno()))==signature(before),"opened exact input")
        raw=f.read();need(signature(os.fstat(f.fileno()))==signature(before),"unchanged input fd")
    need(signature(path.lstat())==signature(before) and len(raw)==before.st_size,"stable whole input")
    if expected is not None:
        actual=pin(raw);need(all(actual[k]==v for k,v in expected.items()),"exact complete input pin: "+str(path))
    return raw,dict(**pin(raw),physical=list(signature(before)))

def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with Path(path).open("xb") as f:f.write(raw)
    need(read(path)[0]==raw,"whole new report readback")
    return pin(raw)

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result

def functions(raw):
    matches=list(FUNCTION.finditer(raw));out={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(out)==len(re.findall(rb"^fn ",raw,re.M)),"all unique whole function bodies")
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--source-lock-sha256",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original -I -S -B Python gates")
    root=a.root.absolute();need(root.resolve(strict=True)==root,"canonical independent task root")
    out=a.output.absolute();need(out.parent.resolve(strict=True)==out.parent and not out.exists(),"fresh independent SOURCE output")
    lock_raw,_=read(root/"source-lock.json");need(hashlib.sha256(lock_raw).hexdigest()==a.source_lock_sha256,"entire explicit source lock")
    lock=json.loads(lock_raw);need(lock["schema"]=="heptatorch.diagonal60005.successor-source-lock.v2","new source lock identity")
    bound={}
    for relative,fact in lock["files"].items():
        q=Path(relative);need(not q.is_absolute() and str(q)==relative and ".." not in q.parts,"normalized frozen source path")
        raw,identity=read(root/q,fact);bound[relative]=(raw,identity)
    need("source_gate.py" in bound and read(Path(__file__))[0]==bound["source_gate.py"][0],"exact invoked controller source")
    runtime=bound["aggregate.hepta"][0];parent=bound["inputs/corrected2364.hepta"][0]
    need(all(pin(runtime)[k]==v for k,v in CANDIDATE.items()) and all(pin(parent)[k]==v for k,v in PARENT.items()),"exact new candidate and corrected parent")
    need(b"60005" not in parent and b"rankn_diagonal_backward60005_" not in parent,"new opcode and symbol namespace absent from full parent")
    old=functions(parent);new=functions(runtime);need(len(old)==2364 and len(new)==2379,"complete own source counts")
    need(all(new[k]==v for k,v in old.items() if k!="command"),"all2363 noncommand parent bodies unchanged")
    previous=new["rankn_diagonal_backward60005_previous_command"]
    need(previous.replace(b"fn rankn_diagonal_backward60005_previous_command(",b"fn command(",1)==old["command"],"full previous-command inverse")
    names=[m[1].decode() for m in FUNCTION.finditer(parent)]
    header=parent[:next(FUNCTION.finditer(parent)).start()]
    restored=header+b"".join(old["command"] if n=="command" else new[n] for n in names)
    need(restored==parent,"whole corrected parent inverse")
    for name,raw in ((n,v) for n,v in new.items() if n not in old or n=="command"):
        headers=re.findall(rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$",raw,re.M)
        need(headers and all(not h or len(h.split(b","))<=16 for h in headers),"new block parameter16 ceiling")
        authored=bound.get("authored/"+name+".hepta")
        need(authored is not None and authored[0]==raw,"all exact authored whole bodies")
    expected=bound["expected-manifest.json"][0]
    need(all(pin(expected)[k]==v for k,v in MANIFEST.items()),"full expected partition from independently frozen V8 port")
    ast_files=[]
    for relative,(raw,_) in bound.items():
        if relative.endswith(".py"):
            compile(raw,str(root/relative),"exec",dont_inherit=True,optimize=0);ast_files.append(relative)
    recipe=module(root/"qualification/cases.py","diagonal_successor_finite_coordinate_model")
    rows=recipe.cases();need(len(rows)==132,"all132 newly frozen public recipes")
    models=[]
    for sample in rows:
        output=recipe.expected_output(sample)
        value=recipe.snapshot(output,0)
        need(set(value)==set(recipe.FIELDS),"all17 independent model fields")
        models.append(dict(id=sample["id"],output_sha256=recipe.digest(output),counts=recipe.counts(sample)))
    out.mkdir()
    report=dict(schema="heptatorch.diagonal60005.successor-SOURCE.v2",status="STARTED",
        candidate=pin(runtime),parent=pin(parent),prior_local2379_source_inherited=False,
        argv=sys.argv,orig_argv=sys.orig_argv,python=sys.version,python_executable=sys.executable,
        typed_AST_files=ast_files,finite_recipes=len(rows),finite_plan_sha256=recipe.digest(rows),
        native_executed=False,Torch_executed=False,compiler_executed=False)
    try:
        save(out/"finite-inputs.json",rows);save(out/"finite-model-results.json",models)
        supervisor=module(root/"repository/tests/current_runtime_process.py","diagonal_original_source_supervisor")
        base=root/"repository/tools/current_runtime/integrated_is_set_to1317_v1"
        argv=[sys.executable,"-I","-S","-B",str(base/"partition_portable.py"),
            "--runtime",str(root/"aggregate.hepta"),"--rng",str(base/"rng03.hepta"),"--owners",str(base/"owners.hepta"),
            "--name",NAME,"--prefix",PREFIX,"--output",str(out/"partition")]
        processes=out/"process";processes.mkdir()
        receipt=supervisor.execute(argv,processes,120,cwd=root/"repository")
        report["original_SOURCE_process"]=receipt
        need(receipt.get("exit_code")==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
            and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),"complete original SOURCE child")
        actual,_=read(out/"partition/manifest.json",MANIFEST)
        need(actual==expected,"entire actual Python partition equals frozen independent expected manifest")
        partition=json.loads(read(out/"partition/partition.json")[0])
        need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["functions"]==2379
            and partition["blocks"]==25247 and partition["instructions"]==102837 and partition["units_planned"]==43
            and partition["complete_core_bodies_matched"]==2379 and not partition["compiler_executed"]
            and not partition["runtime_executed"],"new actual2379/43 SOURCE only")
        all_outputs={}
        for path in sorted((out/"partition").rglob("*")):
            if path.is_file():all_outputs[str(path.relative_to(out))]=read(path)[1]
        for relative,(raw,identity) in bound.items():
            fresh,again=read(root/relative);need(fresh==raw and again==identity,"all source bytes and physical identities remain unchanged")
        report.update(status="PASS_NEW_SOURCE_ONLY",functions=2379,blocks=25247,instructions=102837,
            units=43,planned_tools=44,planned_artifacts=135,unchanged_noncommand_parent_bodies=2363,
            complete_parent_inverse=True,partition=partition,outputs=all_outputs,all_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_NEW_SOURCE",traceback=traceback.format_exc());raise
    finally:
        report["inputs"]={k:v[1] for k,v in bound.items()}
        save(out/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","candidate","functions","blocks","instructions","units","finite_recipes","native_executed","Torch_executed")},sort_keys=True))

if __name__=="__main__":main()
