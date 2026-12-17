#!/usr/bin/env python3
"""Execute the complete unchanged 48 normal recipes against one whole pinned HIA/ELF."""
import argparse,importlib.util,json,os,shutil,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module():
 s=importlib.util.spec_from_file_location("normal48_core",HERE/"core.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 c=module();p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("project","build","reference","reference-report","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-sha256",required=True);p.add_argument("--native-sha256",required=True);p.add_argument("--functions",type=int,required=True);a=p.parse_args()
 c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated -I -S -B finite native collector")
 c.need(not a.output.exists() and shutil.disk_usage(a.output.parent).free>=2<<30,"new output and original disk floor")
 source=a.build/"runtime.hepta";binary=a.build/"heptatorch";build=a.build/"build.json"
 build_pin={str(x):c.pin(x) for x in (source,binary,build)}
 declared=json.loads(build.read_bytes())
 c.need(build_pin[str(source)]["sha256"]==a.source_sha256==declared["source_sha256"] and build_pin[str(binary)]["sha256"]==a.native_sha256==declared["native_sha256"] and declared["functions"]==a.functions,"whole actual source/ELF/build identity")
 m=c.modules(a.project);ref,checks=c.reference(a.reference,a.reference_report,m["model"])
 source_paths={*HERE.glob("*.py"),*HERE.glob("*.json"),*(a.project/n for n in m["common"].PINS),a.project/"tests/rankn_inplace_not_v1/common.py",a.reference,a.reference_report,source,binary,build}
 inputs={str(x):c.pin(x) for x in sorted(source_paths)}
 a.output.mkdir(mode=0o700);(a.output/"sessions").mkdir()
 c.dump(a.output/"inputs.json",inputs);c.dump(a.output/"reference-model-checks.json",checks)
 c.dump(a.output/"scope.json",dict(cases=48,dtypes=[0,4,5,6],modes=list(m["model"].MODES),geometries=[x[0] for x in m["model"].GEOMETRIES],literal_original_rows_unchanged=True,public_retain_opcode=93,public_retain_query_opcode=94,public_inplace_opcode=60028,global_grad_mode_API_not_implemented_by_fixture=True,complete_AD_owner_semantic_model=False,native_error_classification_complete=False,runtime_qualified=False))
 cas=m["cas"].Writer(a.output/"owner-cas");rows=[];started=time.monotonic()
 for index,row in enumerate(ref):
  c.need(time.monotonic()-started<1920,"four-mode finite execution deadline")
  c.need(shutil.disk_usage(a.output.parent).free>=1<<30,"unchanged original disk reserve")
  c.need(sum(x.stat().st_size for x in a.output.rglob("*") if x.is_file())<256<<20,"four-mode bounded complete output")
  target=a.output/"sessions"/("case-%02d"%index);target.mkdir()
  session=m["wire"].Session(binary,directory=target/"transport")
  actual=c.execute_case(m,session,cas,row);c.dump(target/"result.json",actual)
  with (target/"frames.jsonl").open("x") as f:
   for frame in actual["frames"]:f.write(json.dumps(frame,sort_keys=True)+"\n")
  rows.append(actual);print(json.dumps(dict(case=actual["id"],completed=len(rows),frames=actual["terminal"]["frames"],gaps=len(actual["gaps"]),blocked=actual["blocked"],error=actual["error"],finish_error=actual["finish_error"])),flush=True)
 c.need(len(rows)==48 and all(c.pin(Path(x))==v for x,v in inputs.items()),"all original48 and all complete inputs unchanged")
 failures=[x["id"] for x in rows if x["gaps"] or x["blocked"] or x["error"] or x["finish_error"] or x["terminal"]["exit_code"]!=0]
 result=dict(schema="heptatorch.original48.normal-API.native.v1",status="MATCHED_ALL_ORIGINAL48_FINITE_FIELDS" if not failures else "OBSERVED_COMPLETE_ORIGINAL48_WITH_OPEN_DIFFERENCES",cases=48,failed=failures,observed_gaps=sum(len(x["gaps"]) for x in rows),frames=sum(x["terminal"]["frames"] for x in rows),complete_Owner_observations=sum(len(x["observations"]) for x in rows),rows=rows,inputs=inputs,source=c.pin(source),native=c.pin(binary),build=c.pin(build),source_functions=a.functions,all_complete_inputs_unchanged=True,owner_cas=cas.report(),actual_pid=os.getpid(),actual_argv=sys.orig_argv,actual_Torch_executed=False,complete_original_reference_environment_custody_replayed=False,full48_normal_recipes_executed=True,complete_AD_owner_semantic_model=False,native_error_classification_complete=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 c.dump(a.output/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("rows","inputs","actual_argv","failed")}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
