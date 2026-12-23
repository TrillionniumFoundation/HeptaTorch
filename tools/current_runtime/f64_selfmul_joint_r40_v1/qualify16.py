"""Require all original16, including both saved-value version controls, to pass."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("client","binary","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--expected-image-sha256",required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);idx=c.index(pkg,a.inputs_sha256);out=c.direct(a.output);client=c.direct(a.client)
 c.need(not out.exists()and out.parent.is_dir(),"fresh original16 output")
 raw,bp=c.read(c.direct(a.binary),idx["products"]["image"]);c.need(bp["sha256"]==a.expected_image_sha256,"exact image")
 for name,pin in idx["modules"].items():c.read(client/"heptatorch"/name,pin)
 program=pkg/"independent/run.py";source=c.read(program,idx["files"]["independent/run.py"])[0]
 out.mkdir(mode=0o700);sys.argv=[str(program),"--client",str(client),"--binary",str(a.binary),"--expected-image-sha256",a.expected_image_sha256,"--output",str(out/"actual")]
 code=0
 try:exec(compile(source,str(program),"exec"),{"__name__":"__main__","__file__":str(program)})
 except SystemExit as e:code=e.code if isinstance(e.code,int)else 1
 raw,rp=c.read(out/"actual/report.json");r=c.parse(raw)
 c.need(code==0 and r["status"]=="PASS"and r["cases"]==16 and r["passed"]==16 and r["failed"]==0 and r["complete_population"]and len(r["results"])==16,"all original16 and both saved-value controls pass")
 c.need(all(row["status"]=="PASS"and row["error"]is None for row in r["results"]),"no accepted original failures")
 saved={row["id"]for row in r["results"]if row["id"].endswith("-saved_version")}
 c.need(saved=={"f64-rank5-saved_version","f64-rank64-saved_version"},"both exact original version controls present")
 for row in r["results"]:c.need(row["lifetime"]["status"]=="PASS"and row["lifetime"]["all_public_handles_revoked"]and row["wire_replay"],"all16 ownership and full wire")
 c.unchanged();summary={"schema":"heptatorch.selfmul-joint.original16.r40.v1","status":"PASS_ALL16_INCLUDING_SAVED_VERSION","original_exit_code":code,"cases":16,"passed":16,"failed":0,"unclosed_cases":[],"lifetime_passed":16,"full_wire_passed":16,"original_runner_unchanged":True,"original_report":rp,"all_input_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}
 pin=c.put(out/"report.json",c.encoded(summary));print(c.encoded({"status":summary["status"],"report":pin}).decode(),end="",flush=True)
if __name__=="__main__":main()
