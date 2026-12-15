#!/usr/bin/env python3
"""Independent, source-only final validation of the default270 outer entry.

No native, Torch, compiler, linker, SOURCE producer, CI or reference executes.
The only subprocesses parse shell text with bash -n.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import traceback
from types import SimpleNamespace
import yaml

def need(value, why):
    if not value:
        raise AssertionError(why)

def pin(raw):
    if isinstance(raw, str):
        raw=raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def words(st):
    return [st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_nlink,st.st_mtime_ns,st.st_ctime_ns]

def read(path):
    path=path.absolute()
    need(path.resolve(strict=True)==path, "canonical input "+str(path))
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1, "regular single-link input")
    with path.open("rb") as f:
        need(words(os.fstat(f.fileno()))==words(before),"same fd")
        raw=f.read()
        need(words(os.fstat(f.fileno()))==words(before),"stable fd")
    need(words(path.lstat())==words(before) and len(raw)==before.st_size,"stable whole input")
    return raw,dict(pin(raw),path=str(path),physical=words(before))

def whole(record):
    if isinstance(record,str):
        return record
    body=record["text"]
    need(pin(body)=={k:record[k] for k in ("bytes","sha256","git_blob_sha1")},"full inline whole identity")
    return body

def inverse(item, label):
    before, after=whole(item["before"]),whole(item["after"])
    out=before
    for change in item["edits"]:
        need(out.count(change["before"])==change["count"],label+" forward exact count")
        out=out.replace(change["before"],change["after"])
    need(out==after,label+" forward complete bytes")
    for change in reversed(item["edits"]):
        need(out.count(change["after"])==change["count"],label+" reverse exact count")
        out=out.replace(change["after"],change["before"])
    need(out==before,label+" reverse complete bytes")
    return dict(before=pin(before),after=pin(after),edits=len(item["edits"]),complete_forward_reverse=True)

def functions(text):
    lines=text.splitlines(keepends=True)
    result={}
    for node in ast.parse(text).body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            need(node.name not in result,"unique top-level helper")
            result[node.name]="".join(lines[node.lineno-1:node.end_lineno])
    return result

def mapping_fixture(text):
    tree=ast.parse(text)
    fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="old_source_record")
    ns={"core":SimpleNamespace(stat=stat)}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),"<isolated physical-order projection>","exec"),ns)
    raw=dict(bytes=67,sha256="a"*64,git_blob_sha1="b"*40,
             physical=[11,13,67,stat.S_IFREG|0o640,1,1700000000000000001,1700000000000000003])
    expected=dict(bytes=67,sha256="a"*64,git_blob_sha1="b"*40,mode=0o640,
                  physical=[11,13,stat.S_IFREG|0o640,67,1700000000000000001,1700000000000000003,1])
    need(ns["old_source_record"](raw)==expected,"exact seven metadata words and mode")
    index={0:0,1:1,2:3,3:2,4:6,5:4,6:5}
    for i in range(7):
        changed=json.loads(json.dumps(raw))
        changed["physical"][i]+=1
        got=ns["old_source_record"](changed)
        want=json.loads(json.dumps(expected))
        want["physical"][index[i]]+=1
        if i==3: want["mode"]=stat.S_IMODE(changed["physical"][3])
        need(got==want,"no metadata word omitted or rounded "+str(i))
    return dict(realistic_nanosecond_words=True,exact_positive=1,independent_word_changes=7,
                product_source_imported=False)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True)
    ap.add_argument("--review",type=Path,required=True)
    ap.add_argument("--materialization",type=Path,required=True)
    ap.add_argument("--initial",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    result=dict(schema="heptatorch.default270.outer-final-static-result.v1",status="RUNNING",
                native_executed=False,Torch_executed=False,compiler_executed=False,
                SOURCE_producer_executed=False,CI_started=False,old64866_replayed=False)
    all_reads={}
    try:
        repository=a.repository.absolute()
        need(repository.resolve(strict=True)==repository,"actual fresh canonical checkout")
        review_raw,all_reads["review"]=read(a.review)
        review=json.loads(review_raw)
        initial_raw,all_reads["initial"]=read(a.initial)
        initial=json.loads(initial_raw)
        material_raw,all_reads["materialization"]=read(a.materialization)
        material=json.loads(material_raw)
        need(material["status"]=="PASS_FINAL_170_SOURCE_MATERIALIZATION"
             and material["destination"]==str(repository)
             and len(material["records"])==170,"entire final checkout actual materialization")
        outer="tools/ci/public_sgd_default270_run_v1"
        adapter="tools/ci/public_sgd_default270_v1"
        workflow_name=".github/workflows/public-sgd-default270-v1.yml"
        config=json.loads(review["files"]["config.json"]["text"])
        expected=dict(config["repository_inputs"])
        for name,wanted in config["files"].items():
            expected[outer+"/"+name]=wanted
        expected[outer+"/config.json"]=pin(whole(review["files"]["config.json"]))
        expected[workflow_name]=pin(whole(review["files"]["workflow.yml"]))
        need(len(expected)==config["complete_fixed_input_count"]==170
             and len(config["repository_inputs"])==162 and len(config["files"])==6,
             "complete noncircular 162+6+1+1 census")
        need(initial["source_count"]==170 and set(initial["complete_records"])==set(expected)
             and initial["native_executed"] is False and initial["Torch_executed"] is False,
             "whole actual initial source proof")
        current={}
        python_names=[]
        for name,wanted in sorted(expected.items()):
            raw,record=read(repository/name)
            need(pin(raw)==wanted,"full source pin "+name)
            need(record==initial["complete_records"][name],"actual full seven-word initial identity "+name)
            need(material["records"][name]["after"]==wanted
                 and material["records"][name]["new_physical"]==record["physical"],
                 "materialization actual physical identity "+name)
            current[name]=record
            if name.endswith(".py"):
                ast.parse(raw,filename=name)
                compile(raw,name,"exec",dont_inherit=True,optimize=0)
                python_names.append(name)
        need(python_names==initial["Python_AST_and_compile_only"] and len(python_names)==109,
             "all109 actual complete Python source bodies")
        for name,record in review["files"].items():
            role=workflow_name if name=="workflow.yml" else outer+"/"+name
            need(read(repository/role)[0]==whole(record).encode(),"final8 whole source "+name)
        adapter_names={n for n in expected if n.startswith(adapter+"/")}
        need(len(adapter_names)==16,"frozen exact16 adapter")
        actual_adapter={p.relative_to(repository).as_posix() for p in (repository/adapter).rglob("*") if p.is_file()}
        need(actual_adapter==adapter_names,"complete untouched sixteen-member directory")
        before_helpers=functions((repository/adapter/"entry.py").read_text())
        current_helpers=functions(review["files"]["core.py"]["text"])
        helpers=["need","pin","identity","stable","put","encode","load"]
        need(all(current_helpers[n]==before_helpers[n] for n in helpers),"seven entire original input helpers unchanged")
        inverses={}
        inverses["workflow19"]=inverse(review["whole_workflow_derivation"],"parent workflow")
        inverses["core_population"]=inverse(review["core_population_delta"],"exact16 census")
        final_delta=review["final_safety_derivation"]
        inverses["supervisor4"]=inverse(final_delta["supervise"],"supervisor stable report and actual PY")
        inverses["workflow_config9"]=inverse(final_delta["workflow"],"config nine complete occurrences")
        need(whole(final_delta["supervise"]["after"])==review["files"]["supervise.py"]["text"],"final supervisor endpoint")
        need(whole(review["whole_workflow_derivation"]["after"])==whole(final_delta["workflow"]["before"]),"workflow full chain")
        need(whole(final_delta["workflow"]["after"])==review["files"]["workflow.yml"]["text"],"final workflow endpoint")
        cb,ca=json.loads(whole(final_delta["config"]["before"])),json.loads(whole(final_delta["config"]["after"]))
        replaced=ca["files"]["supervise.py"]
        ca["files"]["supervise.py"]=cb["files"]["supervise.py"]
        need(ca==cb and replaced==pin(review["files"]["supervise.py"]["text"]),"config only whole supervisor pin")
        need(whole(final_delta["config"]["after"])==review["files"]["config.json"]["text"],"final config endpoint")
        oldworkflow=yaml.load(whole(review["whole_workflow_derivation"]["before"]),Loader=yaml.BaseLoader)
        workflow=yaml.load(review["files"]["workflow.yml"]["text"],Loader=yaml.BaseLoader)
        need(set(workflow)=={"name","on","permissions","concurrency","jobs"}
             and set(workflow["on"])=={"push"}
             and workflow["on"]["push"]["branches"]==["codex/hia-native-20261210-closure"]
             and len(workflow["on"]["push"]["paths"])==170
             and set(workflow["on"]["push"]["paths"])==set(expected),"actual exact170 path trigger, no dispatch")
        need(workflow["permissions"]==oldworkflow["permissions"]=={"contents":"read"},"read-only exact permissions")
        need(workflow["concurrency"]["cancel-in-progress"]=="false"
             and oldworkflow["concurrency"]["cancel-in-progress"]=="false","original no active cancellation")
        need(len(workflow["jobs"])==len(oldworkflow["jobs"])==1,"one preserved bounded job")
        job=next(iter(workflow["jobs"].values())); oldjob=next(iter(oldworkflow["jobs"].values()))
        need({k:v for k,v in job.items() if k!="steps"}=={k:v for k,v in oldjob.items() if k!="steps"},
             "all original runner, timeout, environment and resource job fields")
        steps=job["steps"]; oldsteps=oldjob["steps"]
        need(len(steps)==21 and len(oldsteps)==20,"original20 with one additional frozen preparer")
        byid={s["id"]:s for s in steps if "id" in s}
        oldbyid={s["id"]:s for s in oldsteps if "id" in s}
        need(steps[0]==oldsteps[0],"exact checkout action/source with no credentials")
        old_prefix="inherited270-saved2090-ci"
        new_prefix="public-sgd-default270-ci"
        for name in ("source","first","second","pair","oracle"):
            need(byid[name]["run"]==oldbyid[name]["run"].replace(old_prefix,new_prefix),
                 "entire original "+name+" execution body only independent path prefix")
        need(byid["source"]["run"].startswith('mkdir "$RUNNER_TEMP/'+new_prefix+'/formal"'),
             "exact parent exists before actual SOURCE")
        need(byid["prepare"]["run"].count("8064e29b36fd9a9a15092dd14aac4410abc55aefa1dfbd9f49315a453b8d67e1")==1
             and byid["owned_prepare"]["run"].count("b94ef04b6e8b7bcf2f0df8d6f60287804728d583c207235ba37264d502360ed1")==1,
             "both original configs exact and unchanged")
        need("typed_saved2090_cold_v1/build.py" in byid["first"]["run"]
             and "typed_saved2090_cold_v1/build.py" in byid["second"]["run"],
             "two fresh actual frozen cold invocations")
        cfgsha=pin(review["files"]["config.json"]["text"])["sha256"]
        need(review["files"]["workflow.yml"]["text"].count(cfgsha)==9,"all exact final config literals")
        need("--phase execute" in byid["qualification"]["run"]
             and "--phase reread" in byid["after"]["run"]
             and "--phase after" in byid["after"]["run"]
             and "--phase before" in byid["before"]["run"],"one actual run plus complete pure/source postcheck")
        bash_rows=[]; inline_python=[]
        for index,step in enumerate(steps):
            if "run" not in step: continue
            body=step["run"]
            process=subprocess.run(["bash","-n"],input=body.encode(),capture_output=True,timeout=10)
            bash_rows.append(dict(index=index,name=step["name"],exit_code=process.returncode,
                                  stdout=process.stdout.decode(),stderr=process.stderr.decode(),source=pin(body)))
            need(process.returncode==0,"complete shell syntax "+step["name"])
            lines=body.splitlines()
            at=0
            while at<len(lines):
                match=re.search(r"<<['\\\"]?([A-Z][A-Z0-9_]*)['\\\"]?",lines[at])
                if match and "python" in lines[at]:
                    delimiter=match.group(1); start=at+1; at=start
                    while at<len(lines) and lines[at].strip()!=delimiter: at+=1
                    need(at<len(lines),"complete inline Python delimiter")
                    text="\n".join(lines[start:at])+"\n"
                    ast.parse(text,filename=step["name"]+":"+delimiter)
                    compile(text,step["name"]+":"+delimiter,"exec",dont_inherit=True,optimize=0)
                    inline_python.append(dict(step=step["name"],delimiter=delimiter,source=pin(text)))
                at+=1
        need(len(bash_rows)==17,"all17 actual shell-bearing steps")
        for name,text in ((n,review["files"][n]["text"]) for n in ("core.py","read_records.py","read_sources.py","supervise.py","verify_ci.py")):
            tree=ast.parse(text)
            forbidden=[]
            for node in ast.walk(tree):
                if isinstance(node,(ast.Assign,ast.AugAssign,ast.AnnAssign)):
                    targets=node.targets if isinstance(node,ast.Assign) else [node.target]
                    for target in targets:
                        if isinstance(target,ast.Attribute) and isinstance(target.value,ast.Name) and target.value.id=="sys" and target.attr in {"argv","orig_argv"}:
                            forbidden.append(target.attr)
            need(not forbidden,"no fabricated original execution metadata "+name)
        physical_projection=mapping_fixture(review["files"]["verify_ci.py"]["text"])
        need(config["scope"]==dict(original_cases=270,unchanged_consumers=267,migrated_SGD_consumers=3,
             original_steps_each=6,original_refusals=14,legacy_frames=281,original_SGD_queries=21,
             original_SGD_values=63,Version_exceptions_allowed=0),"unchanged strict finite mathematical scope")
        need(config["formal"]==dict(functions=2090,units=38,per_cold_processes=39,dual_cold_processes=78,artifacts=120)
             and config["process_timeout_seconds"]==1800 and config["minimum_free_bytes"]==512<<20,
             "original complete resource and build gates")
        for key in ("actual_new_native","actual_new_Torch","actual_new_qualification"):
            need(config[key] is None,"no fabricated future actual "+key)
        for name,record in current.items():
            need(read(repository/name)[1]==record,"whole final physical source reread "+name)
        result.update(status="PASS_DEFAULT270_COMPLETE_SOURCE_AND_WORKFLOW",source_count=170,
            repository_inputs=162,outer_files=8,original_adapter_files=16,generated_sources_pending=55,
            Python_AST=109,original_helper_bodies=helpers,whole_inverses=inverses,
            workflow_steps=21,bash_syntax=bash_rows,inline_python_AST=inline_python,
            physical_metadata_projection=physical_projection,original_scope=config["scope"],
            formal_scope=config["formal"],complete_inputs=current,
            whole_config=pin(review["files"]["config.json"]["text"]),
            workflow=pin(review["files"]["workflow.yml"]["text"]),
            final_fixed_input_identity_unchanged=True,
            actual_entry_runtime=None,actual_official_Torch=None,actual_native_image=None,
            qualification_scope="Source and workflow validation only; no new formal or numerical result.")
    except BaseException as exc:
        result.update(status="FAIL_DEFAULT270_COMPLETE_SOURCE_AND_WORKFLOW",
            error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()))
    result["original_readonly_inputs"]=all_reads
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    need(a.output.parent.resolve(strict=True)==a.output.parent and not os.path.lexists(a.output),"new result file")
    fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        os.fchmod(fd,0o600)
        at=0
        while at<len(raw):
            n=os.write(fd,raw[at:]); need(n>0,"whole result"); at+=n
        os.fsync(fd)
    finally: os.close(fd)
    need(read(a.output)[0]==raw,"whole actual result reread")
    print(json.dumps(dict(status=result["status"],result=pin(raw),source_count=result.get("source_count"),
                         Python_AST=result.get("Python_AST"),workflow_steps=result.get("workflow_steps"),
                         bash_syntax=len(result.get("bash_syntax",[])),error=result.get("error"),
                         native_executed=False,Torch_executed=False),sort_keys=True))
    return 0 if result["status"].startswith("PASS_") else 1

if __name__=="__main__":
    raise SystemExit(main())
