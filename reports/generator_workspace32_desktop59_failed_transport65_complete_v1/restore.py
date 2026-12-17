#!/usr/bin/env python3
"""Restore all65 actual failed transport files without opening their original roots."""
import argparse,base64,gzip,hashlib,json,os,stat,sys
from pathlib import Path
def need(ok,text):
    if not ok:raise ValueError(text)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real -I -S -B")
    p=argparse.ArgumentParser();p.add_argument("--bundle",type=Path,required=True);p.add_argument("--capture",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    audit={"original_file_read_attempts":0}
    def guard(event,args):
        if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:raise RuntimeError("pure restore")
        if event=="open" and args and isinstance(args[0],(str,bytes)):
            path=os.fsdecode(args[0])
            if path.startswith("/data/heptatorch-generator59-desktop-r3-v1"):
                audit["original_file_read_attempts"]+=1;raise RuntimeError("original roots forbidden")
    sys.addaudithook(guard)
    encoded=a.bundle.read_bytes();need(len(encoded)==52937 and sha(encoded)=="03d194b1291deb38b323253b127a6651d3e78500cd82a55879e0872db5cf5526","complete encoded body")
    compressed=base64.b64decode(encoded,validate=False);need(len(compressed)==39701 and sha(compressed)=="7f21c2d85d03be02184a16849e8fc48012da1fd6c508f5c0eb0cf92154567c5a","complete compressed body")
    raw=gzip.decompress(compressed);need(len(raw)==182079 and sha(raw)=="0e9c6b324af5e6b1768302e05ba257faad2cec172aa74580c3640e2abbf54232","complete original JSON")
    bundle=json.loads(raw);need(bundle["schema"]=="heptatorch.desktop59.original-transport-failure-files.v1","exact schema")
    files=bundle["files"];need(len(files)==65 and sum(r["bytes"] for r in files.values())==115210,"all65 actual files")
    capture=json.loads(a.capture.read_bytes());need(capture["files"]==65 and capture["payload_bytes"]==115210
        and capture["bundle"]=={"bytes":len(raw),"sha256":sha(raw)} and capture["actual_failed_stage_count"]==13
        and capture["partial_Git_object_store_archived"] is False and capture["old_failed_outcome_reclassified"] is False,"whole capture scope")
    out=a.output.absolute();need(not out.exists(),"fresh restore");out.mkdir(parents=True)
    bodies={}
    for name,row in files.items():
        q=Path(name);need(not q.is_absolute() and ".." not in q.parts and q.as_posix()==name,"safe exact member")
        need(row["original_path"]=="/data/heptatorch-generator59-desktop-r3-v1/"+name,"original path retained")
        raw=base64.b64decode(row["data_base64"],validate=True)
        need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"entire member")
        path=out/q;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(row["mode"])
        need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==row["mode"] and path.stat().st_nlink==1,"whole original mode and bytes")
        bodies[name]=raw
    need(sha(bodies["execution-v1/report.json"])=="78d82b6cc3f328048c3a65226a40e8dbeda4d69bff3ed5ce49791bd9ce7144ba","whole original failure")
    report=json.loads(bodies["execution-v1/report.json"])
    need(report["status"]=="FAIL" and len(report["stages"])==13 and set(report["checkouts"])=={"project"},"actual old transport outcome")
    for index,stage in enumerate(report["stages"]):
        name="execution-v1/processes/"+stage["label"]+"/"
        request=json.loads(bodies[name+"request.json"]);receipt=json.loads(bodies[name+"runner.json"])
        need(request==stage["request"] and receipt==stage["receipt"] and receipt["argv"]==request["argv"],"whole actual request and receipt")
        need(receipt["started"] and receipt["exit_code"]==(128 if index==12 else 0)
            and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
            and not receipt["running_descendants_after_cleanup"],"complete original actual Git terminal")
        for stream in ("stdout","stderr"):
            raw=bodies[name+"runner."+stream];need(receipt[stream+"_EOF"] and len(raw)==receipt[stream+"_bytes"]
                and sha(raw)==receipt[stream+"_sha256"],"entire actual stream")
    need(sha(bodies["execution-v1/processes/support-git-checkout/runner.stderr"])=="da118fc712fa33415df17982787d450e4ec49047a5773ac2f497b59600488bbc","actual network failure")
    outer=json.loads(bodies["execution-authority/runner.json"]);request=json.loads(bodies["execution-authority/request.json"])
    need(outer["argv"]==request["argv"] and outer["pid"]==2832156 and outer["exit_code"]==1,"whole old outer identity")
    for stream in ("stdout","stderr"):
        raw=bodies["execution-authority/runner."+stream];need(outer[stream+"_EOF"] and outer[stream+"_bytes"]==len(raw)
            and outer[stream+"_sha256"]==sha(raw),"whole old outer stream")
    index_raw=bodies["source/source-index.json"];need(sha(index_raw)=="bd5c909e7f52f49e6365efd18b78538e9c4dd87f1baa3e4623b28c6716666d59","fixed original eight-source producer")
    index=json.loads(index_raw)
    need(index["file_count"]==len(index["files"])==7,"complete original producer")
    for name,row in index["files"].items():
        raw=bodies["source/"+name];need(len(raw)==row["bytes"] and sha(raw)==row["sha256"]
            and files["source/"+name]["mode"]==row["mode"],"whole original producer source and mode")
    need(audit["original_file_read_attempts"]==0,"zero original-root reads")
    proof=dict(status="PASS_ALL65_COMPLETE_FAILED_TRANSPORT_FILES_AND_MODES",files=65,original_bytes=115210,
        original_file_read_attempts=0,actual_original_stage_count=13,original_outer_pid=2832156,
        original_outer_exit_code=1,original_Git_checkout_exit_code=128,source_files=8,
        previous_failure_reclassified=False,partial_Git_object_store_archived=False,
        native_executed=False,Torch_executed=False,original59_qualified=False,original131_qualified=False)
    (out.parent/(out.name+"-proof.json")).write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps(proof,sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
