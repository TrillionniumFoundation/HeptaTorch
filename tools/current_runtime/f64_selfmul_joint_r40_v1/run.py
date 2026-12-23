"""Restore, cold-build, and execute the self-multiply, saved-version, seed, and original joint regression gates."""
import argparse,concurrent.futures,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--evidence",type=Path,help="Previously restored original evidence; every required member remains pinned")
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
 idx=c.index(pkg,a.inputs_sha256);basepkg=repo/c.relative(idx["regression_basis_namespace"]);bi=c.parse(c.read(basepkg/"INPUTS.json",idx["regression_basis_index"])[0])
 for name,pin in bi["files"].items():c.read(basepkg/c.relative(name),pin)
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key])
 c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"fresh external execution directory")
 out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];phases=[]
 def phase(label,args,timeout=900):
  p=c.phase(out,label,python+args,timeout);phases.append(p);return p
 report={"schema":"heptatorch.selfmul-joint.public.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
 try:
  phase("restore-source",[pkg/"restore.py","--repository",repo,"--output",out/"candidate","--inputs-sha256",a.inputs_sha256])
  phase("cold42-and-link",[pkg/"cold.py","--repository",repo,"--root",out,"--compiler",a.compiler,"--linker",a.linker,"--inputs-sha256",a.inputs_sha256])
  cold_raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(cold_raw);native=out/"cold-qualification-v1/cold1"
  c.need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32707,"complete new native image")
  for name,pin in idx["source_outputs"].items():c.read(out/"candidate"/c.relative(name),pin)
  products={}
  for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(native/name,idx["products"][key])[1]
  products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"])[1]
  evidence=c.direct(a.evidence)if a.evidence else out/"evidence"
  if not a.evidence:
   evidence.mkdir()
   with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
    jobs=[pool.submit(phase,"restore-evidence-"+label,[repo/c.relative(dep["namespace"])/"restore_evidence.py","--output",evidence/label,"--inputs-sha256",dep["evidence_index"]["sha256"]],900)for label,dep in bi["dependencies"].items()]
    for job in jobs:job.result()
  restored=c.parse(c.read(out/"candidate/restore-report.json")[0])
  rq={"basis_package":str(basepkg),"basis_source":restored["regression_basis_source"],"evidence":str(evidence),"output":str(out/"regression"),"candidate":str(out/"candidate"),"cold_report":cold_pin["path"],"cold_pin":{k:cold_pin[k]for k in("bytes","sha256")},"common":bi["files"]["public_common.py"],"inputs":idx["regression_basis_index"],"controller":c.read(pkg/"regression.py",idx["files"]["regression.py"])[0].decode()}
  rqp=c.put(out/"regression-request.json",c.encoded(rq));image=products["image"]
  jobs=[
   ("tracked-leaf-seeds6",[pkg/"independent/tracked_seed6.py","--client",out/"candidate/client","--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/"tracked-leaf-seeds6"],300),
   ("original16",[pkg/"qualify16.py","--client",out/"candidate/client","--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/"independent16","--inputs-sha256",a.inputs_sha256],300),
   ("self-multiply16",[pkg/"independent/self_mul_controls.py","--client",out/"candidate/client","--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/"self-multiply16"],300),
   ("arbitrary-axis-seeds10",[pkg/"independent/seed_controls10.py","--client",out/"candidate/client","--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/"seed-controls10"],300),
   ("original192-and2130plus14",[basepkg/"invoke_json.py","--program",pkg/"regression.py","--program-sha256",idx["files"]["regression.py"]["sha256"],"--input",out/"regression-request.json","--input-sha256",rqp["sha256"]],2100)]
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
   futures=[pool.submit(phase,*job)for job in jobs]
   for future in futures:
    try:future.result()
    except BaseException as error:errors.append(str(error))
  c.need(not errors,"complete public populations: "+"; ".join(errors))
  reports={}
  for key,path in(("tracked6","tracked-leaf-seeds6/report.json"),("original16","independent16/report.json"),("selfmul16","self-multiply16/report.json"),("seeds10","seed-controls10/report.json"),("regression","regression/REPORT.json")):
   raw,pin=c.read(out/path);reports[key]={"pin":pin,"value":c.parse(raw)}
  r6=reports["tracked6"]["value"];r16=reports["original16"]["value"];rsm=reports["selfmul16"]["value"];r10=reports["seeds10"]["value"];rg=reports["regression"]["value"]
  c.need(r6["status"]=="PASS"and r6["cases"]==r6["passed"]==6 and r6["failed"]==0 and r6["complete_population"],"all6 tracked leaf seed cases")
  c.need(r6["reference"]==idx["files"]["independent/torch-reference.json"],"same fixed actual Torch observations")
  for row in r6["results"]:c.need(row["lifetime"]["status"]=="PASS"and row["wire_replay"],"all6 lifetime and full wire")
  c.need(r16["status"]=="PASS_ALL16_INCLUDING_SAVED_VERSION"and r16["passed"]==16 and r16["failed"]==0 and r16["lifetime_passed"]==16 and r16["full_wire_passed"]==16 and not r16["unclosed_cases"],"all original16 including saved versions")
  c.need(rsm["status"]=="PASS"and rsm["cases"]==rsm["passed"]==16 and rsm["failed"]==0 and rsm["complete_population"]and rsm["native_sessions_attempted"]==32,"all16 exact published self-multiply controls")
  for row in rsm["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["lifetime"]["all_public_handles_revoked"]and row["wire_replay"],"all self-multiply lifetime and full wire")
  for observed in(r6,rsm,r10):c.need(observed["image"]==idx["products"]["image"],"all control populations use exact new image")
  c.need(r10["status"]=="PASS"and r10["cases"]==r10["passed"]==10 and r10["failed"]==0 and r10["complete_population"],"all10 new seed cases")
  for row in r10["results"]:c.need(row["lifetime"]["status"]=="PASS"and row["wire_replay"],"all10 lifetime and full wire")
  c.need(rg["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14","every original joint regression")
  c.unchanged();report.update(status="PASS_SELFMUL_SAVED_VERSION_ALL48_AND192_AND2130PLUS14",functions=3963,units=42,external_calls=32707,call_headroom=61,original16_passed=16,original16_failed=0,selfmul_controls16=16,selfmul_controls_lifetime=16,selfmul_controls_full_wire=16,original16_lifetime=16,original16_full_wire=16,seed_controls=10,seed_controls_lifetime=10,seed_controls_full_wire=10,tracked_seed_controls=6,tracked_seed_lifetime=6,tracked_seed_full_wire=6,tracked_seed_reference=r6["reference"],focused192=192,original_numerical=2130,original_protocol=14,original_numerical_fields=358756,reports=reports,products=products,cold=cold_pin,all_input_bytes_and_nine_fields_unchanged=True,original_comparators_and_numeric_expectations_unchanged=True,current_torch_executed=False,all17_gates_closed=False,default_runtime_promoted=False)
  rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":image}).decode(),end="",flush=True)
 except BaseException as error:
  report.update(status="FAIL_PUBLIC_SELFMUL_REPRODUCTION",error_type=type(error).__name__,error=str(error))
  if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
  raise
if __name__=="__main__":main()
