#!/usr/bin/env python3
"""Restore the complete existing optimizer regression archive without executing native code."""
import argparse,base64,hashlib,json,lzma,os
from pathlib import Path
XZ={"bytes":3249456,"sha256":"82f37683c6e05b3441d97f4e7afafc97d9ff375956d8ce771830701ff1bec530"}
BUNDLE={"bytes":55024753,"sha256":"0cd25401071504a0e07f5b3703aab7af33f26f9e7c4ed6f4ac0c4f4b23627202"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--archive",type=Path);g.add_argument("--parts",type=Path)
    ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    if a.archive is not None:packed=a.archive.read_bytes()
    else:
        index=json.loads((a.parts/"archive-parts.json").read_bytes())
        need(index["schema"]=="heptatorch.optimizer132.complete-archive-parts.v1" and index["xz"]==XZ and len(index["parts"])==7,"whole declared parts")
        chunks=[]
        for i,row in enumerate(index["parts"]):
            need(row["path"]=="complete-evidence.part-"+str(i).zfill(2)+".base64","ordered ordinary part")
            text=(a.parts/row["path"]).read_bytes();need(pin(text)=={k:row[k] for k in ("bytes","sha256")},"whole encoded part")
            need(text.endswith(bytes([10])),"one terminal newline")
            chunk=base64.b64decode(text[:-1],validate=True)
            need(pin(chunk)==dict(bytes=row["raw_bytes"],sha256=row["raw_sha256"]),"whole decoded part");chunks.append(chunk)
        packed=b"".join(chunks)
    need(pin(packed)==XZ,"whole XZ")
    dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=dec.decompress(packed)
    need(dec.eof and not dec.unused_data and dec.check==lzma.CHECK_CRC64,"one whole CRC64 XZ stream");need(pin(raw)==BUNDLE,"whole original JSON")
    data=json.loads(raw);need(data["schema"]=="heptatorch.joint3471.optimizer132.complete-archive.v1","schema")
    files,encoded=data["files"],data["blobs"];need(len(files)==510 and len(encoded)==441,"complete populations")
    blobs={}
    for digest,text in encoded.items():
        b=base64.b64decode(text,validate=True);need(hashlib.sha256(b).hexdigest()==digest,"whole blob");blobs[digest]=b
    need(set(blobs)=={x["sha256"] for x in files.values()},"all and only original blobs")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);originals={}
    for name,meta in files.items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and str(rel)==name,"relative archive name")
        b=blobs[meta["sha256"]];need(pin(b)=={k:meta[k] for k in ("bytes","sha256")},"whole file")
        path=out/rel;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as stream:stream.write(b)
        os.chmod(path,meta["mode"]);need(path.read_bytes()==b and (path.stat().st_mode&0o7777)==meta["mode"],"reread bytes/mode")
        need(meta["original_path"] not in originals or originals[meta["original_path"]]==b,"one original physical path");originals[meta["original_path"]]=b
    def b(name):return (out/name).read_bytes()
    def j(name):return json.loads(b(name))
    C=j("run/input-transport.json");outer=j("run/actual/report.json")
    need(pin(b("run/input-transport.json"))==dict(bytes=144549,sha256="8f6daf31a9bd10f6823304f4303de51cc6dd72341c3cf789ffcd471d7d9f63ae"),"original frozen input")
    need(outer["status"]=="PASS_JOINT3471_OPTIMIZER132_LIFECYCLE11_REGRESSION" and outer["whole_binding_inverses"] and outer["paired_source_and_native_unchanged"],"actual regression")
    for name,text in C["files"].items():
        need(b("run/source/"+name)==text.encode() and b("run/source/basis/"+name)==C["basis"][name].encode(),"whole source")
        restored=text
        for e in reversed(C["inverse"]["files"][name]["edits"]):
            at=e["offset"];need(restored[at:at+len(e["after"])]==e["after"],"inverse segment");restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
        need(restored==C["basis"][name],"whole original source recovered")
    for pathkey,kind in (("native_path","native"),("source_path","source"),("paired_path","paired")):need(pin(b("image/"+Path(C["image"][pathkey]).name))==C["image"][kind],"whole original image")
    counts={"original16":(16,187,1962),"extended68":(68,408,3994),"rankn48":(48,384,4344),"lifecycle5":(5,None,229),"lifecycle6":(6,None,266)}
    policy=dict(absolute=1e-6,relative=1e-5,nan_equal=True,signed_zero_exact=True)
    need({x["name"] for x in outer["phases"]}==set(counts) and len(outer["phases"])==5,"all five original phases");reviews=[]
    for phase in outer["phases"]:
        name=phase["name"];t=phase["terminal"];n,snap,frames=counts[name]
        need(t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original process")
        raw=b("run/actual/"+name+"/report.json");need(pin(raw)==phase["report"],"whole original report");r=json.loads(raw)
        need(r["status"]==phase["actual_status"] and len(r["cases"])==n and r["frames"]==frames,"all original cases/frames")
        need(all(x["status"]=="PASS" and x.get("exit_code",0)==0 and x["all_responses_before_stdin_EOF"] for x in r["cases"]),"all original case outcomes")
        if snap is not None:need(r["snapshots"]==snap and r["mismatches"]==0 and r["all_inputs_unchanged"] and r["comparison_policy"]==policy,"whole original numerical comparison")
        for ch in ("stdout","stderr"):need(pin(b("run/actual/"+name+"-process/runner."+ch))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole original streams")
        for rel,want in r.get("artifact_manifest",{}).items():need(pin(b("run/actual/"+name+"/"+rel))==want,"whole public artifact")
        for path,want in r.get("input_files",{}).items():need(pin(originals[path])==want,"whole fixed input")
        reviews.append(dict(name=name,cases=n,snapshots=snap,frames=frames,mismatches=r.get("mismatches")))
    result=dict(schema="heptatorch.joint3471.optimizer132.root-complete-archive-review.v1",status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_ALL_PHASES",files=510,unique_blobs=441,all_original_modes_restored=True,all_64_bit_values_parsed_losslessly=True,xz=XZ,bundle=BUNDLE,image=C["image"],numerical_cases=132,lifecycle_cases=11,snapshots=979,phases=reviews,comparison_policy=policy,all_results_bit_exact=False,native_executed_here=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
    (out/"root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
