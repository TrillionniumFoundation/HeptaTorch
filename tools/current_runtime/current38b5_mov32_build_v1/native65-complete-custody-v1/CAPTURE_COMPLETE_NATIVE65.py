#!/usr/bin/env python3
"""Capture one completed38b5+MOV32 source/tool/native65 snapshot; no execution."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1")
NATIVE="native38b5a8b2-mov32-local-v1"
CAPS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
SOURCE={"bytes":15866790,"sha256":"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}
IMAGE={"bytes":16441344,"sha256":"0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d"}
PROFILE={"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}
REPORT={"bytes":214467,"sha256":"471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5"}
COUNTS={"functions":4540,"blocks":44504,"instructions":210332,"units_planned":64}
TOP={"PREPARE_COMPACT_RUNTIME.py":(7796,"5d3a7c3e0341699ed70a4a109572887bebd7065d8efb265f0b08cdcd14d16890"),"RUN_COMPACT_NATIVE65_ONCE.py":(12205,"58f008a64b75194778c4eeebbfdf3a03b9e946f41f382a9ee9bb96ef835fe470"),"COMPLETE_COMPILER_BINDING_INVERSE.json":(317935,"b238ec66ea53047a31c6803bfb199efc0da88c7c315cda0cd13009ea57bae0c5"),"PREPARATION_REPORT.json":(179942,"e991871f86dc82d27f88b8ad7df1369245d57e05ca554d3b086230e99d869c93"),"basis/ENTRY.py":(11421,"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20")}
EXECUTOR=("NATIVE65_EXEC_FINAL.json","NATIVE65_EXEC_FIRST.json","PREPARATION_EXEC_FINAL.json","PREPARATION_EXEC_FIRST.json","RELEASE_BUILD_FINAL.json","RELEASE_BUILD_FIRST.json","RELEASE_COMMANDS.json","RELEASE_DERIVER_V1_FAILURE.json","RELEASE_DERIVER_V2_FINAL.json","RELEASE_INSTALL_FINAL.json","RELEASE_INSTALL_FIRST.json","RELEASE_SMOKE_FINAL.json","RELEASE_SMOKE_FIRST.json","RELEASE_SMOKE_REQUEST_BINDING.json")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return {k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def equal(a,b,m):need(enc(a)==enc(b),m)
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(x):raise ValueError("nonfinite:"+x)
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def ordinary(p):
    p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"no symlink path");return p
def read(p,want=None):
    p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"ordinary file")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(fields(a)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==a.st_size,"whole stable EOF")
        row={"path":str(p),**pin(b),"physical_fields":fields(a)}
        if want:
            for k in("bytes","sha256","git_blob_sha"):
                if k in want:equal(row[k],want[k],"whole fixed "+k+" "+str(p))
        return b,row
    finally:os.close(fd)
def put(p,b,mode=0o644):
    p=ordinary(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write")
    p.chmod(mode);raw,row=read(p);need(raw==b and stat.S_IMODE(row["physical_fields"][2])==mode,"whole created bytes/mode")
    return row
def rel(n):
    q=PurePosixPath(n);need(type(n)is str and n and q.as_posix()==n and not q.is_absolute()and ".."not in q.parts and "."not in q.parts and "\\"not in n and "\0"not in n,"safe relative member");return q
def bounded():
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual60CPU90wall512MiB nice19")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90)
def main():
    a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);x=a.parse_args();bounded();start,cpu=time.monotonic(),time.process_time()
    out=ordinary(x.output);out.mkdir(parents=True,exist_ok=False)
    chosen={}
    for name,want in TOP.items():read(ROOT/name,{"bytes":want[0],"sha256":want[1]});chosen[name]=ROOT/name
    for directory,count,total in(("package",113,33481763),("toolchain",2,1167360),(NATIVE,204,91269375)):
        d=ROOT/directory;items=[]
        for p in d.rglob("*"):
            need(not p.is_symlink(),"no selected symlink")
            if p.is_file():items.append(p)
        need(len(items)==count and sum(p.stat().st_size for p in items)==total,"complete fixed "+directory)
        for p in items:chosen[p.relative_to(ROOT).as_posix()]=p
    # These14 filenames freeze the observed executor snapshot; later release
    # directories and later added executor files do not enter this snapshot.
    for name in EXECUTOR:chosen["executor-original/"+name]=ROOT/"executor-original"/name
    need(len(chosen)==338,"exact selected source/tools/native/controls/receipts")
    rows=[]
    for name,p in sorted(chosen.items()):
        rel(name);b,row=read(p);rows.append({"name":"original/"+name,"original_relative_path":name,"original_path":str(p),"original_nine_fields":row["physical_fields"],"mode":stat.S_IMODE(row["physical_fields"][2]),**pin(b)})
    byname={r["original_relative_path"]:r for r in rows}
    def body(name,want=None):
        b,row=read(chosen[name],byname[name]);need(row["physical_fields"]==byname[name]["original_nine_fields"],"selected entity unchanged")
        if want:equal(short(pin(b)),want,"exact role content")
        return b
    native=parse(body(NATIVE+"/REPORT.json",REPORT));profile=parse(body("package/PROFILE.json",PROFILE));prep=parse(body("PREPARATION_REPORT.json"))
    need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["whole_inputs_after_equal"]is True,"actual original native65 PASS terminal")
    need(native["elapsed_seconds"]==81.29251570299675 and native["elapsed_seconds"]<=600 and native["original_wall_seconds"]==600 and native["original_per_tool_wall_seconds"]==120 and native["requested_memory_bytes"]==4294967296,"actual original native budget")
    for k in("aggregate_cgroup_enforced","hard_resource_qualification","runtime_qualified","native_application_executed","historical_H_job_completion_claimed","whole_machine_readback"):need(native[k]is False,"original native scope "+k)
    equal(native["original14_limits"],CAPS,"native original14");equal(profile["original14_limits"],CAPS,"profile original14");equal(profile["source_counts"],COUNTS,"whole source population")
    equal(native["source"],SOURCE,"same runtime pin");body("package/source82/tools/current_runtime/source/runtime.hepta",SOURCE)
    need(len(profile["files"])==110,"all110 source/client bodies")
    for n,w in profile["files"].items():body("package/"+str(rel(n)),{"bytes":w["bytes"],"sha256":w["sha256"]})
    for k in("builder","stack_inspector"):body("package/"+profile[k]["path"],short(profile[k]))
    need(prep["status"]=="PASS_COMPLETE113_SOURCE_AND_COMPILER_BINDING_ONLY"and prep["native_executed"]is False and prep["runtime_qualified"]is False and prep["full_pytorch_rewrite_complete"]is False,"whole original preparation scope")
    equal({k:prep["source_check"][k]for k in COUNTS},COUNTS,"entire original preparation population")
    relation=parse(body("COMPLETE_COMPILER_BINDING_INVERSE.json"))
    for k in("whole_forward_and_inverse","all111_other_bodies_equal","all_HIA_source_and_client_bytes_unchanged","all_original_resource_limits_preserved"):need(relation[k]is True,"original relation "+k)
    oldp=relation["before_profile_complete_utf8"].encode();newp=relation["after_profile_complete_utf8"].encode()
    need(newp==body("package/PROFILE.json"),"whole new profile relation")
    pa,pb=parse(oldp),parse(newp);equal(relation["profile_fields_changed"],["toolchain.compiler","builder.sha256"],"only two profile bindings")
    pa["toolchain"]["compiler"]=copy_compiler=pb["toolchain"]["compiler"];pa["builder"]["sha256"]=pb["builder"]["sha256"];equal(pa,pb,"all other complete profile fields equal")
    oldb=relation["before_builder_complete_utf8"].encode();newb=relation["after_builder_complete_utf8"].encode();need(newb==body("package/tools/current_runtime/build.py"),"whole new builder relation")
    oldlit=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n';newlit=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
    need(oldb.count(oldlit)==1 and newb.count(newlit)==1 and oldb.replace(oldlit,newlit,1)==newb and newb.replace(newlit,oldlit,1)==oldb,"whole one-constant active builder inverse")
    oldc=relation["before_controller_complete_utf8"].encode();newc=relation["after_controller_complete_utf8"].encode();need(newc==body("RUN_COMPACT_NATIVE65_ONCE.py"),"whole active controller relation")
    v=oldc
    for e in relation["controller_edits"]:
        a,b=e["before"].encode(),e["after"].encode();need(e["occurrences"]==1 and v.count(a)==1,"exact controller edit");v=v.replace(a,b,1)
    need(v==newc,"whole controller forward")
    for e in reversed(relation["controller_edits"]):
        a,b=e["before"].encode(),e["after"].encode();need(v.count(b)==1,"exact inverse occurrence");v=v.replace(b,a,1)
    need(v==oldc,"whole controller reverse")
    cold=NATIVE+"/cold/";build=parse(body(cold+"build.json",{"bytes":106816,"sha256":"4ebf72ca78469505060a342732b0ede4cb1a731a762955e79f9d13a36df8ed7d"}))
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["all_inputs_unchanged"]is True and build["link_exit"]==0,"whole new original65 build")
    equal(build["limits"],CAPS,"build original14");equal({k:build[k]for k in COUNTS},COUNTS,"build complete population")
    need(build["source_sha256"]==SOURCE["sha256"]and build["native_sha256"]==IMAGE["sha256"]and build["native_bytes"]==IMAGE["bytes"],"build source/image")
    body(cold+"runtime.hepta",SOURCE);body(cold+"heptatorch",IMAGE)
    need(len(build["units"])==64 and len(build["processes"])==65 and len(native["products"]["objects"])==64,"all64objects65terminals")
    equal(build["processes"],native["products"]["actual_tool_processes"],"entire original65 process records")
    objects=[]
    for u,p in zip(build["units"],build["processes"]):
        name=u["name"];need(p["name"]==name,"exact unit process order")
        s=body(cold+name+".hepta",{"bytes":p["input_bytes"],"sha256":p["input_sha256"]});need(s==body("package/source82/tools/current_runtime/source/units/"+name+".hepta"),"whole actual compiler input equals package")
        o=body(cold+name+".o",{"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]});objects.append(o)
        need(not body(cold+name+".stderr",{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]})and u["compiler_exit"]==0 and u["object_bytes"]==len(o)and u["object_sha256"]==pin(o)["sha256"],"whole original output/stderr")
        need(len(s)<=CAPS["source_bytes"]and len(o)<=CAPS["object_bytes"],"original per-unit caps")
    for p in build["processes"]:need(type(p["exit_code"])is int and p["exit_code"]==0 and p["started"]is True and p["stdout_EOF"]is True and p["stderr_EOF"]is True and 0<=p["elapsed_seconds"]<=120 and not p.get("timed_out",False),"all65 original terminal bounds")
    link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
    need(link==body(cold+"link.request.bin")and len(link)<=CAPS["link_bytes"],"whole original ordered link input")
    lp=build["processes"][-1];need(lp["name"]=="link"and not body(cold+"link.stderr")and short(pin(link))=={"bytes":lp["input_bytes"],"sha256":lp["input_sha256"]}and IMAGE=={"bytes":lp["stdout_bytes"],"sha256":lp["stdout_sha256"]},"whole original final linker process")
    for name,key in(("stack-module-compiler","compiler"),("stack-linker-session","linker")):
        b=body("toolchain/"+name,profile["toolchain"][key]);need(b==body(cold+"toolchain/"+name)and pin(b)["sha256"]==build[key+"_sha256"],"complete exact new tools")
    del objects,link
    before=parse(body(NATIVE+"/PRE_BUILD_INPUT_BINDING.json"));equal(before["whole_inputs_before"],native["whole_inputs_before"],"whole original native before records")
    input_links=[]
    for path,w in native["whole_inputs_before"].items():
        need(path==w["path"]and path.startswith(str(ROOT)+"/"),"native input role within selected root");n=path[len(str(ROOT))+1:];body(n,short(w))
        input_links.append({"original":w,"member":"original/"+n,"captured_current_fields_equal_original":byname[n]["original_nine_fields"]==w["physical_fields"]})
    need(len(input_links)==116,"all original116 native inputs")
    first=parse(body("executor-original/NATIVE65_EXEC_FIRST.json"));last=parse(body("executor-original/NATIVE65_EXEC_FINAL.json"));need(first["session_id"]==88690 and last["exit_code"]==0,"unique original native exec terminal")
    final=parse(last["output"].encode());need(final["status"]==native["status"]and final["error"]is None and short(final["image"])==IMAGE and short(final["report"])==REPORT,"whole original executor result join")
    # Original preparation inputs are content-preserved by111 unchanged bodies,
    # three complete inline before texts, the retained linker, and one old
    # compiler. This is content custody, not inherited physical identity.
    reverse={(r["bytes"],r["sha256"]):{"member":r["name"]}for r in rows}
    for field in("before_profile_complete_utf8","before_builder_complete_utf8","before_controller_complete_utf8"):
        v=relation[field].encode();reverse[(len(v),pin(v)["sha256"])]={"inline_member":"original/COMPLETE_COMPILER_BINDING_INVERSE.json","UTF8_field":field}
    old_tool_path=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/native/result/cold/toolchain/stack-module-compiler")
    old_tool,otr=read(old_tool_path,{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"})
    er={"name":"referenced-original/retained-old-compiler","original_relative_path":None,"original_path":str(old_tool_path),"original_nine_fields":otr["physical_fields"],"mode":stat.S_IMODE(otr["physical_fields"][2]),**pin(old_tool)}
    rows.append(er);chosen[er["name"]]=old_tool_path;reverse[(len(old_tool),pin(old_tool)["sha256"])]={"member":er["name"]}
    prep_links=[]
    for path,w in prep["original_inputs"].items():
        key=(w["bytes"],w["sha256"]);need(key in reverse,"all recorded original preparation bytes available")
        prep_links.append({"original_path":path,"original":w,"body":reverse[key],"original_physical_identity_inherited":False})
    need(len(prep_links)==116,"full116 preparation input roles")
    bindings={"schema":"heptatorch.native38b5-mov32.complete-original-input-content-custody.v1","native116":input_links,"preparation116":prep_links,"original_native_and_preparation_execution_receipts_in_snapshot":True,"root_release_folder_or_image_reexecuted":False}
    br=put(out/"COMPLETE_INPUT_CONTENT_BINDINGS.json",enc(bindings))
    manifest={"schema":"heptatorch.native38b5-mov32.selected-complete-originals.v1","files":rows,"file_count":len(rows),"decoded_bytes":sum(r["bytes"]for r in rows),"selected_root":str(ROOT),"selected_immutable_directory_counts":{"package":113,"toolchain":2,NATIVE:204},"selected_top_files":list(TOP),"selected_executor_filenames":list(EXECUTOR),"release_directories_excluded":True,"later_root_growth_excluded":True,"extra_complete_old_compiler":er,"complete_input_content_bindings":short(br),"original_report":REPORT,"source":SOURCE,"image":IMAGE,"profile":PROFILE,"source_counts":COUNTS,"original14_limits":CAPS,"original_native_session":88690,"original_elapsed_seconds":81.29251570299675,"all_original_JSON_raw_bytes_preserved":True,"original_physical_identity_inherited":False,"native_compiler_model_reexecuted":False,"runtime_qualified":False,"aggregate_cgroup_qualification":False,"full_SOURCE_admission":None}
    mr=put(out/"MANIFEST.json",enc(manifest));zpath=out/"COMPLETE_ORIGINALS.zip"
    with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
        for name,b,mode in [("MANIFEST.json",enc(manifest),0o644),("COMPLETE_INPUT_CONTENT_BINDINGS.json",enc(bindings),0o644)]:
            i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|mode)<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        for r in rows:
            b,rr=read(Path(r["original_path"]),r);need(rr["physical_fields"]==r["original_nine_fields"],"whole selected input stable during capture")
            i=zipfile.ZipInfo(r["name"],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|r["mode"])<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    zraw,zrow=read(zpath);decoded=0
    with zipfile.ZipFile(io.BytesIO(zraw))as z:
        need(z.namelist()==["MANIFEST.json","COMPLETE_INPUT_CONTENT_BINDINGS.json"]+[r["name"]for r in rows],"complete exact ordered archive")
        need(z.read("MANIFEST.json")==enc(manifest)and z.read("COMPLETE_INPUT_CONTENT_BINDINGS.json")==enc(bindings),"whole manifest and binding")
        for r in rows:
            i=z.getinfo(r["name"]);h=struct.unpack_from("<IHHHHHIIIHH",zraw,i.header_offset);start_at=i.header_offset+30+h[-2]+h[-1];dec=zlib.decompressobj(-15);b=dec.decompress(zraw[start_at:start_at+i.compress_size],r["bytes"]+1)
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and b==z.read(i)and zlib.crc32(b)==i.CRC and short(pin(b))==short(r)and pin(b)["git_blob_sha"]==r["git_blob_sha"]and stat.S_IMODE(i.external_attr>>16)==r["mode"],"whole original CRC/SHA/GitSHA/DEFLATE EOF/mode")
            decoded+=len(b)
    parts=[]
    for i,offset in enumerate(range(0,len(zraw),196608)):
        b=zraw[offset:offset+196608];name="part-"+str(i).zfill(4)+".json";raw=enc({"schema":"heptatorch.native38b5-mov32.binary-part.v1","index":i,"offset":offset,"decoded":pin(b),"base64":base64.b64encode(b).decode()});p=put(out/name,raw);parts.append({"name":name,"index":i,"offset":offset,"decoded":pin(b),"encoded":short(p),"encoded_git_blob_sha":p["git_blob_sha"]})
    for r in rows:
        b,rr=read(Path(r["original_path"]),r);need(rr["physical_fields"]==r["original_nine_fields"],"entire captured originals unchanged")
    transport={"schema":"heptatorch.native38b5-mov32.complete-originals-transport.v1","archive":pin(zraw),"manifest":short(mr),"bindings":short(br),"parts":parts,"part_bytes":196608,"part_count":len(parts),"members":len(rows)+2,"decoded_bytes":decoded+len(enc(manifest))+len(enc(bindings)),"payload_files":len(rows),"payload_bytes":decoded,"original_native_session":88690,"original_source":SOURCE,"original_image":IMAGE,"original65_reexecuted":False,"archive_compression_level":6,"runtime_qualified":False,"full_SOURCE_admission":None}
    tr=put(out/"TRANSPORT.json",enc(transport))
    report={"schema":"heptatorch.native38b5-mov32.read-only-complete-capture.v1","status":"PASS_COMPLETE_SELECTED_SOURCE_TOOLS_NATIVE65_AND_ORIGINAL_INPUT_CUSTODY","archive":zrow,"manifest":mr,"bindings":br,"transport":tr,"payload_files":len(rows),"decoded_bytes":transport["decoded_bytes"],"all_members":transport["members"],"part_count":len(parts),"all_selected_original_modes_preserved":True,"all_raw_JSON_and64bit_ns_preserved":True,"all116_native_input_roles_bound":True,"all116_preparation_input_bodies_present_or_exact_inline":True,"all65_original_terminals_and64_objects_read":True,"whole_ordered_link_request_recomputed":True,"whole_profile_builder_controller_inverse_verified":True,"all_captured_inputs_unchanged":True,"source":SOURCE,"image":IMAGE,"profile":PROFILE,"original14_limits":CAPS,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"native_compiler_VM_or_original_controller_executed":False,"aggregate_cgroup_qualification":False,"runtime_qualified":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
    need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual complete custody bounds")
    rr=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":rr,"archive":pin(zraw),"payload_files":len(rows),"parts":len(parts),"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
