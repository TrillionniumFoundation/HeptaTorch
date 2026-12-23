"""Run all original16 and preserve the two unimplemented saved-value failures."""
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
 c.need(code==2 and r["status"]=="FAILURES_PRESERVED"and r["cases"]==16 and r["passed"]==14 and r["failed"]==2 and r["complete_population"],"all original16 and exact retained failures")
 failures={row["id"]:row for row in r["results"]if row["status"]!="PASS"}
 c.need(set(failures)=={"f64-rank5-saved_version","f64-rank64-saved_version"},"only original saved-value forward cases remain open")
 for row in failures.values():c.need(row["error"]["native_status"]==7 and "output = view * view"in row["error"]["traceback"],"same actual unsupported value-dependent forward")
 for row in r["results"]:c.need(row["lifetime"]["status"]=="PASS"and row["lifetime"]["all_public_handles_revoked"]and row["wire_replay"],"all16 ownership and full wire")
 c.unchanged();summary={"schema":"heptatorch.seed-release-v7.original16.r40.v1","status":"PASS14_WITH_TWO_ORIGINAL_FAILURES_PRESERVED","original_exit_code":code,"cases":16,"passed":14,"failed":2,"unclosed_cases":sorted(failures),"lifetime_passed":16,"full_wire_passed":16,"original_runner_unchanged":True,"original_report":rp,"all_input_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}
 pin=c.put(out/"report.json",c.encoded(summary));print(c.encoded({"status":summary["status"],"report":pin}).decode(),end="",flush=True)
if __name__=="__main__":main()
