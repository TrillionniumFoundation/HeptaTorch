#!/usr/bin/env python3
"""Preserve the complete first actual2912 cold tree and all 17 outside inputs."""
import gzip, hashlib, io, json, os, stat, sys, tarfile, time, zipfile
from pathlib import Path

COLD=Path("/dev/shm/heptatorch-fiveaxis2912-native-v1")
SOURCE=Path("/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1")
OUT=Path("/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v2")
NAME="HeptaTorch_FiveAxis2912_FirstCold_Complete55Objects_Originals_v1"
def require(v,m):
    if not v: raise AssertionError(m)
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()
def raw_id(p):
    st=p.lstat()
    d={"device":st.st_dev,"inode":st.st_ino,"size":st.st_size,
       "mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns,
       "mode":stat.S_IMODE(st.st_mode)}
    if stat.S_ISREG(st.st_mode): d.update(type="file",bytes=st.st_size,sha256=sha(p))
    elif stat.S_ISDIR(st.st_mode): d.update(type="directory",bytes=0)
    elif stat.S_ISLNK(st.st_mode): d.update(type="symlink",bytes=0,link=os.readlink(p))
    else: raise AssertionError("unsupported input type: "+str(p))
    return d
def dump(p,d):
    p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
def tree_paths(root):
    yield root
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in sorted(dirs+files): yield Path(directory)/name
def read_chunks(stream):
    h=hashlib.sha256(); total=0
    for b in iter(lambda:stream.read(1048576),b""): h.update(b); total+=len(b)
    return total,h.hexdigest()
def check_terminal(directory):
    t=json.loads((directory/"terminal.json").read_text())
    require(t["exit_code"]==0 and t["stdout_EOF"] is True and t["stderr_EOF"] is True,"terminal")
    require(not t.get("timed_out",False),"timeout")
    for key in ("stdout","stderr"):
        p=directory/key
        require({"bytes":p.stat().st_size,"sha256":sha(p)}==t[key],"stream mismatch")
    require(t["stderr"]["bytes"]==0,"stderr")
    return t
OUT.mkdir(parents=True,exist_ok=True)
require(not (OUT/(NAME+".zip")).exists(),"archive already exists")
inputs=json.loads((COLD/"cold/inputs-before.json").read_text())
require(len(inputs)==17,"exact outer input count")
binding=json.loads((COLD/"complete-build-binding.json").read_text())
require(binding["status"]=="PASS_COMPLETE_TYPED_LEAF_FIVE_AXIS2912_BUILD_BINDING","binder")
require(binding["objects"]==55 and binding["native_processes"]==56 and binding["functions"]==2912,"counts")
require(binding["source_sha256"]=="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033","source")
require(binding["native_sha256"]=="9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd","native")
cold_terminal=check_terminal(COLD/"cold-process")
binding_terminal=check_terminal(COLD/"binding-process")
qualification={
 "status":"PASS_FIRST_ACTUAL2912_COLD_AND_COMPLETE_55_OBJECT_BINDING",
 "source": {"bytes":(COLD/"cold/aggregate.hepta").stat().st_size,"sha256":sha(COLD/"cold/aggregate.hepta")},
 "native": {"bytes":(COLD/"cold/native/heptatorch").stat().st_size,"sha256":sha(COLD/"cold/native/heptatorch")},
 "functions":2912,"objects":55,"native_processes":56,"outer_inputs":17,"outer_processes":3,
 "all_original_compiler_linker_and_full_reader_predicates_preserved":True,
 "complete_2904_parent_byte_inverse":binding["independent_complete_parent_byte_inverse"],
 "complete_2895_ancestor_byte_inverse":binding["independent_complete_2895_ancestor_byte_inverse"],
 "cold_terminal":cold_terminal,"full_binding_terminal":binding_terminal,
 "application_cases_executed":0,"Torch_cases_executed":0,"full_PyTorch_rewrite_complete":False,
 "historical_cold_observation_preserved_unchanged":True,
 "source_generation_Library":"libfile_fde3_f-f4f2cd5c08008191903199345ed5e591_8da960a3c0b48191a74898256d846263",
 "old_UNKNOWN_jobs_restarted":False,
}
dump(OUT/"qualification.json",qualification)
sources={}
for p in sorted(tree_paths(COLD),key=lambda x:str(x.relative_to(COLD))):
    name="cold-root"+("/"+p.relative_to(COLD).as_posix() if p!=COLD else "")
    sources[name]=p
input_map=[]
for i,(path,pin) in enumerate(sorted(inputs.items())):
    p=Path(path); d=raw_id(p)
    require(d["type"]=="file" and {k:d[k] for k in ("bytes","sha256")}==pin,"outside input pin: "+path)
    name=f"external-inputs/{i:02d}/{p.name}"
    require(name not in sources,"member collision")
    sources[name]=p
    input_map.append({"source_path":path,"member":name,**pin,"mode":d["mode"]})
extras={
 "source-generation/library-receipt.json":SOURCE/"library-receipt.json",
 "source-generation/library-post-create-readback.json":SOURCE/"library-post-create-readback.json",
 "source-generation/complete-archive-readback.json":SOURCE/"readback-v1/readback.json",
 "source-generation/original-archive-verification.json":SOURCE/"readback-v1/original-verification.json",
 "source-generation/decoded-joblogs-tool-result.json":SOURCE/"decoded-joblogs-tool-result.json",
 "source-generation/qualification.json":SOURCE/"readback-v1/selected/execution/qualification.json",
 "source-generation/source-identity-freeze.json":SOURCE/"readback-v1/selected/execution/source-identity-freeze.json",
 "source-generation/complete-source-chain.json":SOURCE/"readback-v1/selected/execution/complete-source-chain.json",
 "source-generation/integer-source-controls.json":SOURCE/"readback-v1/selected/execution/integer-source-controls/report.json",
 "source-generation/fixture-source-inverses-and-cases.json":SOURCE/"readback-v1/selected/execution/fixture-source-inverses-and-cases.json",
 "preservation/qualification.json":OUT/"qualification.json",
 "preservation/pack.py":Path(__file__).resolve(),
}
dump(OUT/"external-input-map.json",{"schema":"heptatorch.actual2912.original-external-input-map.v1","inputs":input_map})
extras["preservation/external-input-map.json"]=OUT/"external-input-map.json"
for name,p in extras.items():
    require(p.is_file(),"missing extra "+str(p)); require(name not in sources,"extra collision"); sources[name]=p
for p in sorted(tree_paths(Path("/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v1")),key=str):
    suffix=p.relative_to("/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v1").as_posix()
    sources["preservation/failed-first"+("/"+suffix if suffix!="." else "")]=p
rows=[]
for name,p in sorted(sources.items()):
    require(name and not name.startswith("/") and ".." not in Path(name).parts,"unsafe member")
    rows.append({"path":name,"source_path":str(p),**raw_id(p)})
manifest=OUT/(NAME+".manifest.jsonl")
with manifest.open("w") as f:
    for row in rows:f.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n")
archive=OUT/(NAME+".tar.gz")
with archive.open("xb") as raw,gzip.GzipFile(fileobj=raw,filename="",mode="wb",mtime=0,compresslevel=6) as gz,tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tf:
    for row in rows:
        p=Path(row["source_path"])
        require(raw_id(p)=={k:v for k,v in row.items() if k not in ("path","source_path")},"input changed before tar")
        info=tf.gettarinfo(str(p),arcname=row["path"])
        require(stat.S_IMODE(info.mode)==row["mode"],"tar permission mode")
        info.mode=stat.S_IMODE(info.mode)
        if row["type"]=="file":
            with p.open("rb") as f: tf.addfile(info,f)
        else:tf.addfile(info)
with gzip.open(archive,"rb") as gz,tarfile.open(fileobj=gz,mode="r|") as tf:
    count=0
    for ti,row in zip(tf,rows):
        require(ti.name==row["path"] and ti.mode==row["mode"],"tar path/mode")
        if row["type"]=="file":
            require(ti.isfile() and ti.size==row["bytes"],"tar file")
            total,digest=read_chunks(tf.extractfile(ti))
            require(total==row["bytes"] and digest==row["sha256"],"tar bytes")
        elif row["type"]=="directory":require(ti.isdir(),"tar directory")
        else:require(ti.issym() and ti.linkname==row["link"],"tar symlink")
        count+=1
    require(count==len(rows) and tf.next() is None,"exact member count")
    while gz.read(1048576):pass
after={}
for row in rows:
    p=Path(row["source_path"]); d=raw_id(p)
    require(d=={k:v for k,v in row.items() if k not in ("path","source_path")},"input changed after tar")
    after[row["path"]]=d
verification={
 "schema":"heptatorch.actual2912.complete-cold-checkpoint.v1",
 "status":"PASS_COMPLETE_FIRST_COLD_AND_ALL_17_ORIGINAL_INPUTS_READBACK",
 "entire_cold_root_included_without_exclusion":True,"entries":len(rows),
 "files":sum(r["type"]=="file" for r in rows),"directories":sum(r["type"]=="directory" for r in rows),
 "symlinks":sum(r["type"]=="symlink" for r in rows),"raw_file_bytes":sum(r["bytes"] for r in rows if r["type"]=="file"),
 "outside_input_count":len(input_map),
 "tar_gzip":{"name":archive.name,"bytes":archive.stat().st_size,"sha256":sha(archive)},
 "manifest":{"name":manifest.name,"bytes":manifest.stat().st_size,"sha256":sha(manifest)},
 "all_archive_members_hash_mode_type_and_link_target_read_completely":True,
 "gzip_CRC_and_EOF":True,"all_original_physical_identities_before_after_unchanged":True,
 "source_generation_raw_remains_in_separate_original_Library_archive":qualification["source_generation_Library"],
 "Torch_cases_executed":0,"application_cases_executed":0,
}
verify=OUT/(NAME+".verification.json");dump(verify,verification)
zip_path=OUT/(NAME+".zip")
members=[archive,manifest,verify]
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
    for p in members:z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:
    require(z.namelist()==[p.name for p in members],"ZIP exact three members")
    for p in members:
        with z.open(p.name) as f:
            total,digest=read_chunks(f)
        require(total==p.stat().st_size and digest==sha(p),"ZIP member")
    require(z.testzip() is None,"ZIP CRC")
receipt={"status":"PASS_COMPLETE_FIRST_2912_COLD_ARCHIVE_READY_FOR_LIBRARY","archive":str(zip_path),
         "bytes":zip_path.stat().st_size,"sha256":sha(zip_path),
         "files":verification["files"],"entries":len(rows),"raw_file_bytes":verification["raw_file_bytes"],
         "outside_input_count":17,"application_cases_executed":0,"Torch_cases_executed":0,
         "library_created":False}
dump(OUT/"archive-ready.json",receipt)
print(json.dumps(receipt,sort_keys=True))
