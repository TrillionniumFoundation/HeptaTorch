#!/usr/bin/env python3
"""Complete immutable source, failed constructor and successful first component custody."""
import argparse,base64,hashlib,json,os,resource,shutil,signal,stat,time,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source")
    return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink")}
def read(p):
    before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable full read");return b,dict(content=pin(b),physical=before)
def save(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole output readback");return pin(b)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in("root","vm","output"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
    start,cpu=time.monotonic(),time.process_time();need(shutil.disk_usage(a.root).free>=67108864,"original64MiB custody disk gate");a.output.mkdir(parents=True,exist_ok=False);inputs={}
    roots={"source-preparation":"actual-materialized-source-v9","constructor-resource-failure":"actual-materialized-package-v9","readonly-source-pass":"actual-materialized-package-readonly-v1","ordinary-BF16-first-component":"actual-materialized-components-v1/case-01"}
    for prefix,rel in roots.items():
        source=a.root/rel;need(source.is_dir(),"complete source group")
        for p in sorted(source.rglob("*")):
            if p.is_dir():continue
            name=prefix+"/"+p.relative_to(source).as_posix();need(name not in inputs,"unique archive name");inputs[name]=p
    controls=["LOWP_502_MATERIALIZED_LAYOUT.v9.py","PREPARE_502_MATERIALIZED_LAYOUT.v9.py","MATERIALIZED_LAYOUT_ON502.v9_FULL_RELATION.json","r57_sgd_lowp_loop_v5.502-before.hepta","r57_sgd_lowp_loop_v5.502-after-v9.hepta","CONSTRUCT_502_MATERIALIZED_LAYOUT.v9.py","CONSTRUCT_502_MATERIALIZED_LAYOUT.v9_FULL_INVERSE.json","READ_COMPLETE502_MATERIALIZED_PACKAGE.v1.py","CHECK_MATERIALIZED_COMPONENT.v1.py","CHECK_MATERIALIZED_COMPONENT.v2.py","CHECK_MATERIALIZED_COMPONENT.v1_v2_FULL_INVERSE.json","MATERIALIZED_COMPONENT42_PLAN.v1.json","RUN_MATERIALIZED_REMAINING41.v1.py","RUN_BOUNDED.py",Path(__file__).name]
    for name in controls:inputs["controls/"+name]=a.root/"controls"/name
    inputs["fixed-inputs/ORIGINAL_SOURCE_VM.py"]=a.vm
    inputs["fixed-inputs/ACTUAL_FIXED_TORCH42_REPORT.json"]=a.root/"actual-materialized-reference-v1/result/REPORT.json"
    inputs["fixed-inputs/PREDECLARED_CASES.json"]=a.root/"public-plan-v1/PREDECLARED_CASES.json"
    needed={"source-preparation/source/REPORT.json":"43fa05f90225e502cab3f247c681160ba886e1a3","constructor-resource-failure/TERMINAL.json":"7681dfb14235598ff6f43a5475fc38510e5428ed","readonly-source-pass/result/REPORT.json":"52b1b523f5de90c840a31a92946a4283becef623","ordinary-BF16-first-component/result/REPORT.json":"92b71259a976a8f1ae47159fa1b0de5051ebc2b6","fixed-inputs/ACTUAL_FIXED_TORCH42_REPORT.json":"1b3261ecdabd960fcd0c66e92b995a57d27f026e"}
    for name,want in needed.items():need(pin(inputs[name].read_bytes())["git_blob_sha"]==want,"actual ended-stage identity")
    need("constructor-resource-failure/source/REPORT.json"not in inputs,"original overbudget constructor had no final REPORT")
    zpath=a.output/"complete.zip";rows=[];decoded=0
    with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
        for name,p in sorted(inputs.items()):
            q=PurePosixPath(name);need(not q.is_absolute()and str(q)==name and".."not in q.parts,"safe member")
            raw,row=read(p);decoded+=len(raw);need(decoded<=268435456,"original256MiB decoded cap")
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,raw)
            rows.append(dict(path=name,input=str(p),**row))
    zb=zpath.read_bytes();need(len(zb)<=33554432,"original32MiB outer ZIP cap")
    with zipfile.ZipFile(zpath)as z:
        need(z.namelist()==[r["path"]for r in rows]and len(z.namelist())==len(set(z.namelist())),"all unique ordered members")
        for row in rows:
            info=z.getinfo(row["path"]);raw=z.read(info);need(pin(raw)==row["content"]and info.file_size==len(raw),"full decoded CRC/SHA/Git/EOF")
            row["CRC32"]=info.CRC;row["compressed_bytes"]=info.compress_size
    for row in rows:need(read(Path(row["input"]))[1]==dict(content=row["content"],physical=row["physical"]),"all source final whole physical read")
    parts=[]
    for i,off in enumerate(range(0,len(zb),524288)):
        chunk=zb[off:off+524288];value=dict(schema="heptatorch.complete-zip-byte-part.v1",index=i,offset=off,total_bytes=len(zb),ZIP=pin(zb),content=pin(chunk),base64=base64.b64encode(chunk).decode());raw=enc(value);name="part-%03d.json"%i;identity=save(a.output/name,raw);parts.append(dict(path=name,transport=identity,decoded=pin(chunk),offset=off))
    need(b"".join(base64.b64decode(json.loads((a.output/x["path"]).read_bytes())["base64"],validate=True)for x in parts)==zb,"all transport parts exact ZIP")
    index=dict(schema="heptatorch.materialized-source-complete-custody.v1",ZIP=pin(zb),members=len(rows),decoded_bytes=decoded,complete_members=rows,parts=parts,all_CRC_SHA_Git_EOF=True,all_source_after_read_equal=True,original_constructor_atomic_resource_PASS=False,read_only_component_pass_separate=True,ordinary_BF16_component_pass_separate=True,other41_component_results_not_included=True,native_executed=False,Torch_reexecuted=False,new_qualification=False)
    ih=save(a.output/"INDEX.json",enc(index));report=dict(status="PASS_COMPLETE_SOURCE_FAILURE_AND_FIRST_COMPONENT_CUSTODY",ZIP=pin(zb),index=ih,members=len(rows),decoded_bytes=decoded,parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19,ZIP=33554432,decoded=268435456,minimum_disk=67108864))
    need(report["CPU_seconds"]<=30 and report["wall_seconds"]<=45,"original custody budgets");rh=save(a.output/"REPORT.json",enc(report));print(json.dumps(dict(**report,report=rh)),flush=True)
if __name__=="__main__":main()
