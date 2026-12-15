#!/usr/bin/env python3
"""Corrupt private CAS copies and require the complete readback gate to reject."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok: raise AssertionError(message)
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def census(root): return {str(p.relative_to(root)):digest(p) for p in root.rglob("*") if p.is_file()}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    source=args.records.resolve(strict=True);output=args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    before=census(source)
    report=json.loads((source/"report.json").read_text())
    need(report["status"]=="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD","completed valid original required")
    first=report["cases"][0]["id"]
    owners=json.loads((source/first/"owners.json").read_text())
    manifest_rel=Path("owner-cas/owners")/(owners[0]["sha256"]+".json")
    manifest=json.loads((source/manifest_rel).read_text())
    block_rel=Path("owner-cas/blocks")/(manifest["blocks"][0]+".gz")
    rows=[]
    for name,expected in (
        ("changed-valid-gzip-block","exact raw Owner block digest and extent"),
        ("omitted-manifest-block","complete Owner block manifest identity"),
        ("omitted-owner-observation","all native case Owner observations retained")):
        target=output/name
        shutil.copytree(source,target)
        if name=="changed-valid-gzip-block":
            path=target/block_rel
            raw=bytearray(gzip.decompress(path.read_bytes()));need(raw,"nonempty observed Owner block")
            raw[0]^=1
            path.write_bytes(gzip.compress(raw,mtime=0))
        elif name=="omitted-manifest-block":
            path=target/manifest_rel
            changed=json.loads(path.read_text());changed["blocks"].pop()
            path.write_text(json.dumps(changed,sort_keys=True)+"\n")
        else:
            path=target/first/"owners.json"
            changed=json.loads(path.read_text());changed.pop()
            path.write_text(json.dumps(changed,sort_keys=True)+"\n")
        result_path=output/(name+"-unexpected-pass.json")
        argv=[sys.executable,"-I","-S","-B",str(HERE/"owner_replay.py"),"--records",str(target),"--output",str(result_path)]
        result=subprocess.run(argv,capture_output=True,timeout=180)
        (output/(name+".stdout")).write_bytes(result.stdout)
        (output/(name+".stderr")).write_bytes(result.stderr)
        need(result.returncode!=0 and not result_path.exists() and expected in result.stderr.decode(),
            "specific corruption rejected without PASS: "+name)
        rows.append(dict(name=name,exit_code=result.returncode,expected_error=expected,
            actual_stderr_sha256=hashlib.sha256(result.stderr).hexdigest(),
            changed_file=str(path.relative_to(target)),changed_file_sha256=digest(path),
            rejected_without_pass_receipt=True))
    need(census(source)==before,"all original evidence bytes unchanged")
    result=dict(schema="heptatorch.typed-owned-sgd.owner-controls.v1",
        status="PASS_CORRUPTED_PRIVATE_COPIES_REJECTED",controls=rows,
        original_files=len(before),original_unchanged=True,original_report_sha256=digest(source/"report.json"),
        replay_producer_sha256=digest(HERE/"owner_replay.py"),producer_sha256=digest(Path(__file__)),
        actual_native_executed=False,actual_torch_executed=False)
    (output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__": main()
