#!/usr/bin/env python3
"""Read every captured Owner and actual process stream after the unmodified native gate failed."""
import argparse,gzip,hashlib,json,struct,sys
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(p):
    p=Path(p)
    with p.open("rb")as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
    root=a.input.resolve();actual=root/"actual";report=json.loads((actual/"report.json").read_bytes())
    need(report["status"]=="FAIL_LEAF_HOLE4_NATIVE_LIFECYCLE" and report["cases"]==0 and report["planned_cases"]==4
         and report["frames"]==13 and len(report["failures"])==1,"original incomplete failure remains FAIL")
    terminal=json.loads((root/"process/terminal.json").read_bytes())
    need(terminal["exit_code"]==1 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and not terminal["timed_out"],"complete original failed observer terminal")
    for name in ("stdout","stderr"):need(pin(root/"process"/name)==terminal[name],"whole original stream "+name)
    before=json.loads((root/"build-binding-before.json").read_bytes());after=json.loads((root/"build-binding-after.json").read_bytes())
    need(before==after,"original complete55-object cold reader before and after")
    inputs=json.loads((root/"inputs-before.json").read_bytes())
    need(all(pin(path)==value for path,value in inputs.items()),"entire original observer/binding/reference inputs unchanged")
    rows=json.loads((actual/"owner-snapshots.json").read_bytes());expected={}
    for row in rows:need(expected.setdefault(row["sha256"],row["bytes"])==row["bytes"],"one entire Owner extent per digest")
    cas=actual/"owners"
    need({p.name for p in cas.iterdir()}=={sha+".bin.gz"for sha in expected},"every original captured Owner exactly once")
    whole=0
    for sha,size in expected.items():
        h=hashlib.sha256();count=0
        with gzip.open(cas/(sha+".bin.gz"),"rb")as stream:
            while block:=stream.read(1<<20):h.update(block);count+=len(block)
        need(count==size and h.hexdigest()==sha,"every original Owner byte and gzip CRC/EOF")
        whole+=count
    need(len(rows)==report["owner_snapshots"] and sum(row["bytes"]for row in rows)==report["owner_logical_bytes"]
         and len(expected)==report["complete_owner_files"],"exact all original observation totals")
    transport=json.loads((actual/"case-0000/transport/transport.json").read_bytes())
    need(transport["frames"]==13 and transport["exit_code"]==0 and transport["responses_before_stdin_eof"]is True
         and transport["executable_sha256"]==report["native"]["sha256"],"actual native child completed original protocol")
    response=(actual/"case-0000/transport/responses.frames.bin").read_bytes()
    need(response[-32:]==struct.pack("<8s3Q",b"HTORSP03",3,0,2),"exact last original frame rejects backward with status2")
    result=dict(status="PASS_COMPLETE_CAPTURE_READBACK_OF_ACTUAL2894_HOLE_FAILURE",numeric_gate_status=report["status"],
        completed_cases=0,planned_cases=4,frames=13,owner_observations=len(rows),unique_owner_files=len(expected),
        complete_unique_owner_bytes_read=whole,all_owner_gzip_CRC_and_EOF=True,original_observer_exit_code=1,native_child_exit_code=0,
        complete55_object_binding_before_after_equal=True,last_response_status=2,first_backward_rejected=True,
        post_error_owner_not_captured_by_original_observer=True,rollback_qualification_claimed=False,
        numeric_failure_not_reclassified_as_PASS=True,full_pytorch_rewrite_complete=False)
    with a.output.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()

