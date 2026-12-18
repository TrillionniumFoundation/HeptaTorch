import base64, hashlib, io, json, lzma, os, stat, sys, tarfile
from pathlib import Path
C=json.load(sys.stdin)
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p); a=p.lstat(); need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary original file "+str(p))
    b=p.read_bytes(); z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable original file "+str(p))
    return b,a
def save(p,v): p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive")
out=Path(C["output"]);out.mkdir(parents=True,exist_ok=False)
comparison_raw,_=read(C["comparison"]);comparison=json.loads(comparison_raw)
need(comparison["status"]=="PASS_WEIGHTED_CE_RMSPROP48_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC" and comparison["difference_count"]==0 and comparison["differences"]==[],"actual complete comparison")
need(comparison["counters"]==dict(snapshots=3936,field_comparisons=47232,float32_words=17712,exact_float32_words=17576,within_frozen_tolerance_words=136,exact_float64_step_words=336,exact_i64_words=192,replayed_frames=16656,replayed_snapshots=3936),"all original comparison counters")
need(comparison["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and not comparison["native_executed_here"] and not comparison["Torch_executed_here"],"actual pure comparison")
source_manifest_raw,_=read(Path(C["source"])/"source-manifest.json")
need(pin(source_manifest_raw)==C["source_manifest"],"whole frozen source manifest")
files={}
def add(p,want=None,role="original-input"):
    p=Path(p); key=str(p); raw,s=read(p); q=pin(raw)
    if want is not None:need(q=={k:want[k] for k in ("bytes","sha256")},"whole exact original input "+key)
    if key in files:
        need(files[key]["pin"]==q,"one original identity "+key)
        if role not in files[key]["roles"]: files[key]["roles"].append(role)
        return
    files[key]=dict(pin=q,mode=stat.S_IMODE(s.st_mode),roles=[role],
        physical_identity={k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")})
for p,want in comparison["inputs"].items():add(p,want,"complete-comparison-input")
add(C["comparison"],pin(comparison_raw),"actual-comparison")
for root,role in ((C["source_package"],"complete-frozen-source-package"),(C["native_output"],"complete-native-output")):
    root=Path(root);need(root.is_dir() and not root.is_symlink(),"ordinary original directory")
    for p in sorted(root.rglob("*")):
        need(not p.is_symlink(),"no symbolic member")
        if p.is_file():add(p,role=role)
        else:need(p.is_dir(),"ordinary directory tree")
for p,want in C.get("extra_files",{}).items():add(p,want,"extra-original-evidence")
members=[]
tarpath=out/"complete-observations.tar"
with tarfile.open(tarpath,"w",format=tarfile.PAX_FORMAT) as tf:
    for i,(p,row) in enumerate(sorted(files.items())):
        raw,s=read(p);need(pin(raw)==row["pin"],"all original bytes still exact")
        need(all(getattr(s,k)==v for k,v in row["physical_identity"].items()),"all original physical identities stable")
        member=f"records/{i:05d}";info=tarfile.TarInfo(member);info.size=len(raw);info.mode=row["mode"];info.uid=0;info.gid=0;info.mtime=0
        tf.addfile(info,io.BytesIO(raw));members.append(dict(member=member,original_path=p,**row))
tarraw=tarpath.read_bytes();xz=lzma.compress(tarraw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
need(lzma.decompress(xz)==tarraw,"entire XZ/TAR byte inverse");(out/"complete-observations.tar.xz").write_bytes(xz)
archive=dict(schema="heptatorch.weighted-rmsprop48.complete-native-reference-archive.v1",status="PASS_ALL_ORIGINAL_FILES_PACKED",
    files=members,file_count=len(members),total_original_bytes=sum(x["pin"]["bytes"] for x in members),
    comparison=pin(comparison_raw),source_manifest=C["source_manifest"],tar=pin(tarraw),xz=pin(xz),
    source=comparison["source"],native=comparison["native"],counters=comparison["counters"],
    historical_unknown_preserved=True,physical_identity_describes_original_H_files_only=True,
    native_executed_here=False,Torch_executed_here=False,full_PyTorch_rewrite_complete=False)
save(out/"archive.json",archive)
parts=[]
for i,offset in enumerate(range(0,len(xz),45000)):
    raw=xz[offset:offset+45000];t=base64.b64encode(raw);name=f"part-{i:03d}.base64";(out/name).write_bytes(t)
    parts.append(dict(path=name,offset=offset,raw=pin(raw),text=pin(t)))
save(out/"parts.json",dict(schema="heptatorch.complete-xz-parts.v1",xz=pin(xz),parts=parts))
for p,row in files.items():
    b,s=read(p);need(pin(b)==row["pin"] and all(getattr(s,k)==v for k,v in row["physical_identity"].items()),"all original inputs unchanged after export")
report=dict(schema="heptatorch.weighted-rmsprop48.complete-export-result.v1",status="PASS_COMPLETE_ORIGINAL_FILES_AND_XZ_TRANSPORT",
    file_count=len(members),total_original_bytes=archive["total_original_bytes"],archive_manifest=pin((out/"archive.json").read_bytes()),
    comparison=pin(comparison_raw),tar=pin(tarraw),xz=pin(xz),parts=len(parts),part_manifest=pin((out/"parts.json").read_bytes()),
    native_executed_here=False,Torch_executed_here=False,all_inputs_unchanged=True)
save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
