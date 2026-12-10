#!/usr/bin/env python3
"""Collect verified Mish v2 source identities and complete reports, without new measurement."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("run","source","controller-status","controller-directory","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();run=a.run.resolve(strict=True);source=a.source.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    files={}
    def bind(name,path,pin=None):
        s=path.stat();raw=path.read_bytes();t=path.stat()
        need(path.is_file() and not path.is_symlink() and (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),"unchanged complete report")
        need(pin is None or sha(raw)==pin,"exact completed report identity")
        files[name]=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode));return raw
    c=json.loads(bind("source/source-contract.json",source/"source-contract.json","8b9c218d9742bf5cda90c901d5f2aa80518a300c4c18956a905c06e551313b1b"))
    for group in ("kernel_files","local_inputs"):
        for name,pin in c[group].items():bind("source/"+name,source/name,pin)
    native=json.loads(bind("producer/report.json",run/"qualification/report.json","1ccaddd81dc48397f8d60b68885a28d213dc33c2190b19026722f41b1be5cd83"))
    reader_raw=bind("reader/report.json",run/"readback/report.json","b02fbd5ccb65c79bbbf1d29c08d9e25ed5ac874c14e149da900ebbf6bbc7c3e2");reader=json.loads(reader_raw)
    chain_raw=bind("qualification-chain.json",run/"qualification-chain.json","8744a297fc1f87f674a137f3b85982c82f8312113bb6555bf0a3884c927c4ed5");chain=json.loads(chain_raw)
    cold=json.loads(bind("cold/report.json",run/"two-cold/report.json"))
    status_raw=bind("controller/status.json",a.controller_status.resolve(strict=True));status=json.loads(status_raw)
    need(chain["status"]=="PASS_MISH_BOUNDED_F32_COMPLETE_QUALIFICATION" and chain["complete"] is True
         and native["status"]=="PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE" and reader["status"]=="PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
         and native["source_sha256"]==reader["source_sha256"]==cold["source_sha256"]==c["candidate_source_sha256"]=="d20cd6c982eb3baefe7987592c51a31e9df51b4812cee0e6894313e407fcee4b"
         and native["native_sha256"]==reader["native_sha256"]==cold["native_sha256"]=="a21256840e47d5dd93ab9ea85edaeab90a9df1f80fd40b9d6a902fc88096f3a8"
         and native["cases"]==reader["cases"]==2632 and native["first_backwards"]==1320 and native["lifecycle_cases"]==26
         and reader["frames"]==44853 and reader["native_processes"]==167 and reader["physical_owner_files"]==15252
         and reader["lifecycle_resource_numerical_predicates_replayed"] is True
         and reader["complete_numerical_checks"]==native["numerical_checks"]
         and reader["native_executed_by_reader"] is False and reader["Torch_executed_by_reader"] is False
         and reader["all_original_requests_responses_and_owner_bytes_consumed"] is True
         and status["state"]=="succeeded" and status["exit_code"]==0 and status["output_complete"] and status["output_durable"]
         and all(s["exit_code"]==0 for s in chain["steps"]),"complete native, cold and pure-reader qualification")
    for name in ("evidence-files.json","read-files.json"):
        pin=reader[("evidence_files" if name.startswith("evidence") else "read_files")+"_manifest_sha256"]
        bind("reader/"+name,run/"readback"/name,pin)
    for name in ("native-processes.json","lifecycle.json","lifecycle-reference.json","resource.json","resource-reference.json",
                 "resource-limits-before.txt","resource-limits-after.txt","resource-limits-restricted.txt","resource-status-before.txt",
                 "source-input-manifest.json","oracle-provenance.json"):
        bind("producer/"+name,run/"qualification"/name)
    for name in ("cold-chain.json",):bind(name,run/name)
    bind("cold/source-controls.json",run/"two-cold/source-controls.json")
    bind("cold/source-projection.json",run/"two-cold/candidate/projection.json")
    for label,pin in zip(("native-1","native-2"),cold["build_sha256"]):bind("cold/"+label+"/build.json",run/"two-cold"/label/"build.json",pin)
    for path in sorted(a.controller_directory.iterdir()):
        if path.is_file():bind("controller/"+path.name,path)
    for label in ("stdout","stderr"):
        need(files["controller/"+label+".log"]["bytes"]==status["log_bytes"][label]["seen"]==status["log_bytes"][label]["stored"]
             and status["log_synced"][label] and not status["log_truncated"][label],"complete controller output and EOF")
    (out/"reader.json").write_bytes(reader_raw);(out/"qualification-chain.json").write_bytes(chain_raw);(out/"controller-status.json").write_bytes(status_raw)
    (out/"resource.json").write_bytes((run/"qualification/resource.json").read_bytes())
    summary={k:v for k,v in native.items() if k!="owner_files"}
    summary.update(schema="heptatorch.mish-f32.verified-v2.terminal.v1",status=chain["status"],
        source_contract_sha256=sha((source/"source-contract.json").read_bytes()),native_report_sha256=chain["native_report_sha256"],
        reader_report_sha256=chain["reader_report_sha256"],frames=reader["frames"],physical_owner_files=reader["physical_owner_files"],
        physical_owner_bytes=reader["physical_owner_bytes"],independent_physical_readback_completed=True,
        full_bounded_mish_qualification_complete=True,full_pytorch_rewrite_complete=False,
        complete_raw_producer_archive_transport_completed=False,original_v1_failure_retained=True,
        old_target_still_rejects_after_same_view_refresh=True,source_parent_functions=1027,candidate_functions=1034)
    (out/"terminal.json").write_bytes(enc(summary))
    manifest=enc(dict(schema="heptatorch.mish-f32.verified-v2.report-source-bundle.v1",files=files,
        complete_source_and_reports=True,complete_physical_execution_archive=False,full_pytorch_rewrite_complete=False))
    (out/"report-source-manifest.json").write_bytes(manifest)
    archive=out/"complete-source-reports-and-logs.tar.xz"
    with lzma.LZMAFile(archive,"wb",format=lzma.FORMAT_XZ,filters=[{"id":lzma.FILTER_LZMA2,"preset":9,"dict_size":256<<20}]) as z:
        with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT) as tar:
            for name,row in sorted(files.items()):
                raw=Path(row["path"]).read_bytes();need(sha(raw)==row["sha256"],"complete original source/report unchanged")
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=row["mode"];info.mtime=0;tar.addfile(info,io.BytesIO(raw))
            info=tarfile.TarInfo("MANIFEST.json");info.size=len(manifest);info.mode=0o444;info.mtime=0;tar.addfile(info,io.BytesIO(manifest))
    seen=set()
    with tarfile.open(archive,"r:xz") as tar:
        for member in tar:
            need(member.isfile() and member.name not in seen,"unique ordinary member");seen.add(member.name);raw=tar.extractfile(member).read()
            if member.name=="MANIFEST.json":need(raw==manifest,"complete embedded manifest")
            else:
                row=files[member.name];need(sha(raw)==row["sha256"] and len(raw)==row["bytes"] and member.mode==row["mode"],"every decompressed full member")
    need(seen==set(files)|{"MANIFEST.json"},"complete report/source census")
    for row in files.values():need(sha(Path(row["path"]).read_bytes())==row["sha256"],"all original files retained")
    receipt=dict(status="PASS_COMPLETE_SOURCE_REPORT_AND_LOG_READBACK",archive_bytes=archive.stat().st_size,
        archive_sha256=sha(archive.read_bytes()),files=len(files),payload_bytes=sum(r["bytes"] for r in files.values()),
        complete_physical_execution_archive=False,full_pytorch_rewrite_complete=False)
    (out/"bundle-receipt.json").write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=="__main__":main()
