#!/usr/bin/env python3
"""Independently reconstruct the complete fixed native38b5 MOV32 custody archive.
No captured executable, controller, model or original source checker is run."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE={"bytes":22907990,"sha256":"b6282e3345563fab3a08df6dc9de0ee4346cbd83101373a504d9201eb1715dcb","git_blob_sha":"38d2c0ae52b6cc323ff2b6d50ca62b4652103a90"}
TRANSPORT={"bytes":60370,"sha256":"986d82c953e0d7e8661eb816d925e6c9a49c91f29c45abf70c4dbc01e8154477"}
MANIFEST={"bytes":257153,"sha256":"28f3bc87c3479d0bd7318efa121636d9e99540ae4184e09aa7dcf5f7fdcb8e1f"}
BINDINGS={"bytes":198275,"sha256":"63e013f2cbe6c4f377b750e696824633deaaab996933fc5e5be5f0e9fcc8d2e6"}
SOURCE={"bytes":15866790,"sha256":"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}
IMAGE={"bytes":16441344,"sha256":"0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d"}
PROFILE={"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}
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
    ap=argparse.ArgumentParser();ap.add_argument("--transport",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();bounded();start,cpu=time.monotonic(),time.process_time()
    src,out=ordinary(a.transport),ordinary(a.output);out.mkdir(parents=True,exist_ok=False)
    raw,tr=read(src/"TRANSPORT.json",TRANSPORT);t=parse(raw)
    mr,mrr=read(src/"MANIFEST.json",MANIFEST);m=parse(mr);br,brr=read(src/"COMPLETE_INPUT_CONTENT_BINDINGS.json",BINDINGS);bindings=parse(br)
    need(t["schema"]=="heptatorch.native38b5-mov32.complete-originals-transport.v1"and t["original_native_session"]==88690,"fixed original execution identity")
    equal(t["archive"],ARCHIVE,"whole archive");equal(t["manifest"],MANIFEST,"whole manifest");equal(t["bindings"],BINDINGS,"whole bindings")
    need(t["part_bytes"]==196608 and t["part_count"]==117 and len(t["parts"])==117 and t["members"]==341 and t["decoded_bytes"]==127643152 and t["payload_files"]==339 and t["payload_bytes"]==127187724,"entire fixed transport population")
    need(t["original65_reexecuted"]is False and t["runtime_qualified"]is False and t["full_SOURCE_admission"]is None,"transport scope")
    equal(t["original_source"],SOURCE,"source pin");equal(t["original_image"],IMAGE,"image pin")
    need(m["schema"]=="heptatorch.native38b5-mov32.selected-complete-originals.v1"and m["file_count"]==339 and len(m["files"])==339 and m["decoded_bytes"]==127187724,"entire selected manifest")
    equal(m["source"],SOURCE,"manifest source");equal(m["image"],IMAGE,"manifest image");equal(m["profile"],PROFILE,"manifest profile")
    equal(m["complete_input_content_bindings"],BINDINGS,"original content bindings")
    need(m["original_native_session"]==88690 and m["release_directories_excluded"]is True and m["later_root_growth_excluded"]is True and m["original_physical_identity_inherited"]is False and m["native_compiler_model_reexecuted"]is False and m["runtime_qualified"]is False and m["aggregate_cgroup_qualification"]is False and m["full_SOURCE_admission"]is None,"manifest original scope")
    rows=m["files"];need(len({r["name"]for r in rows})==339 and sum(r["bytes"]for r in rows)==127187724,"unique whole original files")
    for r in rows:
        rel(r["name"]);need(type(r["bytes"])is int and r["bytes"]>=0 and type(r["mode"])is int and 0<=r["mode"]<=0o7777 and len(r["original_nine_fields"])==9 and stat.S_ISREG(r["original_nine_fields"][2])and r["original_nine_fields"][6]==r["bytes"]and stat.S_IMODE(r["original_nine_fields"][2])==r["mode"],"whole original regular identity")
    archive_path=out/"COMPLETE_ORIGINALS.zip";parts=[];offset=0
    with archive_path.open("xb")as f:
        for i,r in enumerate(t["parts"]):
            need(r["name"]=="part-"+str(i).zfill(4)+".json"and type(r["index"])is int and r["index"]==i and type(r["offset"])is int and r["offset"]==offset,"strict part order/name/offset")
            raw,p=read(src/r["name"],{**r["encoded"],"git_blob_sha":r["encoded_git_blob_sha"]});d=parse(raw);need(enc(d)==raw,"entire canonical part JSON")
            need(set(d)=={"schema","index","offset","decoded","base64"}and d["schema"]=="heptatorch.native38b5-mov32.binary-part.v1"and type(d["index"])is int and d["index"]==i and type(d["offset"])is int and d["offset"]==offset,"strict actual part identity")
            b=base64.b64decode(d["base64"],validate=True);need(base64.b64encode(b).decode()==d["base64"],"canonical complete base64")
            equal(pin(b),d["decoded"],"inner decoded whole pin");equal(pin(b),r["decoded"],"outer decoded whole pin")
            need(len(b)==min(196608,ARCHIVE["bytes"]-offset)and f.write(b)==len(b),"exact ordered length/write");offset+=len(b);parts.append(p)
    need(offset==ARCHIVE["bytes"],"whole reconstructed archive extent");zraw,zr=read(archive_path,ARCHIVE)
    footer=struct.unpack_from("<IHHHHIIH",zraw,len(zraw)-22);need(footer==(0x06054b50,0,0,341,341,39340,22868628,0),"single fixed whole EOF directory")
    expected=[{"name":"MANIFEST.json","mode":0o644,**pin(mr)},{"name":"COMPLETE_INPUT_CONTENT_BINDINGS.json","mode":0o644,**pin(br)}]+rows
    restored=[];local=0;central=footer[6];decoded=0
    with zipfile.ZipFile(io.BytesIO(zraw))as z:
        infos=z.infolist();need(len(infos)==341 and not z.comment and z.start_dir==central,"complete one fixed directory")
        for i,w in zip(infos,expected):
            need(i.filename==w["name"]and not i.is_dir()and i.header_offset==local and i.compress_type==8 and i.flag_bits==0,"ordered fixed member/local boundary")
            q=rel(i.filename);filename=i.filename.encode();mode=i.external_attr>>16
            need(stat.S_ISREG(mode)and stat.S_IMODE(mode)==w["mode"]and i.create_system==3 and i.date_time==(1980,1,1,0,0,0)and not i.extra and not i.comment,"exact regular mode/date/header")
            h=struct.unpack_from("<IHHHHHIIIHH",zraw,local)
            need(h[:6]==(0x04034b50,20,0,8,0,33)and h[6:9]==(i.CRC,i.compress_size,i.file_size)and h[-2:]==(len(filename),0)and zraw[local+30:local+30+len(filename)]==filename,"whole local metadata")
            s=local+30+len(filename);e=s+i.compress_size;need(e<=footer[6],"whole compressed member bound")
            ch=struct.unpack_from("<IHHHHHHIIIHHHHHII",zraw,central)
            need(ch[:7]==(0x02014b50,788,20,0,8,0,33)and ch[7:10]==(i.CRC,i.compress_size,i.file_size)and ch[10:15]==(len(filename),0,0,0,0)and ch[15:17]==(i.external_attr,local)and zraw[central+46:central+46+len(filename)]==filename,"whole central/local exact identity")
            d=zlib.decompressobj(-15);body=d.decompress(zraw[s:e],w["bytes"]+1)
            need(d.eof and not d.unused_data and not d.unconsumed_tail and len(body)==i.file_size==w["bytes"]and zlib.crc32(body)==i.CRC and z.read(i)==body,"raw DEFLATE EOF/no trailing/all CRC")
            equal(pin(body),{k:w[k]for k in("bytes","sha256","git_blob_sha")},"every whole raw member")
            r=put(out/"restored"/q,body,w["mode"]);restored.append({"original_member":w,"new_restored":r,"old_physical_identity_inherited":False})
            local=e;central+=46+len(filename);decoded+=len(body)
    need(local==footer[6]and central==len(zraw)-22 and decoded==127643152,"all local/central bytes and whole population EOF")
    byname={r["name"]:r for r in rows}
    def original(n):
        need(n in byname,"mapped original exists");return read(out/"restored"/n,byname[n])[0]
    equal(parse(original("original/package/PROFILE.json"))["source_counts"],{"functions":4540,"blocks":44504,"instructions":210332,"units_planned":64},"restored source population")
    equal(short(pin(original("original/package/source82/tools/current_runtime/source/runtime.hepta"))),SOURCE,"actual complete source")
    equal(short(pin(original("original/native38b5a8b2-mov32-local-v1/cold/heptatorch"))),IMAGE,"actual complete image")
    native=parse(original("original/native38b5a8b2-mov32-local-v1/REPORT.json"));prep=parse(original("original/PREPARATION_REPORT.json"));relation=parse(original("original/COMPLETE_COMPILER_BINDING_INVERSE.json"))
    need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["original_wall_seconds"]==600 and native["original_per_tool_wall_seconds"]==120 and native["requested_memory_bytes"]==4294967296,"complete original terminal/scope")
    need(len(native["products"]["actual_tool_processes"])==65 and len(native["products"]["objects"])==64,"all65/64 original records")
    need(len(bindings["native116"])==116 and len(bindings["preparation116"])==116,"entire two input role sets")
    native_roles={};prep_roles={}
    for r in bindings["native116"]:
        w=r["original"];equal(short(pin(original(r["member"]))),short(w),"complete native input content");need(w["path"]not in native_roles,"unique native role");native_roles[w["path"]]=w
        observed_equal=byname[r["member"]]["original_nine_fields"]==w["physical_fields"];need(type(r["captured_current_fields_equal_original"])is bool and r["captured_current_fields_equal_original"]==observed_equal,"honest current versus original fields")
    equal(native_roles,native["whole_inputs_before"],"complete original116 native roles")
    for r in bindings["preparation116"]:
        w=r["original"];v=r["body"];need(r["original_physical_identity_inherited"]is False and r["original_path"]not in prep_roles,"unique untransferred preparation role")
        if set(v)=={"member"}:b=original(v["member"])
        else:
            need(set(v)=={"inline_member","UTF8_field"}and v["inline_member"]=="original/COMPLETE_COMPILER_BINDING_INVERSE.json"and v["UTF8_field"]in("before_profile_complete_utf8","before_builder_complete_utf8","before_controller_complete_utf8"),"exact full inline original role")
            b=relation[v["UTF8_field"]].encode()
        equal(short(pin(b)),short(w),"whole original preparation body");prep_roles[r["original_path"]]=w
    equal(prep_roles,prep["original_inputs"],"all original116 preparation roles")
    for r in parts:need(read(r["path"],r)[1]==r,"all input part entities unchanged")
    need(read(src/"TRANSPORT.json",TRANSPORT)[1]==tr and read(src/"MANIFEST.json",MANIFEST)[1]==mrr and read(src/"COMPLETE_INPUT_CONTENT_BINDINGS.json",BINDINGS)[1]==brr,"whole input transport/manifest/bindings unchanged")
    report={"schema":"heptatorch.native38b5-mov32.independent-complete-inverse.v1","status":"PASS_ALL117_PARTS_AND341_MEMBERS_COMPLETE_INVERSE","original_transport":tr,"original_manifest":mrr,"original_bindings":brr,"new_archive":zr,"all_parts":parts,"all_original_and_metadata_files":restored,"member_count":341,"payload_count":339,"decoded_bytes":decoded,"all_CRC_SHA256_GitSHA_DEFLATE_EOF_original_modes":True,"native116_and_preparation116_content_roles_rejoined":True,"original_JSON_bytes_and64bitns_unchanged":True,"source":SOURCE,"image":IMAGE,"profile":PROFILE,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"native_or_original_controller_or_VM_executed":False,"original_physical_identity_inherited":False,"runtime_qualified":False,"aggregate_cgroup_qualification":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
    need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual complete independent inverse budget")
    rr=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":rr,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
