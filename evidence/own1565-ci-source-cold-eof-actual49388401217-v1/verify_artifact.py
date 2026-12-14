#!/usr/bin/env python3
"""Read an exact own1565 EOF CI artifact; never execute, extract, or modify its contents."""
import argparse, hashlib, json, os, pathlib, re, stat, struct, zipfile
CHUNK=262144
MAX_JSON=16777216
MAX_CENTRAL=16777216
BASE="/home/qq/heptatorch-work/20261210-96be4b2d"
PREFIX="pipeline/execution/independent-layout/"
Q=PREFIX+"HeptaTorch/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v3/"
S=PREFIX+"tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3/"
D=PREFIX+"independent-ci-own1565-cold/"
FROZEN_SHA="e8f6dd489495f8cb022c5a6586b6fb6d2024a9b9cb33734c0defc93e4a17ea73"
LOCK_SHA="68f6f59b286550ab1e03637125142bac9a0c53d03ca17a47461dd3cd6d31020c"
WORKFLOW=".github/workflows/own1565-ci-source-cold-v3-eof-v1.yml"

def need(ok,msg):
    if not ok: raise ValueError(msg)

def pairs(rows):
    out={}
    for k,v in rows:
        need(k not in out,"duplicate JSON key")
        out[k]=v
    return out

def decode(raw):
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def sig(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_uid,st.st_gid)

def relative(name):
    need(type(name) is str and name and not name.startswith("/") and "\0" not in name
         and all(p not in ("",".","..") for p in name.split("/")),"normalized relative member")
    return name

def local(path,expected=None,keep=True,cap=MAX_JSON):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single-link local file")
    if keep: need(before.st_size<=cap,"bounded complete local body")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(before.st_size).encode()+b"\0");parts=[];size=0
    with os.fdopen(fd,"rb",buffering=0) as stream:
        need(sig(os.fstat(stream.fileno()))==sig(before),"local opened identity")
        while True:
            raw=stream.read(CHUNK)
            if not raw: break
            size+=len(raw);sha.update(raw);git.update(raw)
            if keep: parts.append(raw)
        need(sig(os.fstat(stream.fileno()))==sig(before),"local EOF identity")
    need(sig(path.lstat())==sig(before) and size==before.st_size,"local complete stable input")
    row=dict(bytes=size,sha256=sha.hexdigest(),git_blob_sha1=git.hexdigest())
    if expected:
        for k in ("bytes","sha256","git_blob_sha1"):
            if k in expected: need(row[k]==expected[k],"local frozen "+k)
    return (b"".join(parts) if keep else None),row

def matching(actual,expected,label):
    for k in ("bytes","sha256","git_blob_sha1"):
        if k in expected: need(actual[k]==expected[k],label+" "+k)

def zip_gate(path):
    size=path.stat().st_size
    with path.open("rb",buffering=0) as stream:
        take=min(size,65557);stream.seek(size-take);tail=stream.read(take)
        pos=tail.rfind(b"PK\x05\x06")
        need(pos>=0 and len(tail)-pos>=22,"complete ZIP EOCD")
        _,disk,cd_disk,on_disk,entries,cd_size,cd_offset,comment=struct.unpack_from("<4s4H2LH",tail,pos)
        need(pos+22+comment==len(tail) and disk==cd_disk==0,"single disk full ZIP EOF")
        eocd=size-take+pos
        if entries==65535 or on_disk==65535 or cd_size==4294967295 or cd_offset==4294967295:
            need(eocd>=20,"ZIP64 locator")
            stream.seek(eocd-20);raw=stream.read(20)
            need(len(raw)==20,"full ZIP64 locator")
            tag,zdisk,zoff,disks=struct.unpack("<4sLQL",raw)
            need(tag==b"PK\x06\x07" and zdisk==0 and disks==1 and 0<=zoff<eocd-20,"one ZIP64 disk")
            stream.seek(zoff);raw=stream.read(56)
            need(len(raw)==56,"whole bounded ZIP64 prefix")
            z=struct.unpack("<4sQ2H2L4Q",raw)
            need(z[0]==b"PK\x06\x06" and 44<=z[1]<=4096 and zoff+12+z[1]==eocd-20 and z[4]==z[5]==0,"ZIP64 shape")
            on_disk,entries,cd_size,cd_offset=z[6:]
        need(0<entries<=32768 and entries==on_disk and 0<cd_size<=MAX_CENTRAL
             and cd_offset+cd_size<=eocd,"bounded entire central directory before ZipFile")
    return dict(entries=entries,central_bytes=cd_size,central_offset=cd_offset)

class Archive:
    def __init__(self,path,expected):
        self.path=path;self.before=sig(path.lstat())
        _,self.zip_pin=local(path,expected,keep=False)
        self.central=zip_gate(path);self.archive=zipfile.ZipFile(path,"r")
        self.entries={};self.pins={};self.directories=[];total=0
        infos=self.archive.infolist()
        need(len(infos)==self.central["entries"],"all original ZIP entries")
        for info in infos:
            name=info.filename
            if info.is_dir():
                relative(name[:-1]);self.directories.append(name);continue
            relative(name)
            need(name not in self.entries and not info.flag_bits&1
                 and info.compress_type in (0,8)
                 and stat.S_IFMT(info.external_attr>>16) in (0,stat.S_IFREG),"ordinary unique unencrypted ZIP member")
            need(info.file_size<=2147483648,"bounded complete original member")
            total+=info.file_size;need(total<=17179869184,"complete artifact extent cap")
            self.entries[name]=info
            sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");seen=0
            with self.archive.open(info) as source:
                while True:
                    raw=source.read(min(CHUNK,info.file_size-seen+1))
                    if not raw: break
                    need(seen+len(raw)<=info.file_size,"member extent before hashing")
                    seen+=len(raw);sha.update(raw);git.update(raw)
            need(seen==info.file_size,"complete member CRC and EOF")
            self.pins[name]=dict(bytes=seen,sha256=sha.hexdigest(),git_blob_sha1=git.hexdigest(),
                ZIP_CRC32=info.CRC,ZIP_mode=(info.external_attr>>16)&0o7777,
                compressed_bytes=info.compress_size,compression=info.compress_type)
        need(len(self.directories)==len(set(self.directories)),"unique ZIP directories")
        self.total=total
        need(sig(path.lstat())==self.before,"ZIP unchanged through entire member read")

    def raw(self,name,cap=MAX_JSON):
        name=relative(name);need(name in self.entries,"complete requested member: "+name)
        need(self.entries[name].file_size<=cap,"bounded semantic body: "+name)
        raw=self.archive.read(self.entries[name])
        matching(pin(raw),self.pins[name],"stable second complete member")
        return raw

    def json(self,name):
        return decode(self.raw(name))

    def check(self,name,expected):
        need(name in self.pins,"required complete member: "+name)
        matching(self.pins[name],expected,name)
        return {k:self.pins[name][k] for k in ("bytes","sha256","git_blob_sha1")}

    def census(self,prefix):
        return {name[len(prefix):] for name in self.pins if name.startswith(prefix)}

    def end(self):
        self.archive.close();need(sig(self.path.lstat())==self.before,"final original ZIP identity")

def absolute_member(name,python):
    if name==python: return None
    need(name.startswith(BASE+"/"),"original alias input scope")
    return PREFIX+relative(name[len(BASE)+1:])

def process_stage(A,name,expected):
    p="pipeline/execution/"+name+"/"
    request=A.json(p+"request.json")
    need(request==expected,"entire actual "+name+" command")
    raw=A.raw(p+"request.json");stdin=A.raw(p+"stdin.bin")
    need(stdin==request["stdin"].encode(),"entire actual stdin")
    terminal=A.json(p+"terminal.json");child=A.json(p+"child/terminal.json")
    before=A.json(p+"child/before.json");first=A.json(p+"child/first.json")
    launch=A.json(p+"launch-intent.json")
    need(terminal["exit_code"]==0 and not terminal["timed_out"] and not terminal["log_bound_exceeded"],"launcher original terminal0")
    for label in ("stdout","stderr"):
        row=terminal["streams"][label]
        need(row["EOF"] is True and row["fully_stored"] is True and row["bytes"]==A.pins[p+"start."+label]["bytes"],"original complete dual EOF")
        A.check(p+"start."+label,row["stored"])
    need(A.raw(p+"start.stderr")==b"","empty successful stage stderr")
    need(child["status"]=="PASS_ONE_INDEPENDENT_CI_CHILD" and child["child_started"] is True
         and child["child_exit_code"]==0 and not child["timed_out"],"actual child terminal0")
    matching(pin(raw),child["request"],"child whole request")
    need(child["exact_argv"]==[request["executable"],*request["args"]] and child["exact_stdin"]==pin(stdin),"child exact argv/stdin")
    need(before["wrapper_pid"]==first["wrapper_pid"]==child["wrapper_pid"]
         and first["child_pid"]==child["child_pid"],"same original wrapper and child")
    need(before["before"]==child["before"],"original before cgroup retained")
    memory=request["memory_max_bytes"]
    for row in (child["before"],child["after"]):
        f=row["files"]
        need(f["cpu.max"].split()==["100000","100000"] and f["memory.max"].strip()==str(memory)
             and f["memory.swap.max"].strip()=="0","actual resource fields")
    need(child["before"]["path"]==child["after"]["path"],"same actual cgroup")
    ev=lambda row:{s.split()[0]:int(s.split()[1]) for s in row["files"]["memory.events"].splitlines()}
    b,a=ev(child["before"]),ev(child["after"])
    need(set(a)==set(b) and child["memory_event_delta"]=={k:a[k]-b[k] for k in a},"all memory event deltas")
    need(child["memory_event_delta"].get("oom",0)==child["memory_event_delta"].get("oom_kill",0)==0,"no recorded OOM")
    need(set(map(int,child["after"]["files"]["cgroup.procs"].split()))=={child["wrapper_pid"]},"no remaining original child")
    props=launch["properties"]
    need(props["Type"]=="exec" and props["CPUQuota"]=="100%" and props["CPUQuotaPeriodSec"]=="100ms"
         and props["MemoryMax"]==str(memory) and props["MemorySwapMax"]=="0"
         and props["RuntimeMaxSec"]==str(request["timeout_seconds"])
         and props["KillMode"]=="control-group","complete recorded systemd resource request")
    matching(pin(raw),launch["source_request"],"launcher request pin")
    need(launch["retry_permitted"] is False and terminal["unit"]==launch["unit"],"same original unit and no replay")
    return dict(request=pin(raw),launcher=terminal,child=child)

def verify_source(A,frozen,payload,command):
    report=A.json(S+"report.json")
    need(A.json("pipeline/execution/SOURCE/start.stdout")==report,"SOURCE report/full stdout JSON equality")
    need(report["status"]=="PASS_OVERLAP_VJP1565_COMPLETE_STAGE_INVERSES_FIXED_PARSER_PARTITION_AND18_SOURCE_IDENTITIES_ONLY"
         and report["functions"]==1565 and report["source_sha256"]==frozen["candidate"]["sha256"]
         and report["source_bytes"]==frozen["candidate"]["bytes"]
         and report["source_contract_sha256"]==frozen["source_contract_sha256"]
         and report["source_build_contract_sha256"]==frozen["source_build_contract_sha256"],"complete SOURCE result identity")
    for k,v in frozen["source_counts"].items():need(report[k]==v,"full SOURCE denominator: "+k)
    for k in ("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_upstream_contract_qualified"):
        need(report[k] is False,"SOURCE execution boundary")
    need(report["all_inputs_unchanged"] is True and report["fixed_limits"]==frozen["limits"],"full SOURCE limits/input invariant")
    need(len(report["outputs"])==15,"all15 declared SOURCE outputs")
    names=set()
    for n,r in report["outputs"].items():
        need(r["path"]==BASE+"/"+S[len(PREFIX):]+relative(n),"SOURCE original path")
        A.check(S+n,r);names.add(n)
    part=A.json(S+"partition/manifest.json")
    need(part==frozen["expected_partition_manifest"],"all30 exact partition rows")
    for r in part["units"]:A.check(S+"partition/"+r["path"],r);names.add("partition/"+r["path"])
    A.check(S+"partition/runtime.hepta",frozen["candidate"]);names.add("partition/runtime.hepta")
    names.add("report.json")
    for n,r in payload["auxiliary_files"].items():A.check(S+n,r);names.add(n)
    need(len(names)==55 and A.census(S)==names,"complete55 SOURCE file census")
    need(A.census(Q)==set(frozen["source_files"]),"complete261 installed source census")
    for n,r in frozen["source_files"].items():A.check(Q+n,r)
    package=A.json(S+"package-source-manifest.json")
    need(len(package)==261 and len({r["path"] for r in package})==261,"complete package manifest")
    for r in package:
        e=frozen["source_files"][r["path"]]
        need(r["source_path"]==BASE+"/"+Q[len(PREFIX):]+r["path"],"package original source path")
        for k in ("bytes","sha256","git_blob_sha1","mode"):need(r[k]==e[k],"package endpoint "+k)
    regression=A.json(S+"block-parameter-regression.json")
    need(regression["fixed_parameter_limit"]==16
         and regression["refusal"]["message"]=="block exceeds parameter limit: rankn_overlap_view_vjp_fill"
         and regression["compiler_executed"] is False and regression["HIA_executed"] is False,"original17-parameter refusal")
    ids=A.json(S+"function-identities.json")
    need(len(ids)==len({r["name"] for r in ids})==1565
         and sum(r["unchanged"] for r in ids)==1547 and sum(r["added"] for r in ids)==10
         and sum(not r["unchanged"] and not r["added"] for r in ids)==8,"all1565 function identities")
    inventory=A.json(S+"input-inventory.json")
    external=[]
    for n,r in inventory.items():
        member=absolute_member(n,command["executable"])
        if member is None: external.append(dict(path=n,producer_identity=r))
        else:A.check(member,r)
    need(len(external)==1,"sole external SOURCE Python identity")
    return dict(report=report,files=sorted(names),inventory=inventory,external_Python=external[0])

def verify_cold(A,frozen):
    report=A.json(D+"build.json");units=frozen["expected_partition_manifest"]["units"]
    need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["functions"]==1565
         and report["source_sha256"]==frozen["candidate"]["sha256"] and report["units_planned"]==30
         and report["limits"]==frozen["limits"],"complete own cold report")
    for k in ("objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"):
        need(report[k] is False,"cold-only boundary")
    need(report["all_inputs_unchanged"] is True and report["compiler_sha256"]==frozen["compiler_sha256"]
         and report["linker_sha256"]==frozen["linker_sha256"],"full tools/input identity")
    names=[r["name"] for r in units];processes=report["processes"]
    need(len(names)==len(set(names))==len(report["units"])==30
         and [r["name"] for r in processes]==names+["link"],"30 fresh objects and31 ordered tools")
    files={"build.json","manifest.json","runtime.hepta","link.request.bin","link.stderr","heptatorch",
           "toolchain/stack-module-compiler","toolchain/stack-linker-session"}
    pieces=[b"HIACGS01",struct.pack("<3Q",30,4,0),b"step"]
    for i,(u,r) in enumerate(zip(units,report["units"])):
        name=u["name"];src=A.raw(D+name+".hepta");obj=A.raw(D+name+".o")
        need(r["name"]==name and r["source_sha256"]==u["sha256"]==pin(src)["sha256"],"exact ordered unit")
        need(pin(obj)["bytes"]==r["object_bytes"] and pin(obj)["sha256"]==r["object_sha256"],"whole fresh object")
        p=processes[i]
        need(p["input_bytes"]==len(src) and p["input_sha256"]==pin(src)["sha256"]
             and p["stdout_bytes"]==len(obj) and p["stdout_sha256"]==pin(obj)["sha256"],"whole compiler I/O")
        pieces.extend((struct.pack("<Q",len(obj)),obj));files.update({name+".hepta",name+".o",name+".stderr"})
    packet=b"".join(pieces)
    need(A.raw(D+"link.request.bin")==packet,"every exact linker packet byte")
    image=A.raw(D+"heptatorch")
    need(len(image)==report["native_bytes"] and pin(image)["sha256"]==report["native_sha256"],"whole produced ELF")
    p=processes[-1]
    need(p["input_bytes"]==len(packet) and p["input_sha256"]==pin(packet)["sha256"]
         and p["stdout_bytes"]==len(image) and p["stdout_sha256"]==pin(image)["sha256"],"complete linker I/O")
    for p in processes:
        need(p["started"] is True and p["exit_code"]==0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
             and not p.get("timed_out",False) and p["stderr_bytes"]==0 and p["stderr_sha256"]==pin(b"")["sha256"]
             and A.raw(D+p["name"]+".stderr")==b"","all31 complete original processes")
    need(A.census(D)==files and len(files)==98,"complete98 cold outputs")
    need(len(report["inputs"])==36,"all36 builder inputs")
    for n,r in report["inputs"].items():A.check(absolute_member(n,None),r)
    summary={k:report[k] for k in ("status","source_sha256","functions","units_planned","native_sha256")}
    summary["runtime_qualified"]=False
    need(A.json("pipeline/execution/cold/start.stdout")==summary,"complete cold stdout summary")
    need(report["stack"]["maximum_path_bytes"]<=frozen["limits"]["stack_path_bytes"],"original stack bound")
    A.check(D+"runtime.hepta",frozen["candidate"])
    need(A.json(D+"manifest.json")==frozen["expected_partition_manifest"],"cold manifest whole equality")
    A.check(D+"toolchain/stack-module-compiler",{"sha256":frozen["compiler_sha256"]})
    A.check(D+"toolchain/stack-linker-session",{"sha256":frozen["linker_sha256"]})
    return dict(report=report,files=sorted(files),ELF=pin(image),link_packet=pin(packet))

def verify_archive(A,source,head,run_id):
    lock_raw,lock_info=local(source/"stage-lock.json",{"sha256":LOCK_SHA})
    lock=decode(lock_raw)
    for n,r in lock["files"].items():local(source/relative(n),r,keep=False)
    frozen_raw,_=local(source/"frozen-original-inputs.json",{"sha256":FROZEN_SHA})
    frozen=decode(frozen_raw)
    d="pipeline/derivation/";record=A.json(d+"derivation.json")
    expected,_=local(source/"expected/derivation.json",{"sha256":lock["expected_derivation_sha256"]})
    need(A.raw(d+"derivation.json")==expected,"all exact offline-derived bytes")
    need(A.census(d)==set(record["files"])|{"derivation.json"},"complete derivation census")
    for n,r in record["files"].items():A.check(d+n,r)
    payload=A.json(d+"derived/source-payload.json");command=A.json(d+"derived/source-command.json")
    baseline=A.json(d+"actual-environment.json")
    need(A.raw(d+"actual-environment.json")==(source/"reviewed-environment/result.json").read_bytes(),"complete reviewed runtime original")
    result=A.json("pipeline/execution/result.json");pipeline=A.json("pipeline/result.json")
    need(result["status"]=="PASS_INDEPENDENT_CI_SOURCE_AND_COLD_ONLY"
         and pipeline["status"]=="PASS_INDEPENDENT_PRODUCT_V3_CI_SOURCE_AND_COLD_ONLY","complete independent pipeline results")
    for obj in (result,pipeline):
        need(obj["run"]["GITHUB_SHA"]==head and str(obj["run"]["GITHUB_RUN_ID"])==str(run_id)
             and str(obj["run"]["GITHUB_RUN_ATTEMPT"])=="1","exact original current CI run")
    need(result["source_files"]==261 and result["fresh_object_count"]==30 and result["native_tool_processes"]==31
         and result["fixed_limits"]==frozen["limits"] and result["result_ELF_executed"] is False
         and result["native_qualification"] is False and result["Torch_executed"] is False
         and result["alias_unmounted"] is True and result["all_frozen_product_inputs_unchanged"] is True,"full run scope")
    need(A.json("pipeline-launch.json")["exit_code"]==0 and A.raw("pipeline-launch.stderr")==b""
         and A.json("pipeline-launch.stdout")==pipeline,"original whole pipeline launcher")
    for name,p in pipeline["phases"].items():
        label={"install_artifact":"launcher-artifact","materialize_product":"launcher-product",
               "derive_environment":"launcher-derivation","SOURCE_and_cold":"launcher-execution"}[name]
        terminal=A.json("pipeline/"+label+"/terminal.json")
        need(terminal==p and p["exit_code"]==0 and not p["timed_out"] and not p["log_overflow"],"all complete phase launchers")
        for s in ("stdout","stderr"):
            row=p["streams"][s];need(row["EOF"] is True and row["fully_stored"] is True,"all phase EOF")
            A.check("pipeline/"+label+"/"+s,row["stored"])
        need(A.raw("pipeline/"+label+"/stderr")==b"","all phase stderr empty")
    need(set(pipeline["phases"])=={"install_artifact","materialize_product","derive_environment","SOURCE_and_cold"},"all four phases")
    environment_rows=[]
    for prefix in ("pipeline/execution/","pipeline/execution/finish-environment/"):
        env=A.json(prefix+"fresh-environment/result.json")
        need(A.json(prefix+"fresh-environment.stdout")==env and A.raw(prefix+"fresh-environment.stderr")==b""
             and env["status"]=="PASS_ACTUAL_CI_ENVIRONMENT_AND_PINNED_TOOLCHAIN" and env["errors"]==[],"complete beginning/end environment result")
        runtime=env["runtime"]
        need(runtime["compatibility"]==baseline["runtime"]["compatibility"]
             and runtime["compatibility_sha256"]==lock["actual_environment"]["compatibility_sha256"],"entire complete-EOF environment equality")
        need(hashlib.sha256(encoded(runtime["compatibility"])).hexdigest()==runtime["compatibility_sha256"],"canonical complete runtime digest")
        A.check(prefix+"fresh-environment/python-stdlib.json",runtime["stdlib"])
        maps=A.raw(prefix+"fresh-environment/python-process-maps.txt").decode()
        names={line.split(None,5)[5] for line in maps.splitlines() if len(line.split(None,5))==6 and line.split(None,5)[5].startswith("/")}
        need(names==set(runtime["mapped_libraries"]),"full retained maps membership")
        for n,r in runtime["mapped_libraries"].items():
            need({k:r[k] for k in ("bytes","sha256","git_blob_sha1","mode")}==runtime["compatibility"]["mapped_libraries"][n],"each complete mapped file identity")
        for k in ("compiler","linker"):
            ident=env["toolchain"][k]["identity"];expected=baseline["compiler_and_linker"][k]
            need(all(ident[n]==expected[n] for n in ("bytes","sha256","git_blob_sha1","mode")),"complete tool identity")
            A.check(prefix+"fresh-environment/tools/"+k,ident)
        environment_rows.append(runtime["compatibility_sha256"])
    source_process=process_stage(A,"SOURCE",command)
    cold_command=A.json("pipeline/execution/cold/request.json")
    need(cold_command["schema"]=="heptatorch.own1565.independent-ci-cold-command.v1"
         and cold_command["executable"]==command["executable"] and cold_command["env"]=={}
         and cold_command["stdin"]=="" and cold_command["cwd"]==BASE
         and cold_command["timeout_seconds"]==3600 and cold_command["cpu_quota_percent"]==100
         and cold_command["memory_max_bytes"]==17179869184,"exact cold limits")
    builder=BASE+"/tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3/portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py"
    need(cold_command["args"]==["-I","-S","-B",builder,"--manifest",BASE+"/tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3/partition/manifest.json",
         "--source-root",BASE+"/tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3/partition","--compiler",BASE+"/independent-ci-tools/stack-module-compiler",
         "--linker",BASE+"/independent-ci-tools/stack-linker-session","--output",BASE+"/independent-ci-own1565-cold"],"entire original cold argv")
    cold_process=process_stage(A,"cold",cold_command)
    source_result=verify_source(A,frozen,payload,command);cold_result=verify_cold(A,frozen)
    python_row=source_result["external_Python"]["producer_identity"]
    need(python_row=={k:baseline["runtime"]["python"]["identity"][k] for k in ("bytes","sha256","mode")},
         "complete original three-field external Python identity against actual witness")
    for label,process in (("SOURCE",source_process),("cold",cold_process)):
        need(result[label+"_process"]["launcher"]==process["launcher"],"full original launcher result equality")
        A.check("pipeline/execution/"+label+"/child/terminal.json",result[label+"_process"]["child"])
    need(A.json("pipeline/execution/cold-verification.json")["executable"]["mode"]==0o500,"producer original ELF0500")
    for label,folder in (("SOURCE",S),("cold",D)):
        v=A.json("pipeline/execution/"+label+"-verification.json")
        for n,r in v["outputs"].items():A.check(folder+n,r)
        matching(A.pins[folder+("report.json" if label=="SOURCE" else "build.json")],v["report"],"actual verification report")
    for key in ("actual_CI_SOURCE","actual_CI_cold"):
        A.check("pipeline/execution/"+("SOURCE-verification.json" if key.endswith("SOURCE") else "cold-verification.json"),result[key])
    need(pipeline["SOURCE"]==result["actual_CI_SOURCE"] and pipeline["cold"]==result["actual_CI_cold"],"pipeline exact produced qualification pointers")
    need(pipeline["full_inputs_unchanged"] is True and pipeline["expected_derivation_whole_bytes_equal"] is True
         and pipeline["product_files"]==261 and pipeline["auxiliary_files"]==9 and pipeline["fresh_objects"]==30
         and pipeline["native_tools"]==31,"pipeline complete original counts")
    for path in ("pipeline/execution/actual-disk-before-materialization.json",
                 "pipeline/execution/actual-disk-before-SOURCE.json","pipeline/execution/actual-disk-before-cold.json"):
        disk=A.json(path);need(disk["passed"] is True and disk["minimum_free_bytes"]==17179869184,"actual unlowered disk gate")
    return dict(schema="heptatorch.own1565.eof-complete-artifact-verification.v1",
        status="PASS_COMPLETE_ARTIFACT_CONTENT_AND_ORIGINAL_CI_RECORDS_ONLY",head=head,run=run_id,
        source_files=261,source_outputs=55,cold_outputs=98,objects=30,tool_processes=31,
        source_counts=frozen["source_counts"],limits=frozen["limits"],ELF=cold_result["ELF"],
        link_packet=cold_result["link_packet"],whole_environment_equality=environment_rows,
        all_artifact_members=len(A.pins),all_artifact_bytes=A.total,zip=A.zip_pin,
        external_Python=source_result["external_Python"],
        original_physical_metadata_origin="original producer JSON; ZIP upload modes do not establish historical inode/ns",
        original_mode_0500=A.json("pipeline/execution/cold-verification.json")["executable"]["mode"],
        new_native_numerical_qualification=False,product_executed_by_reader=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("zip","source","run-json","jobs-json","artifact-json","output"):
        p.add_argument("--"+name,type=pathlib.Path,required=True)
    p.add_argument("--head",required=True);p.add_argument("--artifact-id",type=int,required=True)
    args=p.parse_args();need(re.fullmatch("[0-9a-f]{40}",args.head),"explicit actual head")
    run=decode(local(args.run_json)[0]);jobs=decode(local(args.jobs_json)[0]);art=decode(local(args.artifact_json)[0])
    need(run["head_sha"]==args.head and run["path"]==WORKFLOW and run["event"]=="push"
         and run["run_attempt"]==1 and run["status"]=="completed" and run["conclusion"]=="success","exact original successful push run")
    rows=jobs["jobs"]
    need(jobs["total_count"]==len(rows)==1 and rows[0]["run_id"]==run["id"] and rows[0]["head_sha"]==args.head
         and rows[0]["name"]=="independent-source-cold" and rows[0]["status"]=="completed"
         and rows[0]["conclusion"]=="success","entire sole original job")
    need(art["id"]==args.artifact_id and art["workflow_run"]["id"]==run["id"]
         and art["workflow_run"]["head_sha"]==args.head and not art["expired"]
         and art["name"]=="own1565-ci-source-cold-v3-eof-v1-"+str(run["id"])+"-1"
         and re.fullmatch("sha256:[0-9a-f]{64}",art["digest"]),"exact original artifact metadata")
    archive=Archive(args.zip,dict(bytes=art["size_in_bytes"],sha256=art["digest"][7:]))
    try:result=verify_archive(archive,args.source,args.head,run["id"])
    finally:archive.end()
    args.output.mkdir(mode=0o700)
    for name,value in (("result.json",result),("complete-member-pins.json",archive.pins)):
        fd=os.open(args.output/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,"wb") as f:f.write(encoded(value));f.flush();os.fsync(f.fileno())
    print(encoded(result).decode(),end="")
if __name__=="__main__":main()
