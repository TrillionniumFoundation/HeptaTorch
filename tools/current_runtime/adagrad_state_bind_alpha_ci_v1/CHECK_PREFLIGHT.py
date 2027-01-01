#!/usr/bin/env python3
"""One immutable Adagrad alpha compilation diagnostic; no tensor application."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
PREFIX="tools/current_runtime/adagrad_state_bind_alpha_ci_v1"
V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
FIXED=json.loads(r'''{"ORIGINAL_UNIT26.hepta":{"bytes":499523,"sha256":"d719feaa54c3cd50e01918d2b1d96c0b09686e27badcc47265ee742419b5ea4b","git_blob_sha":"cd973e901321b899b255c9fefd98710d88c93db8"},"ORIGINAL_ISOLATED_BIND.hepta":{"bytes":11206,"sha256":"7597f52db9e1c059141ac151013cfcc1d7f79d4a8cc948cbd163d01466d60da3","git_blob_sha":"86ec2f20f01836cee810a3f384e6ad6db2ee9b34"},"ORIGINAL_FOUR_PROBE_REPORT.json":{"bytes":4652,"sha256":"f5ee3340fcb150b5ec7daa36bb8a9f1e34811c0a793fd4289001070c8b5429a1","git_blob_sha":"137583785d58b4f1dd18418f6ea28cc8b95b4253"},"COMPLETE_ALPHA_RELATION.json":{"bytes":22167,"sha256":"5b4f0829b11abbb0e57b83edb6ff3976870b84282318e81721d40a897fa7fb92","git_blob_sha":"14d889d232a392fc60e2017d62d16a5d0e89c1ba"},"ORIGINAL_ADAGRAD_PROFILE.json":{"bytes":146024,"sha256":"66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7","git_blob_sha":"0b4d9da9d52c5248b4eff5d09ad9fec29058818e"},"ORIGINAL_ACTIVE_BUILDER.py":{"bytes":18797,"sha256":"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251","git_blob_sha":"77d5fc714399664c779bfbe48ccfeef88b343979"},"ORIGINAL_STACK_INSPECTOR.py":{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","git_blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6"}}''')
COMPILER={"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"}
ARCHIVE={"bytes":24122167,"sha256":"bef0014a2f8acbf7602eb8053dc185a2da450383aaae70d62fe35614dbdd81c9"}
WATCH={}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(v):raise ValueError("nonfinite JSON")
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def same(a,b,m):need(enc(a)==enc(b),m)
def relative(root,name):
    q=PurePosixPath(name)
    need(type(name)is str and q.as_posix()==name and not q.is_absolute()and ".."not in q.parts and "\\"not in name and "\0"not in name,"canonical relative path")
    return root.joinpath(*q.parts)
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary fixed input")
    return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None,watch=True):
    p=Path(os.path.abspath(p));before=physical(p)
    with p.open("rb")as f:b=f.read()
    need(physical(p)==before and len(b)==before[4],"stable whole EOF "+str(p));h=pin(b)
    if want:
        for k in("bytes","sha256","git_blob_sha"):
            if k in want:same(h[k],want[k],"fixed whole "+k+" "+str(p))
    row={"path":str(p),"content":h,"physical":before}
    if watch:
        need(str(p)not in WATCH or WATCH[str(p)]==row,"same exact input role")
        WATCH[str(p)]=row
    return b,row
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
    p.chmod(mode);raw,row=read(p,pin(b),False);need(raw==b,"entire output readback");return row
def recheck():
    for row in list(WATCH.values()):
        b,now=read(Path(row["path"]),row["content"]);same(now,row,"final complete input identity")
def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def once(raw,before,after):
    need(raw.count(before)==1,"unique full body");new=raw.replace(before,after,1)
    need(new.count(after)==1 and new.replace(after,before,1)==raw,"whole inverse");return new
def bind_checkout(a):
    repo=Path(os.path.abspath(a.repo));manifest=repo/PREFIX/"CHECKOUT_INPUTS.json"
    raw,_=read(manifest,{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});m=parse(raw)
    need(m["schema"]=="heptatorch.adagrad.alpha-ci.checkout-inputs.v1"and type(m["files"])is list,"exact manifest schema")
    need(len(m["files"])==m["file_count"] and len({x["path"]for x in m["files"]})==m["file_count"],"all unique checkout roles")
    for x in m["files"]:read(relative(repo,x["path"]),x)
    v6=[x for x in m["files"]if x["path"].startswith(V6+"/custody-v2/")]
    need(len(v6)==126 and sum("/part-"in x["path"]for x in v6)==123,"all original123 parts and3 complete indices")
    return repo,m,raw
def fixed_inputs(repo):
    return{n:read(repo/PREFIX/"frozen"/n,w)[0]for n,w in FIXED.items()}
def prepare_sources(repo):
    f=fixed_inputs(repo);relation=parse(f["COMPLETE_ALPHA_RELATION.json"]);profile=parse(f["ORIGINAL_ADAGRAD_PROFILE.json"])
    old,new=(relation[x]["text"].encode()for x in("before","after"))
    for side,b in(("before",old),("after",new)):
        same(pin(b),{k:relation[side][k]for k in("bytes","sha256","git_blob_sha")},"whole alpha body")
    ob,nb=(relation[k].encode()for k in("complete_before_block","complete_after_block"))
    need(once(old,ob,nb)==new and old.splitlines()[0]==new.splitlines()[0],"exact whole function alpha")
    need(re.sub(rb"\bcs\b",b"complete_s",re.sub(rb"\bck\b",b"complete_key",ob))==nb,"two exact local token replacements")
    need(old.count(b"block complete(")==1 and not re.search(rb"\bcomplete_s\b|\bcomplete_key\b",old),"fresh local names")
    def local_definitions(body):
        names=[]
        for line in body.decode().splitlines()[1:]:
            if line.startswith("block "):names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line))
            elif " = "in line:names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line.split(" = ")[0]))
        return names
    old_names,new_names=local_definitions(old),local_definitions(new)
    need(sorted({n for n in old_names if old_names.count(n)>1})==["ck","cs"]and len(new_names)==len(set(new_names)),"exact old duplicate identities and all repaired SSA names unique")
    original=f["ORIGINAL_UNIT26.hepta"];isolated=f["ORIGINAL_ISOLATED_BIND.hepta"]
    need(original.count(old)==isolated.count(old)==1,"same complete refused body in both actual original source roles")
    prior=parse(f["ORIGINAL_FOUR_PROBE_REPORT.json"])
    need(prior["case_count"]==4 and prior["refusals"]==["adagrad_public_state_bind_v1"]and len(prior["successes"])==3,"complete actual original four-body result")
    refused=[x for x in prior["cases"]if x["function"]=="adagrad_public_state_bind_v1"]
    need(len(refused)==1 and refused[0]["exit_code"]==2 and refused[0]["stdout"]["bytes"]==refused[0]["stderr"]["bytes"]==0 and refused[0]["stdout_EOF"]is True and refused[0]["stderr_EOF"]is True,"exact actual prior refused terminal")
    same(pin(isolated),{k:refused[0]["input"][k]for k in("bytes","sha256","git_blob_sha")},"entire original isolated input")
    same(profile["source_counts"],{"functions":4547,"blocks":44589,"instructions":210846,"units_planned":64},"original complete Adagrad profile")
    same({k:profile["files"]["source82/tools/current_runtime/source/units/scan3920v1_26.hepta"][k]for k in("bytes","sha256")},{k:pin(original)[k]for k in("bytes","sha256")},"whole unit from exact113 profile")
    builder=module(f["ORIGINAL_ACTIVE_BUILDER.py"],repo/PREFIX/"frozen/ORIGINAL_ACTIVE_BUILDER.py","_original_adagrad_builder")
    inspector=module(f["ORIGINAL_STACK_INSPECTOR.py"],repo/PREFIX/"frozen/ORIGINAL_STACK_INSPECTOR.py","_original_adagrad_inspector")
    same(builder.LIMITS,profile["original14_limits"],"all14 original caps exact")
    same(profile["toolchain"]["compiler"],COMPILER,"original precise MOV32 compiler")
    need(builder.COMPILER==COMPILER["sha256"]and builder.INSPECTOR==FIXED["ORIGINAL_STACK_INSPECTOR.py"]["sha256"],"original active builder identities")
    cases=[]
    for name,before in(("isolated",isolated),("whole-unit26",original)):
        after=once(before,old,new);bp,ap=(builder.parse_source(x,unit=True)for x in(before,after))
        need(bp["signatures"]==ap["signatures"],"all original public/import byte signatures")
        same(bp["exports"],ap["exports"],"all original exports")
        same({k:sorted(v)for k,v in bp["calls"].items()},{k:sorted(v)for k,v in ap["calls"].items()},"all original complete call edges")
        need(set(bp["definitions"])==set(ap["definitions"]),"all full body names")
        for n,v in bp["definitions"].items():need(ap["definitions"][n]==(new if n==relation["function"]else v),"all original other function bodies")
        for k in("functions","blocks","instructions"):need(bp[k]==ap[k],"all operation/block/function populations")
        cases.append({"name":name,"before":pin(before),"after":pin(after),"body":after,"source_counts":{k:ap[k]for k in("functions","blocks","instructions")},"declarations":len(ap["signatures"])})
    return f,profile,builder,inspector,cases

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repo","root"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--manifest-bytes",type=int,required=True);ap.add_argument("--manifest-sha256",required=True)
    ap.add_argument("--head",required=True);a=ap.parse_args()
    start=time.monotonic();cpu0=resource.getrusage(resource.RUSAGE_SELF);child0=resource.getrusage(resource.RUSAGE_CHILDREN)
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"original bounded preflight")
    need(os.uname().sysname=="Linux"and os.uname().machine=="x86_64"and sys.maxsize==(1<<63)-1,"exact Linux x86_64 host")
    signal.alarm(90);root=Path(os.path.abspath(a.root));out=root/"control-preflight";out.mkdir(parents=True,exist_ok=False)
    report={"schema":"heptatorch.adagrad.alpha-ci.control-preflight.v1","status":"FAIL","native_executed":False,"Torch_executed":False,"HIA_VM_executed":False}
    try:
        repo,m,raw=bind_checkout(a);f,p,b,i,cases=prepare_sources(repo)
        python=[]
        for row in m["files"]:
            if row["path"].endswith(".py"):
                source,_=read(relative(repo,row["path"]),row);ast.parse(source,filename=row["path"]);compile(source,row["path"],"exec",dont_inherit=True,optimize=0);python.append(row["path"])
        workflow_path=repo/".github/workflows/heptatorch-adagrad-state-bind-alpha-once-v1.yml"
        actual,_=read(workflow_path);template,_=read(repo/PREFIX/"WORKFLOW_TEMPLATE.json")
        need(b"__MANIFEST_BYTES__"in template and b"__MANIFEST_SHA256__"in template,"explicit manifest placeholders")
        expected=template.replace(b"__MANIFEST_BYTES__",str(a.manifest_bytes).encode()).replace(b"__MANIFEST_SHA256__",a.manifest_sha256.encode())
        need(expected==actual,"entire actual workflow equals fixed template with only exact manifest binding")
        w=parse(actual)
        same(w["on"],{"push":{"branches":["main"],"paths":[PREFIX+"/TRIGGER.json"]}},"only exact push trigger; no scheduled or duplicate dispatch")
        same(w["permissions"],{"actions":"read","contents":"read"},"no Git ref or blob mutation permission")
        need(w["concurrency"]["cancel-in-progress"]is False and set(w["jobs"])=={"alpha"},"independent once job")
        job=w["jobs"]["alpha"]
        need(job["if"]=="\u0024{{ github.repository == 'TrillionniumFoundation/HeptaTorch' && github.event_name == 'push' && github.run_attempt == 1 }}"and job["runs-on"]=="ubuntu-24.04","one same-head first push attempt")
        shells=[]
        for step in job["steps"]:
            if "run"in step:
                s=step["run"].encode();result=subprocess.run(["/usr/bin/bash","-n"],input=s,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
                need(result.returncode==0 and not result.stdout and not result.stderr,"actual complete Bash syntax "+step["name"])
                shells.append({"name":step["name"],"source":pin(s),"exit_code":result.returncode,"stdout_EOF":True,"stderr_EOF":True})
        head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
        need(head.returncode==0 and not head.stderr and head.stdout.decode()==a.head+"\n"and re.fullmatch(r"[0-9a-f]{40}",a.head),"complete actual checked out head")
        for x in cases:put(out/(x["name"]+".hepta"),x["body"])
        recheck()
        c1=resource.getrusage(resource.RUSAGE_SELF);ch1=resource.getrusage(resource.RUSAGE_CHILDREN)
        total=(c1.ru_utime-cpu0.ru_utime)+(c1.ru_stime-cpu0.ru_stime)+(ch1.ru_utime-child0.ru_utime)+(ch1.ru_stime-child0.ru_stime)
        need(total<=60 and time.monotonic()-start<=90,"actual original preflight limits")
        report.update(status="PASS_FIXED_CHECKOUT_ALPHA_SOURCE_PYTHON_JSON_AND_BASH",head=a.head,manifest=pin(raw),checked_files=m["file_count"],python_sources=python,shells=shells,workflow=pin(actual),source_cases=[{k:v for k,v in x.items()if k!="body"}for x in cases],original14_limits=p["original14_limits"],all_input_final_whole_reads=True,inputs=list(WATCH.values()),CPU_seconds=total,wall_seconds=time.monotonic()-start)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),wall_seconds=time.monotonic()-start)
    finally:
        put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
