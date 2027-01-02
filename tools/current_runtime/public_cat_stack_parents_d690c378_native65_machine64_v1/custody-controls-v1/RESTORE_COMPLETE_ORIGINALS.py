#!/usr/bin/env python3
"""Independently reconstruct the complete fixed public Cat/Stack parents d690c378 native65/MACHINE64 custody archive.
No captured executable, controller, model or original source checker is run."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE={'bytes': 24054103, 'git_blob_sha': '661a93305109cd518ae18e81d7268b59603341df', 'sha256': '3b6b33c4336fa19fa7c9ac0b0cb3e1b8d6879306e94a1b3829a86146cac3fc22'}
TRANSPORT={'bytes': 63709, 'sha256': '4a4893afa0906bbe8cd9161535662b4c9c046d78c04c00326ae7280f8f971468'}
MANIFEST={'bytes': 529958, 'sha256': 'c7f74f824bdb4a47ac692e3668b23055044bc97c2bcf37492252ce2cd05dde6f'}
BINDINGS={'bytes': 289405, 'sha256': '7b8dc342050c74d288b2fb458edf0390daa287712c729b3cb6a67e848af40471'}
SOURCE={'bytes': 16112131, 'sha256': 'd690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'}
IMAGE={'bytes': 16666624, 'sha256': '94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d'}
PROFILE={'bytes': 44213, 'sha256': 'cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'}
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
    mr,mrr=read(src/"MANIFEST.json",MANIFEST);m=parse(mr);br,brr=read(src/"COMPLETE_INPUT_BINDINGS.json",BINDINGS);bindings=parse(br)
    need(t["schema"]=="heptatorch.public-cat-stack-parents-d690c378.complete-originals.transport.v1" and t["native_session"]==48631 and t["machine_session"]==59835,"fixed unique original identities")
    equal(t["archive"],ARCHIVE,"whole archive");equal(t["manifest"],MANIFEST,"whole manifest");equal(t["bindings"],BINDINGS,"whole bindings")
    need(t["part_bytes"]==196608 and t["part_count"]==123 and len(t["parts"])==123 and t["members"]==381 and t["decoded_bytes"]==132274776 and t["payload_files"]==379 and t["payload_bytes"]==131455413,"entire fixed population")
    need(t["native_or_model_reexecuted"]is False and t["runtime_qualified"]is False and t["full_SOURCE_admission"]is None,"transport scope")
    equal(t["source"],SOURCE,"source");equal(t["image"],IMAGE,"image");equal(t["profile"],PROFILE,"profile")
    need(m["schema"]=="heptatorch.public-cat-stack-parents-d690c378.complete-fixed-original-snapshot.v1" and m["status"]=="PASS_FIXED_NATIVE_MACHINE_AND_COMPLETE_INPUT_SCOPE" and m["file_count"]==379 and len(m["files"])==379 and m["decoded_bytes"]==131455413,"whole selected manifest")
    need(m["native_session"]==48631 and m["machine_session"]==59835 and m["native_files"]==204 and m["package_files"]==113 and m["toolchain_files"]==2 and m["source_gate_files"]==3,"full fixed native and source populations")
    need(m["complete_original_JSON_bytes_preserved"]is True and m["new_custody_is_not_historical_physical_identity"]is True and m["native_model_reexecuted"]is False and m["runtime_qualified"]is False and m["aggregate_cgroup_qualification"]is False and m["full_SOURCE_admission"]is None,"untransferred qualification scope")
    equal(short(m["image"]),IMAGE,"manifest image")
    rows=m["files"];need(len({r["name"]for r in rows})==379 and sum(r["bytes"]for r in rows)==131455413,"whole original files")
    for r in rows:
        rel(r["name"]);need(type(r["bytes"])is int and r["bytes"]>=0 and type(r["mode"])is int and 0<=r["mode"]<=0o7777 and len(r["original_nine_fields"])==9 and stat.S_ISREG(r["original_nine_fields"][2])and r["original_nine_fields"][6]==r["bytes"]and stat.S_IMODE(r["original_nine_fields"][2])==r["mode"],"whole original regular identity")
    archive_path=out/"COMPLETE_ORIGINALS.zip";parts=[];offset=0
    with archive_path.open("xb")as f:
        for i,r in enumerate(t["parts"]):
            need(r["name"]=="part-"+str(i).zfill(4)+".json"and type(r["index"])is int and r["index"]==i and type(r["offset"])is int and r["offset"]==offset,"strict part order/name/offset")
            raw,p=read(src/r["name"],{**r["encoded"],"git_blob_sha":r["encoded_git_blob_sha"]});d=parse(raw);need(enc(d)==raw,"entire canonical part JSON")
            need(set(d)=={"schema","index","offset","decoded","base64"}and d["schema"]=="heptatorch.public-cat-stack-parents-d690c378.complete-originals.part.v1"and type(d["index"])is int and d["index"]==i and type(d["offset"])is int and d["offset"]==offset,"strict actual part identity")
            b=base64.b64decode(d["base64"],validate=True);need(base64.b64encode(b).decode()==d["base64"],"canonical complete base64")
            equal(pin(b),d["decoded"],"inner decoded whole pin");equal(pin(b),r["decoded"],"outer decoded whole pin")
            need(len(b)==min(196608,ARCHIVE["bytes"]-offset)and f.write(b)==len(b),"exact ordered length/write");offset+=len(b);parts.append(p)
    need(offset==ARCHIVE["bytes"],"whole reconstructed archive extent");zraw,zr=read(archive_path,ARCHIVE)
    footer=struct.unpack_from("<IHHHHIIH",zraw,len(zraw)-22);need(footer==(101010256, 0, 0, 381, 381, 39316, 24014765, 0),"single fixed whole EOF directory")
    expected=[{"name":"MANIFEST.json","mode":0o644,**pin(mr)},{"name":"COMPLETE_INPUT_BINDINGS.json","mode":0o644,**pin(br)}]+rows
    restored=[];local=0;central=footer[6];decoded=0
    with zipfile.ZipFile(io.BytesIO(zraw))as z:
        infos=z.infolist();need(len(infos)==381 and not z.comment and z.start_dir==central,"complete one fixed directory")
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
    need(local==footer[6]and central==len(zraw)-22 and decoded==132274776,"all local/central bytes and whole population EOF")
    byname={r["name"]:r for r in rows}
    def original(n):
        need(n in byname,"mapped original exists");return read(out/"restored"/n,byname[n])[0]
    equal(parse(original("input/package/PROFILE.json"))["source_counts"],{"functions":4634,"blocks":45035,"instructions":213152,"units_planned":64},"whole restored source")
    equal(short(pin(original("input/package/PROFILE.json"))),PROFILE,"actual complete profile")
    equal(short(pin(original("input/package/source82/tools/current_runtime/source/runtime.hepta"))),SOURCE,"actual whole runtime")
    equal(short(pin(original("actual/native-d690c378/cold/heptatorch"))),IMAGE,"actual whole image")
    native=parse(original("actual/native-d690c378/REPORT.json"));machine=parse(original("actual/machine-v1/controls/result/REPORT.json"))
    need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY" and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["original_wall_seconds"]==600 and native["original_per_tool_wall_seconds"]==120 and native["requested_memory_bytes"]==4294967296,"actual original native terminal")
    need(len(native["products"]["actual_tool_processes"])==65 and len(native["products"]["objects"])==64,"all65/64")
    need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" and machine["all_inputs_unchanged"]is True and machine["imported_call_occurrences"]==27264 and machine["stack"]["required_stack_bytes"]==471696,"actual complete machine result")
    need(len(bindings["native116"])==116 and len(bindings["machine326"])==326,"entire input role populations")
    native_roles={};machine_roles={}
    for r in bindings["native116"]:
        w=r["original"];equal(short(pin(original(r["member"]))),short(w),"whole original native input")
        need(r["original_path"]==w["path"] and w["path"] not in native_roles and byname[r["member"]]["original_nine_fields"]==w["physical_fields"] and r["all_original_nine_fields_equal_at_snapshot"]is True,"original native input identity")
        native_roles[w["path"]]=w
    equal(native_roles,native["whole_inputs_before"],"all original116 roles")
    for r in bindings["machine326"]:
        w=r["original"];equal(short(pin(original(r["member"]))),short(w),"whole machine input")
        need(r["original_path"]==w["path"] and w["path"] not in machine_roles,"unique original machine role");machine_roles[w["path"]]=w
    equal(machine_roles,machine["watched_inputs"],"all original326 roles")
    cp=machine["complete_machine_proof"];packed=original("actual/machine-v1/controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib")
    equal(short(pin(packed)),short(cp["compressed"]),"entire original zlib")
    dec=zlib.decompressobj();proofraw=dec.decompress(packed,cp["decoded"]["bytes"]+1)
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"whole proof Adler32 and single EOF")
    equal(short(pin(proofraw)),short(cp["decoded"]),"entire original proof");proof=parse(proofraw)
    need(len(proof["units"])==64 and len(proof["original_processes"])==65,"whole decoded proof population")
    equal(proof["original_processes"],native["products"]["actual_tool_processes"],"all original processes in proof")
    for k,v in machine["stack"].items():equal(proof["complete_stack"][k],v,"original stack "+k)
    for r in parts:need(read(r["path"],r)[1]==r,"all input part entities unchanged")
    need(read(src/"TRANSPORT.json",TRANSPORT)[1]==tr and read(src/"MANIFEST.json",MANIFEST)[1]==mrr and read(src/"COMPLETE_INPUT_BINDINGS.json",BINDINGS)[1]==brr,"whole input transport/manifest/bindings unchanged")
    report={"schema":"heptatorch.public-cat-stack-parents-d690c378.independent-complete-inverse.v1","status":"PASS_ALL123_PARTS_AND381_MEMBERS_COMPLETE_INVERSE","original_transport":tr,"original_manifest":mrr,"original_bindings":brr,"new_archive":zr,"all_parts":parts,"all_original_and_metadata_files":restored,"member_count":381,"payload_count":379,"decoded_bytes":decoded,"all_CRC_SHA256_GitSHA_DEFLATE_EOF_original_modes":True,"native116_and_machine326_content_roles_rejoined":True,"original_JSON_bytes_and64bitns_unchanged":True,"source":SOURCE,"image":IMAGE,"profile":PROFILE,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"native_or_original_controller_or_VM_executed":False,"original_physical_identity_inherited":False,"runtime_qualified":False,"aggregate_cgroup_qualification":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
    need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual complete independent inverse budget")
    rr=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":rr,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()

