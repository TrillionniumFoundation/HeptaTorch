#!/usr/bin/env python3
"""Restore every E2E observation and verify the complete published dependencies."""
import argparse,base64,gzip,hashlib,json,lzma,os
from pathlib import Path
XZ={"bytes":1294804,"sha256":"09d1802615200c6d5cf09aed30c478da2bd8132da8089af0aa16ba95cfbf2abd"}
BUNDLE={"bytes":25566111,"sha256":"3ffc1256def39235bdabc2db7d36f096292ed18e9ab68d84fa9312dc6f1f730f"}
CE_GZIP="ac35b50230187d71e252196e468e580b26db55421423b327e28ec001bb1a8dfe"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--archive",type=Path);g.add_argument("--parts",type=Path)
    p.add_argument("--dependency",type=Path,action="append",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    if a.archive is not None:packed=a.archive.read_bytes()
    else:
        index=json.loads((a.parts/"archive-parts.json").read_bytes());need(index["xz"]==XZ and len(index["parts"])==3,"original parts index")
        parts=[]
        for i,row in enumerate(index["parts"]):
            need(row["path"]=="complete-observations.part-"+str(i).zfill(2)+".base64","ordered part name")
            raw=(a.parts/row["path"]).read_bytes();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and raw.endswith(bytes([10])),"complete encoded part")
            part=base64.b64decode(raw[:-1],validate=True);need(pin(part)==dict(bytes=row["raw_bytes"],sha256=row["raw_sha256"]),"whole decoded part");parts.append(part)
        packed=b"".join(parts)
    need(pin(packed)==XZ,"whole XZ");dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=dec.decompress(packed)
    need(dec.eof and not dec.unused_data and dec.check==lzma.CHECK_CRC64 and pin(raw)==BUNDLE,"complete CRC64/EOF and original JSON")
    data=json.loads(raw);need(data["schema"]=="heptatorch.ce-optimizer12.complete-observations-archive.v1","archive schema")
    files,encoded,external=data["files"],data["blobs"],data["external_inputs"];need(len(files)==662 and len(encoded)==605 and len(external)==21,"complete populations")
    blobs={}
    for digest,text in encoded.items():
        b=base64.b64decode(text,validate=True);need(hashlib.sha256(b).hexdigest()==digest,"whole original blob");blobs[digest]=b
    need(set(blobs)=={x["sha256"] for x in files.values()},"all and only original blobs")
    def rawfile(name):
        meta=files[name];b=blobs[meta["sha256"]];need(pin(b)=={k:meta[k] for k in ("bytes","sha256")},"whole original file");return b
    Nraw=rawfile("native-observed-v1/report.json");Craw=rawfile("comparison-v1/report.json")
    need(pin(Nraw)==dict(bytes=4425557,sha256="397fb3636067cd5bd63c071c7afc71cf8cd0b1861eb3ed10f7c4adf523f57344"),"entire original native report")
    need(pin(Craw)==dict(bytes=172431,sha256="0f22bcf785e4f42215024414822934495c923004bd4b328956aa5043f698f1b3"),"entire original comparison")
    N,C=json.loads(Nraw),json.loads(Craw)
    need(N["status"]=="PASS_NATIVE_E2E_OBSERVATION_ONLY" and N["cases"]==12 and N["cycles"]==96 and N["snapshots"]==1044 and N["frames"]==4770 and not N["failed"],"complete original native population")
    need(C["status"]=="PASS_E2E_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and not C["differences"],"actual original comparison")
    need(C["counters"]==dict(bit_exact=8486,field_comparisons=14616,finite_within_tolerance=1402,tensor_snapshots=1044,value_words=9888),"whole original numerical counts")
    need(C["policy"]==dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),"original finite policy")
    for rel,want in N["artifact_manifest"].items():need(pin(rawfile("native-observed-v1/"+rel))==want,"whole recorded observation")
    own={meta["original_path"]:rawfile(name) for name,meta in files.items()}
    needed={v["sha256"]:v["bytes"] for v in external.values()};found={h:b for h,b in blobs.items() if h in needed and len(b)==needed[h]}
    sizes=set(needed.values());dependency_files=[]
    for directory in a.dependency:
        candidates=[directory] if directory.is_file() else sorted(p for p in directory.rglob("*") if p.is_file() and not p.is_symlink())
        for path in candidates:
            if path.stat().st_size not in sizes and path.suffix!=".gz":continue
            b=path.read_bytes();h=hashlib.sha256(b).hexdigest()
            if h==CE_GZIP:b=gzip.decompress(b);h=hashlib.sha256(b).hexdigest()
            if h in needed and len(b)==needed[h]:found[h]=b;dependency_files.append(str(path))
    missing=[path for path,want in external.items() if want["sha256"] not in found]
    need(not missing,"missing complete published inputs: "+repr(missing))
    for path,want in C["inputs"].items():
        b=own[path] if path in own else found[want["sha256"]]
        need(pin(b)==want,"every actual compared input by full content")
    for stage in ("native","comparison"):
        outer=json.loads(rawfile(stage+"-supervised-v1/report.json"));t=outer["process"]
        need(t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not t.get("timed_out") and not t["running_descendants_after_cleanup"] and not t["cleanup_errors"],"whole original child terminal")
        for ch in ("stdout","stderr"):need(pin(rawfile(stage+"-supervised-v1/process/runner."+ch))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole original child streams")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    for name,meta in files.items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and str(rel)==name,"relative archive member")
        target=out/rel;target.parent.mkdir(parents=True,exist_ok=True);b=rawfile(name)
        with target.open("xb") as stream:stream.write(b)
        os.chmod(target,meta["mode"]);need(target.read_bytes()==b and (target.stat().st_mode&0o7777)==meta["mode"],"every restored byte and mode")
    result=dict(schema="heptatorch.ce-optimizer12.root-portable-review.v1",status="PASS_COMPLETE_E2E_OBSERVATIONS_AND_ALL_PUBLISHED_DEPENDENCIES",files=662,unique_blobs=605,complete_external_inputs=21,all_original_modes_restored=True,all_64_bit_values_parsed_losslessly=True,xz=XZ,bundle=BUNDLE,cases=12,cycles=96,snapshots=1044,frames=4770,counters=C["counters"],policy=C["policy"],original_native_report=pin(Nraw),original_comparison_report=pin(Craw),whole_original_comparison_preserved=True,dependency_files=dependency_files,native_executed_here=False,Torch_executed_here=False,new_numerical_execution=False,full_pytorch_rewrite_complete=False)
    (out/"root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
