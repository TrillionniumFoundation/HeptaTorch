#!/usr/bin/env python3
"""Read-only admission of the complete original release CI53158700951 artifact.
No archived controller, HIA tool, VM, native image, systemctl, shell, or network is
executed. Historical absolute paths are mapped only for reading archived bytes.
Historical stat observations remain raw evidence, never current inode claims.
"""
import argparse,copy,hashlib,io,json,os,re,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
RUN=53158700951
ARTIFACT=18410553262
HEAD="9d8cb784112bcda6e9260a5f1b249d2a29226a97"
ORIGINAL="/home/runner/work/_temp/heptatorch-current-release-53158700951-1/"
CHECKOUT="/home/runner/work/HeptaTorch/HeptaTorch"
SUFFIX="53158700951-1"
ARCHIVE={"bytes":29301355,"sha256":"9aa6a1cdd06bf72cace8b56b1daab305d2ca4001d5db462092cec5b261384707","git_blob_sha":"cab1134ced13181ff10816b406dd5f36ee28e43e"}
CENSUS={"bytes":160015,"sha256":"50696e47d96203860013842c3af4e695c91484e46d69b83348798dbc7c744aba"}
SOURCE={"bytes":15863089,"sha256":"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"}
IMAGE={"bytes":16769024,"sha256":"f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665"}
PROFILE={"bytes":107174,"sha256":"378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0"}
PACKED={"bytes":411574,"sha256":"2508ef3e0c415bdbb55b7823bceb53b7b184642ac0b9dc39ba2447baefe4697d"}
DECODED={"bytes":4090961,"sha256":"3c84656715182c02735ee1720b32ec0521c7caf17e3fe2099c2dcd919dbe8627"}
CAPS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
COUNTS={"functions":4540,"blocks":44496,"instructions":210296,"units_planned":64}
STATUSES={"source":"PASS_COMPLETE110_SOURCE_ONLY","toolchain":"PASS_NEW_EXACT_TOOLCHAIN_BUILD","native":"PASS_INDEPENDENT_NATIVE_BUILD_ONLY","machine":"PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY"}
ENV={"LC_ALL":"C","PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"}
PROP=("MemoryMax","RuntimeMaxUSec","Nice","KillMode","User","ControlGroup","ExecMainPID","CPUQuotaPerSecUSec")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return {k:p[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def equal(a,b,m):need(enc(a)==enc(b),m)
def parse(b):
    def pairs(rows):
        out={}
        for k,v in rows:need(k not in out,"duplicate JSON key");out[k]=v
        return out
    def bad(v):raise ValueError("nonfinite JSON: "+v)
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def ordinary(p):
    p=Path(os.path.abspath(p))
    need(not any(q.is_symlink()for q in(p,*p.parents)),"no symbolic path component")
    return p
def read(p,want=None):
    p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"ordinary complete file")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(fields(a)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==a.st_size,"stable complete physical read")
        got=pin(b)
        if want is not None:
            for k in("bytes","sha256","git_blob_sha"):
                if k in want:equal(got[k],want[k],"complete file pin "+str(p)+" "+k)
        return b,{"path":str(p),**got,"physical_fields":fields(a)}
    finally:os.close(fd)
def put(p,b):
    p=ordinary(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write")
    got,row=read(p);need(got==b,"whole written readback");return row
def relpath(s):
    q=PurePosixPath(s)
    need(type(s)is str and s and not q.is_absolute()and q.as_posix()==s and ".."not in q.parts and "."not in q.parts and "\\"not in s and "\0"not in s,"canonical contained path")
    return q
def events(t):
    rows=[s.split()for s in t.splitlines()]
    need(all(len(r)==2 for r in rows)and len({r[0]for r in rows})==len(rows),"complete distinct counters")
    d={k:int(v)for k,v in rows};need(all(v>=0 for v in d.values()),"nonnegative counters");return d
def no_grant(d,keys=("runtime_qualified","full_pytorch_rewrite_complete")):
    for k in keys:need(d.get(k)is False,"original no-qualification field "+k)
def checked_properties(row,unit,nice,memory,seconds,pid=None,preparation=False):
    keys=PROP+(("LimitCPU","LimitCPUSoft")if preparation else())
    argv=["/usr/bin/systemctl","show",unit]+["--property="+k for k in keys]
    equal(row["systemctl_argv"],argv,"whole original systemctl invocation")
    need(row["systemctl_stderr"]=="","original systemctl stderr")
    lines=[s.split("=",1)for s in row["systemctl_stdout"].splitlines()]
    need(all(len(v)==2 for v in lines)and len({v[0]for v in lines})==len(lines),"unique complete systemctl properties")
    props=dict(lines);equal(props,row["properties"],"raw property stdout join")
    need(set(props)==set(keys),"all original service properties")
    cg="/system.slice/"+unit+".service"
    need(props["MemoryMax"]==str(memory)and props["RuntimeMaxUSec"]==("3min"if seconds==180 else"10min")
         and props["Nice"]==str(nice)and props["KillMode"]=="control-group"and props["User"]=="runner"
         and props["CPUQuotaPerSecUSec"]=="infinity"and props["ControlGroup"]==cg,"same original service caps owner cgroup")
    need(props["ExecMainPID"].isdigit()and int(props["ExecMainPID"])>0,"observed parent PID")
    if pid is not None:need(props["ExecMainPID"]==str(pid),"same observed parent PID")
    if preparation:need(props["LimitCPU"]==props["LimitCPUSoft"]=="120","original CPU120 service")
    return props,cg
def expected_argv(stage):
    pre=["/usr/bin/python3","-I","-S","-B"]
    pkg=ORIGINAL+"prepared/installed/package"
    form=ORIGINAL+"prepared/formal/"
    if stage=="source":return pre+[form+"ENTRY.py","--package",pkg,"check"]
    if stage=="native":return pre+[form+"SUPERVISED65.py","--package",pkg,"--compiler",ORIGINAL+"toolchain/build/inputs/stack-module-compiler","--linker",ORIGINAL+"toolchain/build/candidate-linker","--output",ORIGINAL+"native/result"]
    if stage=="machine":return pre+[form+"MACHINE64.py","--package",pkg,"--report",ORIGINAL+"native/result/REPORT.json","--output",ORIGINAL+"machine/result"]
    td=CHECKOUT+"/tools/current_runtime/current110_toolchain"
    return pre+[td+"/BUILD.py","--repo",td,"--bootstrap-capsule",td+"/bootstrap.tar.xz","--output",ORIGINAL+"toolchain/build","--expected-native","9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"]
def check_stage_contract(stage,d):
    need(d["schema"]=="heptatorch.current110.independent-ci-stage.v1"and d["head"]==HEAD and d["stage"]==stage and d["status"]==STATUSES[stage],"same exact original stage head status")
    no_grant(d,("runtime_qualified","full_pytorch_rewrite_complete","H_original_job_completed"))
    need(d["all_watched_inputs_unchanged"]is True,"whole original stage inputs")
    lim,proc=d["limits"],d["process"];unit="heptatorch-current110-"+stage+"-"+SUFFIX
    nice=0 if stage in("source","native")else 19
    need(lim["service"]==unit and type(lim["aggregate_memory_max_bytes"])is int and lim["aggregate_memory_max_bytes"]==4294967296
         and type(lim["runtime_max_seconds"])is int and lim["runtime_max_seconds"]==600
         and type(lim["nice"])is int and lim["nice"]==nice and lim["service_CPU_quota"]is None,"original stage600s4GiB and nice without CPU quota")
    props,cg=checked_properties(lim,unit,nice,4294967296,600)
    need(lim["cgroup"]==cg and lim["cgroup_membership"]=="0::"+cg+"\n","same original cgroup membership")
    ancestor=lim["ancestor_CPU_limits"]
    need(len(ancestor)==2 and [x["cgroup"]for x in ancestor]==["/sys/fs/cgroup"+cg,"/sys/fs/cgroup/system.slice"],"all observed ancestors")
    for x in ancestor:
        need(x["cpu_max"]=="max 100000"and x["quota"]=="max"and type(x["period"])is int and x["period"]==100000,"original unlimited ancestor quota")
    a,b=events(lim["memory_events_before"]),events(d["memory_events_after"])
    equal(a,b,"all original memory event counters unchanged")
    for k in("oom","oom_kill","oom_group_kill"):need(a[k]==0,"no original aggregate OOM")
    equal(proc["argv"],expected_argv(stage),"same original whole child argv")
    need(proc["cwd"]==CHECKOUT,"original exact child cwd");equal(proc["environment"],ENV,"original exact child environment")
    need(type(proc["pid"])is int and proc["pid"]>0 and proc["pid"]!=int(props["ExecMainPID"]),"child separate observed PID")
    need(type(proc["exit_code"])is int and proc["exit_code"]==0 and 0<=proc["elapsed_seconds"]<=600,"original complete zero terminal and elapsed bound")
    for k in("child_reaped","stdout_EOF","stderr_EOF","all_child_processes_terminated"):need(proc[k]is True,"original child terminal "+k)
    need(proc["child_cgroups"]==[] and proc["cgroup_members_after_child_exit"]==props["ExecMainPID"]+"\n","original child descendants removed")
    need(proc["outer_timeout_enforcer"]=="observed systemd RuntimeMaxUSec; whole cgroup KillMode","original outer enforcer")
    for role in("stdout","stderr"):
        need(proc[role]["path"]==ORIGINAL+stage+"/child."+role,"same exact original stream role")
    need(proc["stderr"]["bytes"]==0,"original empty stderr")
    return {"stage":stage,"unit":unit,"service_parent_PID":int(props["ExecMainPID"]),"child_PID":proc["pid"],"elapsed_seconds":proc["elapsed_seconds"],"limits":lim,"terminal":proc}
class Archive:
    def __init__(self,root):
        self.root=ordinary(root);self.complete=self.root/"complete";self.links=[];self.external=[];self.identities={}
        c,cr=read(self.root/"COMPLETE_ARTIFACT_READBACK.json",CENSUS);self.census_row=cr;self.census=parse(c)
        need(self.census["status"]=="PASS_WHOLE_ZIP_AND_ALL445_ORIGINAL_MEMBERS"and self.census["file_count"]==445 and self.census["decoded_bytes"]==158329345,"fixed original whole census")
        self.rows={r["path"]:r for r in self.census["files"]};need(len(self.rows)==445,"unique whole census")
        raw,ar=read(self.root/"ORIGINAL_ARTIFACT.zip",ARCHIVE);self.archive_row=ar
        need(len(raw)>=22,"whole ZIP")
        end=struct.unpack_from("<IHHHHIIH",raw,len(raw)-22)
        need(end[0]==0x06054b50 and end[1:5]==(0,0,445,445)and end[7]==0 and end[5]+end[6]==len(raw)-22,"one complete central directory and EOF")
        local=0;central=end[6];total=0;members=[]
        with zipfile.ZipFile(io.BytesIO(raw))as z:
            infos=z.infolist();need(len(infos)==445 and z.start_dir==central and not z.comment,"fixed whole ZIP directory")
            for i in infos:
                q=relpath(i.filename);need(i.filename in self.rows and not i.is_dir(),"original member name")
                want=self.rows[i.filename];mode=i.external_attr>>16
                need(stat.S_ISREG(mode)and i.compress_type==8 and i.flag_bits==8 and i.header_offset==local,"ordinary contiguous original DEFLATE member")
                h=struct.unpack_from("<IHHHHHIIIHH",raw,local);fn=i.filename.encode()
                need(h[:4]==(0x04034b50,20,8,8)and h[6:9]==(0,0,0)and h[-2]==len(fn)and h[-1]==0 and raw[local+30:local+30+len(fn)]==fn,"complete fixed local header and exact name")
                start=local+30+len(fn);finish=start+i.compress_size
                need(finish+16<=central,"complete compressed body and descriptor")
                desc=struct.unpack_from("<IIII",raw,finish);need(desc==(0x08074b50,i.CRC,i.compress_size,i.file_size),"complete descriptor CRC and sizes")
                ch=struct.unpack_from("<IHHHHHHIIIHHHHHII",raw,central)
                need(ch[0]==0x02014b50 and ch[3]==8 and ch[4]==8 and ch[7:10]==(i.CRC,i.compress_size,i.file_size)
                     and ch[10]==len(fn)and ch[11:15]==(0,0,0,0)and ch[15]==i.external_attr and ch[16]==local
                     and raw[central+46:central+46+len(fn)]==fn,"complete central/local join")
                central+=46+len(fn);local=finish+16
                d=zlib.decompressobj(-15);body=d.decompress(raw[start:finish],i.file_size+1)
                need(d.eof and not d.unused_data and not d.unconsumed_tail and len(body)==i.file_size and zlib.crc32(body)==i.CRC and z.read(i)==body,"whole bounded independent rawDEFLATE and ZIP CRC")
                got=pin(body);equal(got,{k:want[k]for k in got},"whole original census body")
                need(want["compressed_bytes"]==i.compress_size and want["external_attributes"]==i.external_attr and want["zip_CRC32"]==i.CRC,"whole census archive metadata")
                restored,rr=read(self.complete.joinpath(*q.parts),want)
                need(restored==body and stat.S_IMODE(rr["physical_fields"][2])==stat.S_IMODE(mode),"whole current restored original and exact original archive mode")
                self.identities[i.filename]=rr;total+=len(body);members.append({"path":i.filename,**got,"zip_CRC32":i.CRC,"compressed_bytes":i.compress_size,"external_attributes":i.external_attr})
        need(local==end[6]and central==len(raw)-22 and total==158329345,"entire ZIP layout and all original bytes")
        present=[]
        for p in self.complete.rglob("*"):
            need(not p.is_symlink(),"no restored symlink")
            if p.is_file():present.append(p.relative_to(self.complete).as_posix())
        need(set(present)==set(self.rows)and len(present)==445,"exact complete restored tree")
        self.members=members
    def raw(self,relative,want=None):
        relpath(relative);need(relative in self.rows,"member contained in fixed complete ZIP")
        raw,row=read(self.complete/relative,self.rows[relative])
        equal(row,self.identities[relative],"unchanged new readback entity")
        if want:
            for k in("bytes","sha256","git_blob_sha"):
                if k in want:equal(pin(raw)[k],want[k],"whole role pin "+relative+" "+k)
        return raw
    def doc(self,relative):return parse(self.raw(relative))
    def bind(self,row,label):
        need(isinstance(row,dict)and type(row.get("path"))is str,"whole bound role object "+label)
        path=row["path"];need(path.startswith(ORIGINAL),"only explicitly mapped original root "+label)
        relative=path[len(ORIGINAL):];relpath(relative);need(relative in self.rows,"mapped whole member "+label)
        got=self.rows[relative]
        for k in("bytes","sha256","git_blob_sha"):
            if k in row:equal(got[k],row[k],"mapped whole content pin "+label+" "+k)
        need("bytes"in row and"sha256"in row,"complete role content pin")
        for key,size,at in(("physical_fields",9,6),("version",7,4)):
            if key in row:
                a=row[key];need(isinstance(a,list)and len(a)==size and all(type(v)is int for v in a)and a[at]==row["bytes"],"raw historical integer identity shape")
        self.links.append({"label":label,"original":row,"mapped_member":relative,"content_pin":{k:got[k]for k in("bytes","sha256","git_blob_sha")}})
        return relative
    def walk(self,x,label):
        if isinstance(x,dict):
            if {"path","bytes","sha256"}<=set(x):
                if x["path"].startswith(ORIGINAL):self.bind(x,label)
                else:self.external.append({"label":label,"original_record_only":x})
            for k,v in x.items():
                if k.startswith(ORIGINAL)and isinstance(v,dict)and {"bytes","sha256"}<=set(v):
                    row=dict(v);need("path"not in row or row["path"]==k,"keyed original path consistency");row["path"]=k;self.bind(row,label+"/"+k)
                self.walk(v,label+"/"+k)
        elif isinstance(x,list):
            for i,v in enumerate(x):self.walk(v,label+"/"+str(i))
    def unchanged(self):
        for k,row in self.identities.items():
            need(fields((self.complete/k).lstat())==row["physical_fields"],"all restored physical identities unchanged")
        need(read(self.root/"ORIGINAL_ARTIFACT.zip",ARCHIVE)[1]==self.archive_row,"complete original ZIP reread unchanged")

def admit_api(root):
    rows={};docs={}
    for name in("RUN.json","JOBS.json","ARTIFACTS.json","JOB_164614083257.log"):
        b,r=read(root/name);rows[name]=r
        need(re.search(rb"[?&](?:X-Amz-Signature|X-Amz-Credential|sig|token)=",b,re.I)is None,"no signed URL in public API capture")
        if name.endswith(".json"):docs[name]=parse(b)
    run=docs["RUN.json"];jobs=docs["JOBS.json"];arts=docs["ARTIFACTS.json"]
    need(run["id"]==RUN and run["head_sha"]==HEAD and run["run_attempt"]==1 and run["status"]=="completed"and run["conclusion"]=="success"and run["event"]=="push"and run["head_branch"]=="main","official exact successful original run")
    need(jobs["total_count"]==1 and len(jobs["jobs"])==1,"one complete official job")
    job=jobs["jobs"][0]
    need(job["id"]==164614083257 and job["run_id"]==RUN and job["head_sha"]==HEAD and job["status"]=="completed"and job["conclusion"]=="success","same official success job")
    need([x["number"]for x in job["steps"]]==list(range(1,11))+[20,21],"all official job steps")
    need(all(x["status"]=="completed"and x["conclusion"]=="success"for x in job["steps"]),"every actual official step succeeded")
    need(arts["total_count"]==1 and len(arts["artifacts"])==1,"one complete original artifact")
    art=arts["artifacts"][0]
    need(art["id"]==ARTIFACT and art["size_in_bytes"]==ARCHIVE["bytes"]and art["digest"]=="sha256:"+ARCHIVE["sha256"]
         and art["workflow_run"]["id"]==RUN and art["workflow_run"]["head_sha"]==HEAD,"official artifact head size and complete digest")
    return {"records":rows,"run_id":RUN,"job_id":job["id"],"artifact_id":ARTIFACT,"head":HEAD,"attempt":1,"conclusion":"success","all_steps":job["steps"],"official_artifact_metadata":art}
def admit_preparation(A):
    d=A.doc("prepared/REPORT.json");no_grant(d)
    need(d["status"]=="PASS_COMPLETE130_OFFLINE_INSTALL_AND_FORMAL_CONTROLS"and d["head"]==HEAD and d["suffix"]==SUFFIX and d["historical_source_job11116"]=="UNKNOWN"and d["all_complete_inputs_unchanged"]is True,"same exact original preparation")
    need(d["compiler_executed"]is False and d["native_executed"]is False and d["historical_artifact_used"]is False,"original source-only preparation")
    first,last=d["limits_before"],d["limits_after"];unit="heptatorch-af72-source-prepare-"+SUFFIX
    for row in(first,last):
        props,cg=checked_properties(row,unit,19,2147483648,180,row["pid"],True)
        need(row["unit"]==unit and row["cgroup"]==cg and row["proc_cgroup"]=="0::"+cg+"\n"and row["path"]=="/sys/fs/cgroup"+cg,"same original preparation cgroup")
        equal(row["RLIMIT_CPU"],[120,120],"original prep CPU");equal(row["RLIMIT_AS"],[2147483648]*2,"original prep AS")
        need(row["nice"]==19 and row["memory.max"]=="2147483648\n"and row["cpu.max"]=="max 100000\n"and row["cgroup.procs"]==str(row["pid"])+"\n","original preparation single owner and memory")
        need(0<int(row["memory.current"])<=2147483648 and 0<int(row["memory.peak"])<=2147483648,"actual original aggregate memory bounds")
    for key in("unit","pid","cgroup","proc_cgroup","path","dev","ino","properties","RLIMIT_CPU","RLIMIT_AS","nice","memory.max","cpu.max"):
        equal(first[key],last[key],"unchanged original preparation "+key)
    equal(events(first["memory.events"]),events(last["memory.events"]),"unchanged original preparation memory events")
    cpu=events(last["cpu.stat"])["usage_usec"]-events(first["cpu.stat"])["usage_usec"]
    need(cpu==d["aggregate_preparation_CPU_usec"]and 0<=cpu<=120000000 and d["wall_seconds"]<=180,"actual aggregate preparation CPU and wall")
    proc=A.doc("prepared/INSTALLER_PROCESS.json");equal(proc,d["installer_process"],"complete installer terminal")
    need(proc["exit_code"]==0 and proc["child_reaped"]is True and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["timed_out"]is False and proc["stderr"]["bytes"]==0 and proc["elapsed_seconds"]<=90,"original installer terminal")
    equal(proc["argv"],["/usr/bin/python3","-I","-S","-B",CHECKOUT+"/runtime/current88f4_release_v1/INSTALL.py","--output",ORIGINAL+"prepared/installed"],"exact original offline installer argv")
    for role in("stdout","stderr"):A.bind(proc[role],"installer/"+role)
    installation=A.doc(A.bind(d["installation"],"preparation/installation"))
    need(installation["status"]=="PASS_COMPLETE_OFFLINE_INSTALL"and installation["payload_files"]==130 and installation["payload_bytes"]==50679842 and installation["source_files"]==113 and installation["client_files"]==14,"original entire release installation")
    for k in("compiler_executed","native_executed","network_used","existing_files_overwritten","full_PyTorch"):need(installation[k]is False,"original installation scope "+k)
    equal(installation["limits"],{"AS_bytes":536870912,"CPU_seconds":60,"nice":19,"wall_seconds":90},"original installer60/90/512MiB")
    need(installation["CPU_seconds"]<=60 and installation["wall_seconds"]<=90,"actual original installer CPU/wall")
    release=A.doc("prepared/installed/RELEASE.json");equal(short(pin(A.raw("prepared/installed/RELEASE.json"))),installation["manifest"],"whole installed release manifest")
    need(release["file_count"]==130 and len(release["files"])==130 and release["decoded_bytes"]==50679842 and release["source_file_count"]==113 and release["client_file_count"]==14,"whole release population")
    equal(release["source_runtime"],SOURCE,"release source");equal(release["image"],IMAGE,"release image");equal(release["original14_limits"],CAPS,"release all original14")
    need(release["default_full_contract_qualification_changed"]is False and release["full_PyTorch"]is False,"original release default qualification unchanged")
    total=0;names=set()
    for row in release["files"]:
        q=relpath(row["path"]);need(row["path"]not in names,"unique release file");names.add(row["path"])
        body=A.raw("prepared/installed/"+str(q),row)
        need(zlib.crc32(body)==row["crc32"]and stat.S_IMODE(A.identities["prepared/installed/"+str(q)]["physical_fields"][2])==row["mode"],"whole original release CRC/mode")
        total+=len(body)
    need(total==50679842,"whole130 byte total")
    profile=A.doc("prepared/installed/package/PROFILE.json");A.raw("prepared/installed/package/PROFILE.json",PROFILE)
    need(len(profile["files"])==110,"original110 pinned package inputs");no_grant(profile);equal(profile["original14_limits"],CAPS,"profile14caps");equal(profile["source_counts"],COUNTS,"profile exact population")
    for name,want in profile["files"].items():A.raw("prepared/installed/package/"+str(relpath(name)),want)
    for k in("builder","stack_inspector"):
        # The two active tool files supplement the110 source/client files.
        want=profile[k];need(set(want)>={"path","bytes","sha256"},"complete package helper pin")
        A.raw("prepared/installed/package/"+str(relpath(want["path"])),want)
    A.walk(d,"prepared/REPORT.json")
    return {"preparation":d,"installed_release":release,"source_profile":profile,"all130_whole_files":len(names),"all113_package_files":113,"actual_original_aggregate_CPU_usec":cpu}
def original_process(p,deadline=120):
    need(type(p["exit_code"])is int and p["exit_code"]==0 and p["started"]is True and p["stdout_EOF"]is True and p["stderr_EOF"]is True and not p.get("timed_out",False),"entire original tool terminal")
    need(type(p["elapsed_seconds"])in(int,float)and 0<=p["elapsed_seconds"]<=deadline,"original per-tool120 wall")
def admit_toolchain(A,stage):
    b=A.doc("toolchain/build/build.json")
    need(b["status"]=="PASS_NEW_NATIVE_PAGE_STACK_BUILD"and b["actual_native_processes"]==4 and len(b["processes"])==4 and b["original_per_tool_deadline_seconds"]==120,"all four original toolchain processes")
    for k in("new_independent_build","candidate_identity_locked","parent_native_reproduced_exactly","complete_source_inverse","all_complete_inputs_unchanged"):need(b[k]is True,"original toolchain "+k)
    names=["compile-parent","link-parent","compile-candidate","link-candidate"]
    need([p["label"]for p in b["processes"]]==names,"four exact toolchain roles")
    for p in b["processes"]:
        base="toolchain/build/processes/"+p["label"]+"/"
        equal(A.doc(base+"terminal.json"),p,"whole original toolchain terminal")
        request=A.doc(base+"request.json");original_process(p);need(p["actual_executable_observed"]is True and p["shell"]is False and p["deadline_seconds"]==120,"actual original tool identity")
        for key in("argv","cwd","deadline_seconds","environment","input","label","shell","tool"):equal(request[key],p[key],"toolchain exact request field "+key)
        need(request["started"]is False and request["exit_code"]is None and request["actual_executable_observed"]is False,"original initial request retained")
        for field,name in(("input","input.bin"),("stdout","stdout.bin"),("stderr","stderr.bin"),("actual_proc_exe","actual-exe.bin"),("birth","birth.proc-stat.bin")):A.raw(base+name,p[field])
        need(p["stderr"]["bytes"]==0 and p["parent_pid"]==stage["process"]["pid"],"original toolchain empty stderr and observed parent")
        A.bind({"path":p["argv"][0],**p["tool"]},"toolchain/executable")
        equal(p["tool"],p["actual_proc_exe"],"whole observed executable matched")
    for key,row in b["products"].items():A.bind(row,"toolchain/product/"+key)
    equal(stage["products"],b["products"],"toolchain whole product role join")
    return b
def admit_native(A,stage):
    n=A.doc("native/result/REPORT.json");equal(n,stage["native_result"],"native inner/outer complete report")
    need(n["status"]=="PASS_CI_FRESH_ORIGINAL65_BUILD"and n["error"]is None and n["execution_origin"]=="new-independent-CI-execution","actual original65 report")
    no_grant(n,("runtime_qualified","full_pytorch_rewrite_complete","historical_H_job_completion_claimed","previous_native_identity_inherited","native_execution","torch_execution"))
    need(n["full_SOURCE_admission"]is None and n["qualification"]is None and n["all65_children_completed"]is True and n["all65_products_fully_read"]is True,"original65 complete with original qualification boundary")
    for key in("all110_source_pins_verified","all14_limits_unchanged","all28_clients_bound","all64_original_source_checks","all70_builder_inputs_exactly_bound","all_canonical_input_versions_unchanged","original65_child_argv_cwd_env_runtime_observed","new_native_identity_observed"):need(n[key]is True,"original65 predicate "+key)
    equal(n["source_counts"],COUNTS,"exact actual native source population")
    req=A.doc("native/result/REQUEST.json");equal(req["argv"],stage["process"]["argv"][4:],"native exact original request argv")
    A.bind(req["controller"],"native/controller");need(A.raw("native/result/CONTROLLER.py")==A.raw("prepared/formal/SUPERVISED65.py"),"exact archived supervisor body")
    policy={"authority":"external-systemd-driver","cpu_quota":None,"memory_max_bytes":4294967296,"nice":0,"timeout_seconds":600}
    equal(n["outer_resource_policy"],policy,"native original outer contract");equal(req["outer_resource_policy"],policy,"native request outer contract")
    cold="native/result/cold/";build=A.doc(A.bind(n["build"],"native/build"))
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["link_exit"]==0 and build["all_inputs_unchanged"]is True,"original actual new65 build")
    equal(build["limits"],CAPS,"native original14 unchanged");equal({k:build[k]for k in COUNTS},COUNTS,"original exact build population")
    need(build["source_sha256"]==SOURCE["sha256"]and build["native_sha256"]==IMAGE["sha256"]and build["native_bytes"]==IMAGE["bytes"],"native original source and image")
    A.raw(cold+"runtime.hepta",SOURCE);A.raw(cold+"heptatorch",IMAGE)
    need(A.raw(cold+"runtime.hepta")==A.raw("prepared/installed/package/source82/tools/current_runtime/source/runtime.hepta"),"complete cold source equals installed source")
    need(len(build["units"])==64 and len(build["processes"])==65 and len(n["children"])==65,"all64 units and all65 children")
    equal(build["processes"],n["preserved_original_process_records"],"all65 preserved exact terminals")
    product=A.doc(A.bind(n["product_readback"],"native/products"));equal(product["all65_original_records"],build["processes"],"product original65 join");equal(product["children"],n["children"],"product observed65 child join")
    need(len(product["units"])==64,"product64 complete")
    need([p["name"]for p in build["processes"]]==[u["name"]for u in build["units"]]+["link"],"exact64 compiler order and final linker")
    objects=[];units=[]
    for i,(u,p,v)in enumerate(zip(build["units"],build["processes"],product["units"])):
        name=u["name"];need(re.fullmatch(r"[A-Za-z0-9_]+",name)is not None and v["name"]==name,"one exact compiler/object role")
        source=A.raw(cold+name+".hepta",{"bytes":p["input_bytes"],"sha256":p["input_sha256"]})
        need(source==A.raw("prepared/installed/package/source82/tools/current_runtime/source/units/"+name+".hepta"),"complete original source copied to compiler input")
        obj=A.raw(cold+name+".o",{"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]})
        err=A.raw(cold+name+".stderr",{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]})
        original_process(p);need(not err and u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0,"original compiler zero terminal and empty stderr")
        equal(short(pin(source)),v["source"],"product whole source");equal(short(pin(obj)),v["object"],"product whole object");equal(short(pin(err)),v["stderr"],"product whole stderr")
        need(u["source_sha256"]==pin(source)["sha256"]and u["object_bytes"]==len(obj)and u["object_sha256"]==pin(obj)["sha256"]and len(obj)<=CAPS["object_bytes"]and len(source)<=CAPS["source_bytes"],"all exact source/object pins and caps")
        objects.append(obj);units.append({"name":name,"source":pin(source),"object":pin(obj),"terminal":p})
    request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
    need(len(request)<=CAPS["link_bytes"]and request==A.raw(cold+"link.request.bin"),"entire ordered linker request recomputed from all64 actual objects")
    lp=build["processes"][-1];original_process(lp)
    equal(short(pin(request)),{"bytes":lp["input_bytes"],"sha256":lp["input_sha256"]},"original exact link input")
    equal(short(pin(request)),product["link_payload"],"complete product link request")
    equal({"bytes":lp["stdout_bytes"],"sha256":lp["stdout_sha256"]},IMAGE,"original link output exact image")
    need(not A.raw(cold+"link.stderr",{"bytes":lp["stderr_bytes"],"sha256":lp["stderr_sha256"]}),"original link empty stderr")
    for i,child in enumerate(n["children"]):
        exe=ORIGINAL+cold+"toolchain/"+("stack-module-compiler"if i<64 else"stack-linker-session")
        equal(child,{"argv":[exe],"cwd":ORIGINAL+cold.rstrip("/"),"env":{"PATH":""},"executable":exe},"exact65 observed argv cwd environment and executable")
    compiler=A.raw(cold+"toolchain/stack-module-compiler");linker=A.raw(cold+"toolchain/stack-linker-session")
    need(pin(compiler)["sha256"]==build["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
         and pin(linker)["sha256"]==build["linker_sha256"]=="9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322","original compiler/linker complete binaries")
    need(compiler==A.raw("toolchain/build/inputs/stack-module-compiler")and linker==A.raw("toolchain/build/candidate-linker"),"toolchain to original65 whole tool join")
    relation=A.doc(A.bind(n["executed_builder_relation"],"native/builder-relation"))
    before=A.raw("prepared/installed/package/source82/tools/current_runtime/build.py",relation["original"])
    after=A.raw(A.bind(n["executed_builder"],"native/executed-builder"),relation["derived"])
    old,new=relation["before_utf8"].encode(),relation["after_utf8"].encode()
    at=relation["offset"];need(before.count(old)==1 and after.count(new)==1 and before[at:at+len(old)]==old and after[at:at+len(new)]==new,"unique original linker-only source relation")
    need(before[:at]+new+before[at+len(old):]==after and after[:at]+old+after[at+len(new):]==before,"complete original builder forward and inverse")
    need(relation["forward_complete_bytes_equal"]is True and relation["reverse_complete_bytes_equal"]is True,"original relation booleans")
    return n,build,{"all64_sources_objects_terminals":units,"all65_exact_child_roles":n["children"],"link_payload":pin(request),"all64_objects_ordered_payload_equal":True,"whole_executed_builder_forward_inverse":True}

def machine_records(source,obj,claimed):
    # Independent read-only recomputation of source call sets, object stack
    # metadata, native prologue frame amounts, symbol roles and all row bits.
    need(obj[:6]==b"\x7fELF\x02\x01"and len(obj)>=64,"whole ELF64 object")
    table=struct.unpack_from("<Q",obj,40)[0];nsec=struct.unpack_from("<H",obj,60)[0]
    need(nsec==9 and 0<table<=len(obj)-nsec*64,"complete original ELF section table")
    sec=[struct.unpack_from("<IIQQQQIIQQ",obj,table+i*64)for i in range(nsec)]
    for s in sec[1:]:need(0<=s[4]<=len(obj)and 0<=s[5]<=len(obj)-s[4],"bounded ELF section")
    text_at,text_len=sec[1][4:6];sym_at,sym_len=sec[2][4:6];str_at,str_len=sec[3][4:6];meta_at,meta_len=sec[7][4:6];stk_at,stk_len=sec[8][4:6]
    need(obj[stk_at:stk_at+8]==b"HIASTK03"and stk_len>=64,"original whole stack metadata header")
    hdr=struct.unpack_from("<8Q",obj,stk_at);n,width=hdr[2],hdr[5]
    names=[];bodies={};current=None
    for line in source.decode("utf-8","strict").splitlines():
        if line.startswith("fn "):
            name=line[3:line.index("(")];need(name not in names,"distinct complete HIA declarations");names.append(name)
            current=None if line.endswith("external()")else name
            if current is not None:bodies[current]=[]
        elif current is not None:
            bodies[current].append(line)
            if line=="end":current=None
    need(n==len(names)and 0<n<=CAPS["functions"]and width==(n+7)//8 and 64+n*64+n*width<=stk_len,"all source and metadata declarations and matrix")
    ids={name:i for i,name in enumerate(names)};rows=[];exports={};imports={};occurrences=[]
    for i,name in enumerate(names):
        at=stk_at+64+i*64
        ordinal,offset,size,declared,symbol,imported,slots,reserved=struct.unpack_from("<8Q",obj,at)
        need(ordinal==i and imported in(0,1)and reserved==0,"exact whole function stack record")
        targets=re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',"\n".join(bodies.get(name,[])))
        need(all(t in ids for t in targets),"complete source calls declared")
        calls=sorted({ids[t]for t in targets if t!=name});occurrences.extend(targets)
        matrix=stk_at+64+n*64+i*width
        actual=[j for j in range(n)if obj[matrix+j//8]&(1<<(j%8))]
        equal(actual,calls,"actual whole source-to-stack call matrix")
        frame=0
        if imported:
            need(name not in bodies and declared==offset==size==slots==0,"import contains no body or machine frame")
        else:
            need(name in bodies and 0<=offset<=text_len and 0<size<=text_len-offset,"defined function bounded text")
            code=obj[text_at+offset:text_at+offset+size];need(code[:4]==b"\x55\x48\x89\xe5","native original frame prologue")
            cursor=4
            while code[cursor:cursor+3]==b"\x48\x81\xec":
                need(cursor+11<=len(code),"complete frame probe")
                amount=struct.unpack_from("<I",code,cursor+3)[0]
                need(1<=amount<=4096 and code[cursor+7:cursor+11]==b"\x48\x8b\x04\x24","original page frame probes")
                frame+=amount;cursor+=11
            need(frame==declared==(slots+2)*16+576,"entire decoded and declared frame equality")
        if symbol:
            need(symbol*24+24<=sym_len,"bounded whole symbol")
            start=str_at+struct.unpack_from("<I",obj,sym_at+symbol*24)[0];need(str_at<=start<str_at+str_len,"symbol string bounds")
            end=obj.find(b"\0",start,str_at+str_len);need(end>=start and obj[start:end].decode()==name,"whole symbol exact source name")
            (imports if imported else exports)[name]=i
        rows.append({"name":name,"ordinal":i,"offset":offset,"size":size,"decoded_frame":frame,"imported":bool(imported),"calls_from_source":calls,"symbol":symbol,"stack_record_offset":at})
    got={"source_sha256":pin(source)["sha256"],"object_sha256":pin(obj)["sha256"],"text_sha256":pin(obj[text_at:text_at+text_len])["sha256"],"text_at":text_at,"metadata_at":meta_at,"metadata_bytes":meta_len,"stack_at":stk_at,"stack_bytes":stk_len,"function_count":n,"row_bytes":width,"records":rows,"exports":exports,"imports":imports}
    equal(got,claimed,"complete independent metadata frame and call record proof")
    return got,sum(t in imports for t in occurrences)
def independent_paths(decoded):
    # Explicit depth-first dynamic evaluation, independent of the original
    # queue-of-parent-counts implementation. Reject every back edge.
    exports={}
    for i,u in enumerate(decoded):
        for name,ordinal in u["exports"].items():
            need(name not in exports,"one whole global export");exports[name]=(i,ordinal)
    edges={};weight={}
    for i,u in enumerate(decoded):
        for j,r in enumerate(u["records"]):
            key=(i,j)
            if r["imported"]:
                need(r["name"]in exports,"every imported stack target resolved");targets=[exports[r["name"]]];cost=0
            else:targets=[(i,v)for v in r["calls_from_source"]];cost=r["decoded_frame"]+16
            edges[key]=targets;weight[key]=cost
    state={};values={}
    for root in edges:
        if root in values:continue
        todo=[(root,0)];state[root]=1
        while todo:
            node,pos=todo[-1];targets=edges[node]
            if pos<len(targets):
                target=targets[pos];need(target in edges,"actual graph target exists");todo[-1]=(node,pos+1)
                if target in values:continue
                need(state.get(target)!=1,"source graph cycle rejected")
                state[target]=1;todo.append((target,0))
            else:
                values[node]=weight[node]+max((values[t]for t in targets),default=0);state[node]=2;todo.pop()
    paths={str(i)+":"+str(j):v for(i,j),v in values.items()};maximum=max(values.values())
    return {"maximum_path_bytes":maximum,"required_stack_bytes":maximum+4096,"reserved_helper_and_startup_bytes":4096,"sum_all_frames_bytes":sum(weight.values()),"per_function_path_bytes":paths}
def admit_machine(A,outer,native,build):
    d=A.doc("machine/result/REPORT.json");equal(d,outer["machine_result"],"complete original machine inner/outer")
    need(d["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and d["error"]is None and d["units_decoded"]==64 and d["observed_nice"]==19,"actual original machine status")
    no_grant(d,("runtime_qualified","full_pytorch_rewrite_complete","historical_H_job_completion_claimed","native_execution","torch_execution","compiler_execution","linker_execution","original_source_semantic_admission_inherited"))
    need(d["full_SOURCE_admission"]is None and d["numerical_qualification"]is None and d["cgroup_qualification"]is None,"original machine qualification boundary")
    for k in("all110_files_fully_read","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","all_canonical_input_versions_unchanged","all_ci_metadata_versions_unchanged","all_inputs_unchanged","whole_stack_longest_path_recomputed","original65_process_records_fully_verified","original65_child_argv_cwd_env_runtime_observed"):need(d[k]is True,"original whole machine predicate "+k)
    equal(d["native"],native["native"],"machine/native same full image");equal(d["original65"],native["build"],"machine/native same full build");equal(d["original_limits"],CAPS,"machine original14")
    req=A.doc(A.bind(d["request"],"machine/request"));equal(req["argv"],outer["process"]["argv"][4:],"machine exact argv")
    equal(req["original14_limits"],CAPS,"machine request caps");need(req["required_memory_max_bytes"]==4294967296 and req["required_timeout_seconds"]==600 and req["qualification"]is None,"machine request original limits")
    need(A.raw("machine/result/CONTROLLER.py")==A.raw("prepared/formal/MACHINE64.py"),"whole exact executed original machine reader")
    hand=A.doc("machine/result/HANDOFF.json");A.bind(hand["report"],"machine/handoff-report")
    for key in("status","native","source_index","complete_machine_proof"):equal(hand[key],d[key],"whole machine handoff "+key)
    need(hand["full_SOURCE_admission"]is None and hand["numerical_qualification"]is None,"handoff no admission")
    A.bind(d["complete_machine_proof"]["compressed"],"machine/packed-proof")
    equal(short(d["complete_machine_proof"]["compressed"]),PACKED,"exact compressed proof pin");equal(d["complete_machine_proof"]["decoded"],DECODED,"exact decoded proof pin")
    packed=A.raw("machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",PACKED)
    zz=zlib.decompressobj();raw=zz.decompress(packed,DECODED["bytes"]+1)
    need(zz.eof and not zz.unused_data and not zz.unconsumed_tail and short(pin(raw))==DECODED,"entire fixed single zlib proof EOF")
    proof=parse(raw);need(enc(proof)==raw,"entire canonical JSON proof unchanged")
    need(proof["schema"]=="heptatorch.current110.ci-machine64.complete-proof.v1"and proof["execution_origin"]==d["execution_origin"]=="new-independent-CI-execution","new exact original proof identity")
    for pk,dk in(("native","native"),("source_index","source_index"),("complete_ci65_binding","complete_ci65_binding"),("original_build","original65"),("original_limits","original_limits")):equal(proof[pk],d[dk],"entire proof-to-report "+pk)
    equal(proof["original_processes"],native["preserved_original_process_records"],"proof all65 actual terminals");equal(proof["runtime_observed_children"],native["children"],"proof all65 actual child roles")
    for k in("all64_call_matrices_recomputed","all64_machine_frames_decoded","original65_child_argv_cwd_env_runtime_observed"):need(proof[k]is True,"complete proof "+k)
    for k in("native_executed","historical_H_job_completion_claimed","outer_cgroup_verified_by_this_reader"):need(proof[k]is False,"original proof scope "+k)
    need(proof["full_SOURCE_admission"]is None and proof["numerical_qualification"]is None,"proof original false/null boundary")
    actual=A.doc(A.bind(d["complete_ci65_binding"],"machine/complete65-binding"))
    equal(actual["original_process_records"],proof["original_processes"],"complete65 binding terminals");equal(actual["runtime_observed_children"],proof["runtime_observed_children"],"complete65 binding observed process roles")
    index=A.doc(A.bind(d["source_index"],"machine/source-index"));need(index["source_origin_index"]is None and index["historical_H_source_index_fabricated"]is False,"no fabricated historical source index")
    equal(index["original_limits"],CAPS,"canonical source14caps")
    for group,n in(("source82",82),("client14",14),("canonical_client14",14)):
        need(len(index[group])==n,"whole original canonical group "+group)
        for name,row in index[group].items():A.bind(row,"machine/index/"+group+"/"+name)
    equal(index["counts"],d["expected_source_counts"],"canonical population to machine input")
    need(len(proof["units"])==64 and [u["name"]for u in proof["units"]]==[u["name"]for u in build["units"]],"whole same ordered64 proof")
    dec=[];calls=0;unitrows=[]
    for u,b in zip(proof["units"],build["units"]):
        name=u["name"];s=A.raw(A.bind(u["cold_source"],"machine/cold/"+name));o=A.raw(A.bind(u["object"],"machine/object/"+name))
        original=A.raw(A.bind(u["original_source"],"machine/original/"+name));need(s==original,"entire original and actual compiler source")
        need(not A.raw(A.bind(u["stderr"],"machine/stderr/"+name)),"entire zero stderr")
        equal(u["counts"],{k:b[k]for k in("functions","blocks","instructions")},"same whole unit source counts")
        got,count=machine_records(s,o,u["decoded"]);need(count==u["imported_call_occurrences"],"all imported call occurrences")
        dec.append(got);calls+=count;unitrows.append({"name":name,"all_function_records":len(got["records"]),"defined_records":sum(not r["imported"]for r in got["records"]),"imports":len(got["imports"]),"exports":len(got["exports"]),"imported_call_occurrences":count,"source":pin(s),"object":pin(o)})
    need(calls==d["imported_call_occurrences"]==native["all64_imported_call_occurrences"]==26763,"whole exact26763 imported occurrences")
    stack=independent_paths(dec);equal(stack,proof["complete_stack"],"all8487 independent full stack paths")
    equal({k:v for k,v in stack.items()if k!="per_function_path_bytes"},d["stack"],"whole report stack");equal(d["stack"],build["stack"],"original65 and machine stack")
    need(len(stack["per_function_path_bytes"])==8487 and stack["maximum_path_bytes"]==466080 and stack["required_stack_bytes"]==470176 and stack["required_stack_bytes"]<=CAPS["stack_bytes"],"all original path population and cap")
    startup=A.doc(A.bind(d["complete_current_image_startup_stack"],"machine/startup"));equal(startup,proof["complete_current_startup"],"complete startup proof join")
    need(A.raw("machine/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json")==A.raw("native/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json"),"complete native-machine original startup proof")
    image=A.raw("native/result/cold/heptatorch",IMAGE);header=bytes.fromhex(startup["complete_header_hex"])
    need(header==image[:4096]and short(pin(header))==startup["complete_header"]and startup["current_native"]==IMAGE,"complete original header and whole image binding")
    need(startup["required_stack_bytes"]==470176 and startup["reserved_usable_bytes"]>=470176 and startup["guard_bytes_each"]==4096 and startup["maximum_image_bytes"]==CAPS["image_bytes"]and startup["maximum_stack_bytes"]==CAPS["stack_bytes"],"startup stack and original limits")
    summary={"complete_machine_proof":d["complete_machine_proof"],"full_decoded_proof_verified":True,"all_function_paths":8487,"all_original_processes":65,"all_units":64}
    equal(summary,outer["machine_proof_readback"],"complete original outer proof readback")
    A.walk(proof,"decoded-whole-original-machine-proof");A.walk(d,"machine/result/REPORT.json");A.walk(actual,"machine/result/COMPLETE_CI65_ACTUAL_BINDING.json")
    return d,summary,{"proof":pin(raw),"compressed":pin(packed),"all64_units":unitrows,"all8487_source_call_matrices_and_frame_prologues_recomputed":True,"all8487_stack_paths_recomputed":True,"all_imported_call_occurrences":calls,"stack":{k:v for k,v in stack.items()if k!="per_function_path_bytes"},"archived_machine_or_HIA_header_controller_executed":False,"full_x86_instruction_semantics_reexecuted":False}

def rejection_controls(stages,A):
    base=stages["native"];cases=[]
    def add(name,edit):
        d=copy.deepcopy(base);edit(d)
        try:check_stage_contract("native",d)
        except(ValueError,KeyError,TypeError):cases.append({"name":name,"rejected":True})
        else:raise ValueError("stage metadata mutant accepted: "+name)
    add("different_head",lambda d:d.__setitem__("head","0"*40))
    add("different_stage",lambda d:d.__setitem__("stage","machine"))
    add("nonterminal_status",lambda d:d.__setitem__("status","RUNNING"))
    add("qualification_claim",lambda d:d.__setitem__("runtime_qualified",True))
    add("different_run_unit",lambda d:d["limits"].__setitem__("service","heptatorch-current110-native-0-1"))
    add("memory_cap_changed",lambda d:d["limits"].__setitem__("aggregate_memory_max_bytes",4294967297))
    add("memory_cap_float",lambda d:d["limits"].__setitem__("aggregate_memory_max_bytes",4294967296.0))
    add("outer_seconds_changed",lambda d:d["limits"].__setitem__("runtime_max_seconds",601))
    add("wrong_nice",lambda d:d["limits"].__setitem__("nice",19))
    add("hidden_CPU_quota",lambda d:d["limits"].__setitem__("service_CPU_quota",100))
    add("ancestor_quota_changed",lambda d:d["limits"]["ancestor_CPU_limits"][1].__setitem__("cpu_max","1000 100000"))
    add("duplicate_raw_service_property",lambda d:d["limits"].__setitem__("systemctl_stdout",d["limits"]["systemctl_stdout"]+"MemoryMax=4294967296\n"))
    add("wrong_observed_membership",lambda d:d["limits"].__setitem__("cgroup_membership","0::/foreign\n"))
    add("wrong_actual_argv",lambda d:d["process"]["argv"].__setitem__(4,ORIGINAL+"prepared/formal/MACHINE64.py"))
    add("wrong_child_cwd",lambda d:d["process"].__setitem__("cwd","/tmp"))
    add("nonzero_terminal",lambda d:d["process"].__setitem__("exit_code",1))
    add("false_stdout_EOF",lambda d:d["process"].__setitem__("stdout_EOF",False))
    add("unreaped",lambda d:d["process"].__setitem__("child_reaped",False))
    add("descendant_still_present",lambda d:d["process"].__setitem__("child_cgroups",["child"]))
    add("another_cgroup_member",lambda d:d["process"].__setitem__("cgroup_members_after_child_exit",d["process"]["cgroup_members_after_child_exit"]+"99999\n"))
    add("actual_wall_exceeded",lambda d:d["process"].__setitem__("elapsed_seconds",600.01))
    add("stream_role_swapped",lambda d:d["process"]["stdout"].__setitem__("path",ORIGINAL+"machine/child.stdout"))
    add("actual_oom_kill",lambda d:d.__setitem__("memory_events_after",d["memory_events_after"].replace("oom_kill 0","oom_kill 1")))
    add("incomplete_input_recheck",lambda d:d.__setitem__("all_watched_inputs_unchanged",False))
    return {"scope":"copies of original metadata, no system service or archived controller executed","original_four_positive_contracts":4,"actual_rejected_mutants":len(cases),"cases":cases}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--artifact-root",type=Path,required=True);ap.add_argument("--api",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual original read-only60/90/512MiB/nice19")
    signal.alarm(90);start=time.monotonic();cpu=time.process_time();out=ordinary(args.output);out.mkdir(parents=True,exist_ok=False)
    A=Archive(args.artifact_root);api=admit_api(ordinary(args.api));prep=admit_preparation(A)
    final=A.doc("final/REPORT.json")
    need(final["schema"]=="heptatorch.current88f4.complete-ci-result.v1"and final["status"]=="PASS_CURRENT_RELEASE_FOUR_ORIGINAL_STAGES_AND_FRESH_IMAGE"and final["head"]==HEAD and final["suffix"]==SUFFIX,"same original final successful CI identity")
    no_grant(final);need(final["original_source_job11116"]=="UNKNOWN"and final["native_or_compiler_executed_by_reader"]is False and final["all_complete_inputs_unchanged"]is True and final["whole_fresh_image_equal_installed"]is True,"original final boundary and byte claims")
    equal(final["all_original14_limits"],CAPS,"final original14 caps");equal(final["source_counts"],COUNTS,"final complete source population");equal(final["source"],SOURCE,"final source pin");equal(final["native"],IMAGE,"final image pin")
    A.bind(final["preparation"],"final/preparation");equal(final["whole_controls"],prep["preparation"]["formal"]["controls"],"all original complete control bindings")
    stages={};contracts=[]
    for stage in STATUSES:
        d=A.doc(stage+"/REPORT.json");stages[stage]=d;contracts.append(check_stage_contract(stage,d))
        equal(A.doc(stage+"/OBSERVED_LIMITS.json"),d["limits"],"entire independent original limits file")
        equal(A.doc(stage+"/CHILD.json"),d["process"],"entire independent original terminal file")
        initial=A.doc(stage+"/START.json")
        need(initial["status"]=="FAIL"and initial["stage"]==stage and initial["head"]==HEAD,"original fail-initialized START preserved")
        no_grant(initial,("runtime_qualified","full_pytorch_rewrite_complete","H_original_job_completed"))
        equal(final["stages"][stage],{k:d[k]for k in("status","limits","process")},"all original final stage joins")
        for role in("stdout","stderr"):A.bind(d["process"][role],stage+"/"+role)
        A.walk(d,stage+"/REPORT.json")
    source=stages["source"]["source_result"];equal(parse(A.raw("source/child.stdout")),source,"whole source stdout and complete source report")
    need(source["source_files"]==110 and source["all_inputs_unchanged"]is True and source["native_tools_executed"]is False and source["source_bytes"]==33332276==sum(row["bytes"]for row in prep["source_profile"]["files"].values())and source["source"]["source_sha256"]==SOURCE["sha256"],"all original whole source facts")
    no_grant(source);equal({k:source["source"][k]for k in COUNTS},COUNTS,"whole exact original source counts");equal(source["original14_limits"],CAPS,"source all14limits");equal(source["profile"],PROFILE,"source profile exact")
    toolchain=admit_toolchain(A,stages["toolchain"]);native,build,native_detail=admit_native(A,stages["native"]);machine,proof_summary,machine_detail=admit_machine(A,stages["machine"],native,build)
    equal(final["complete_machine_proof"],proof_summary,"final entire proof join")
    tc_out=parse(A.raw("toolchain/child.stdout"));need(tc_out["status"]==toolchain["status"]and tc_out["actual_native_processes"]==4,"whole toolchain stdout");equal(tc_out["products"],toolchain["products"],"toolchain stdout products")
    nlines=[parse(x)for x in A.raw("native/child.stdout").splitlines()];need(len(nlines)==2 and nlines[0]["status"]==build["status"]and nlines[1]["status"]==native["status"],"whole native both result lines")
    equal({"bytes":build["native_bytes"],"sha256":nlines[0]["native_sha256"]},IMAGE,"native first stdout identity")
    need(nlines[1]["error"]is None,"native stdout error null")
    for key in("report","handoff"):A.bind(nlines[1][key],"native/stdout/"+key)
    equal(nlines[1]["native"],native["native"],"native stdout image")
    mout=parse(A.raw("machine/child.stdout"));need(mout["status"]==machine["status"]and mout["error"]is None and mout["units_decoded"]==64,"whole machine stdout")
    for key in("report","handoff"):A.bind(mout[key],"machine/stdout/"+key)
    equal(mout["stack"],machine["stack"],"machine stdout full stack")
    installed=A.raw("prepared/installed/bin/heptatorch",IMAGE);fresh=A.raw("native/result/cold/heptatorch",IMAGE);need(installed==fresh,"whole independently rebuilt image equals entire installed release image")
    for doc in("native/result/COMPLETE_INPUT_READBACK.json","native/result/COMPLETE110_INPUT_BINDING.json","native/result/ORIGINAL65_PRODUCT_READBACK.json","native/result/REPORT.json","native/result/cold/build.json","final/REPORT.json"):A.walk(A.doc(doc),doc)
    controls=rejection_controls(stages,A)
    A.unchanged()

    binding_doc={"schema":"heptatorch.actual-release-ci.complete-read-only-bindings.v1","original_absolute_root":ORIGINAL,"new_readback_root":str(A.complete),"only_content_path_mapping":True,"historical_original_inodes_or_cgroups_reobserved":False,"all_archived_complete_content_links":A.links,"external_original_pin_records_only":A.external,"external_original_bodies_not_claimed_read":True,"full_new_original445_physical_reads":A.identities,"all445_member_pins":A.members}
    binding_row=put(out/"COMPLETE_ROLE_BINDINGS.json",enc(binding_doc))
    detail_row=put(out/"COMPLETE_NATIVE_MACHINE_READBACK.json",enc({"native":native_detail,"machine":machine_detail,"four_service_contracts":contracts,"original_preparation":{k:prep["preparation"][k]for k in("limits_before","limits_after","aggregate_preparation_CPU_usec","installer_process")},"rejection_controls":controls}))
    report={"schema":"heptatorch.actual-release-ci53158700951.independent-admission.v1","status":"PASS_COMPLETE_ORIGINAL_RELEASE_CI_READ_ONLY_ADMISSION","run_id":RUN,"artifact_id":ARTIFACT,"attempt":1,"head":HEAD,"archive":ARCHIVE,"all445_original_members":445,"all_original_decoded_bytes":158329345,"complete_contiguous_ZIP_local_central_descriptors_CRC_SHA_Git_SHA_DEFLATE_EOF":True,"all_original_modes_checked":True,"all130_original_installed_release_files":130,"all113_source_package_files":113,"all14_original_limits":CAPS,"whole_fresh_image_equal_installed":True,"source":SOURCE,"image":IMAGE,"source_counts":COUNTS,"actual_original_four_stage_seconds":{k:d["process"]["elapsed_seconds"]for k,d in stages.items()},"all_original_system_service_properties_verified":True,"same_original_preparation_CPU120_wall180_memory2GiB_verified":True,"all_original_four_stage_memory4GiB_wall600_verified":True,"all_four_original_stream_pairs_fully_hashed":True,"all65_original_terminal_records_and120second_bounds":True,"all64_complete_compiler_inputs_objects_and_stderr":True,"whole_link_request_from_all64_original_objects_equal":True,"all_four_original_toolchain_processes_bound":True,"all8487_machine_records_frames_call_rows_and_stack_paths_recomputed":True,"all26763_original_imported_call_occurrences":26763,"original_stack":machine["stack"],"complete_proof":{"compressed":PACKED,"decoded":DECODED},"whole_API_records":api,"complete_role_bindings":binding_row,"complete_native_machine_readback":detail_row,"original_complete_archive_verifier":read(A.root/"VERIFY_COMPLETE_ARTIFACT.py")[1],"original_complete_archive_census":A.census_row,"original_public_download":read(A.root/"DOWNLOAD.json")[1],"actual_reader_limits":{"CPU_seconds":60,"wall_seconds":90,"RLIMIT_AS_bytes":536870912,"nice":19},"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"archived_controllers_executed":False,"CI_native_compiler_VM_reexecuted":False,"systemd_or_network_executed_by_admission":False,"fresh_historical_resource_observation_claimed":False,"runtime_qualified":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False,"default_qualification_changed":False,"original_source_job11116":"UNKNOWN"}
    need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual read-only measured limits")
    r=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":r,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"],"all_original_members":445,"all_original_tool_processes":69,"all8487_recomputed_paths":8487},sort_keys=True),flush=True)
if __name__=="__main__":main()
