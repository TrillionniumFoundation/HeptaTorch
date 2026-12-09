#!/usr/bin/env python3
"""Read exact published source-evidence capsules; no native or Torch execution."""
from pathlib import Path
import argparse,base64,hashlib,json,lzma
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def run(directory,expected,repository=None,restore=None):
    raw=(directory/"manifest.json").read_bytes();need(sha(raw)==expected,"trusted manifest SHA256")
    manifest=json.loads(raw)
    need(manifest["schema"]=="heptatorch.source-evidence-capsules.v1","explicit source-only capsule schema")
    need(sha((directory/"verify_publication.py").read_bytes())==manifest["verifier_sha256"],"exact published read-only verifier")
    status_raw=(directory/"terminal-statuses.json").read_bytes()
    need(sha(status_raw)==manifest["terminal_statuses_sha256"],"exact terminal summaries")
    statuses=json.loads(status_raw)
    need(all(row["state"]=="succeeded" and row["exit_code"]==0 and row["output_complete"] is True
             and row["output_durable"] is True and row["timed_out"] is False for row in statuses.values()),
         "actual complete source-stage terminal states")
    if restore is not None:
        need(not restore.exists(),"fresh restored output required");restore.mkdir(parents=True)
    reports=[];total=0
    for item in manifest["capsules"]:
        data=bytearray()
        for part in item["parts"]:
            relative=Path(part["path"]);need(not relative.is_absolute() and ".." not in relative.parts,"safe capsule part")
            p=directory/relative;need(p.is_file() and not p.is_symlink(),"regular capsule part")
            text=p.read_bytes();need(len(text)==part["bytes"] and sha(text)==part["sha256"],"full capsule part bytes")
            data.extend(base64.b64decode(text,validate=True))
        packed=bytes(data)
        need(len(packed)==item["xz_bytes"] and sha(packed)==item["xz_sha256"],"complete compressed bytes")
        reader=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        original=reader.decompress(packed,max_length=item["bytes"]+1)
        need(reader.eof and reader.unused_data==b"" and len(original)==item["bytes"]
             and sha(original)==item["sha256"],"one complete XZ stream and exact original bytes")
        if item["logical_name"].endswith(".json"):json.loads(original)
        if restore is not None:
            relative=Path(item["logical_name"]);need(not relative.is_absolute() and ".." not in relative.parts,"safe restore role")
            out=restore/relative;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(original)
            need(out.read_bytes()==original,"full restored bytes")
        reports.append(dict(logical_name=item["logical_name"],bytes=len(original),sha256=sha(original)))
        total+=len(original)
    checked=[]
    if repository is not None:
        for relative,pin in manifest["source_files"].items():
            rp=Path(relative);need(not rp.is_absolute() and ".." not in rp.parts,"safe explicit repository role")
            p=repository/rp;data=p.read_bytes()
            need(len(data)==pin["bytes"] and sha(data)==pin["sha256"],"exact published component source: "+relative)
            checked.append(relative)
    return dict(status="PASS_COMPLETE_SOURCE_EVIDENCE_CAPSULE_READBACK",
        manifest_sha256=expected,capsules=len(reports),original_bytes=total,restored_reports=reports,
        source_files_checked=len(checked),all_xz_streams_complete=True,
        native_or_Torch_executed=False,numeric_qualification_transferred=False)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--expected-manifest-sha256",required=True)
    p.add_argument("--repository",type=Path);p.add_argument("--restore",type=Path)
    a=p.parse_args();print(json.dumps(run(a.directory.resolve(),a.expected_manifest_sha256,
        a.repository.resolve() if a.repository else None,a.restore.resolve() if a.restore else None),
        sort_keys=True,indent=2))
