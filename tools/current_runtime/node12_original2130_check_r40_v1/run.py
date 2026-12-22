#!/usr/bin/env python3
"""Validate explicitly pinned Node12 HIA products against the original 2130 numerical and 14 protocol cases."""
import argparse,hashlib,json,os,sys,time,traceback,types
from pathlib import Path
PUBLIC_REL="tools/current_runtime/node12_original2130_check_r40_v1"
TARGET={"image":{"bytes":14925824,"sha256":"8f2cedd0ccc0ba50d188deaa60d8e209d7651beff557aa0a408a750578bfb5a9"},"runtime":{"bytes":13004017,"sha256":"d9e37c41c2a1a289bda91c031a0cded68802b066505ba15f51b2b6dae3294bea"},"manifest":{"bytes":7785,"sha256":"cab7b0305b5095e71750da94af31962b30b003705b1d46a358ecdf019f2bf397"}}
def need(v,m):
 if not v:raise RuntimeError(m)
def module(path,raw,name):
 value=types.ModuleType(name);value.__file__=str(path);exec(compile(raw,str(path),"exec"),value.__dict__);return value
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use isolated -I -S -B without -O")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--products",type=Path,required=True);p.add_argument("--products-sha256",required=True);p.add_argument("--inputs-sha256",required=True);p.add_argument("--timeout",type=int,default=900);a=p.parse_args()
 home=Path(os.path.abspath(__file__)).parent;repo=home.parents[2];need(repo/PUBLIC_REL==home,"fixed public namespace")
 original_path=home/"original/fresh-check.py";raw=original_path.read_bytes();need(len(raw)==45280 and hashlib.sha256(raw).hexdigest()=="5d0ab3076c6b266de102b24dbaed352a12462fbe5b559b3618da4e3a0e7bf2c2","whole fixed finite helper")
 f=module(original_path,raw,"fixed_finite_input_helpers");watched={};bodies={}
 def bind(path,expected=None):
  raw,state=f.read(Path(path),expected)
  if str(path)in watched:need(watched[str(path)]==state,"input nine-field identity")
  watched[str(path)]=state;return raw
 indexraw=bind(home/"INPUTS.json");need(hashlib.sha256(indexraw).hexdigest()==a.inputs_sha256,"explicit public INPUTS SHA");q=f.parse(indexraw)
 need(q["schema"]=="heptatorch.node12.original2130.public-inputs.r40.v1","public input schema")
 need(q["target"]==TARGET and q["frontend_index"]=={"bytes":1649,"sha256":"ae5fe02955939df509d74273e202a8162f56ebe856966031bff6a95c600707d3"},"fixed native and frontend targets")
 for path,pin in q["resources"].items():
  rel=f.canonical_relative(path);bodies[path]=bind(repo/rel,pin)
 need(PUBLIC_REL+"/run.py"in bodies and bodies[PUBLIC_REL+"/original/fresh-check.py"]==raw,"self and original complete closure")
 modules=f.parse(bodies[PUBLIC_REL+"/CLIENT_INPUTS.json"]);need(set(modules)==f.MODULES and modules==q["modules"] and f.pin(watched[str(home/"CLIENT_INPUTS.json")])==q["frontend_index"],"complete fixed13")
 for name,pin in modules.items():need(f.pin(watched[str(home/"companion/heptatorch"/name)])==pin,"companion full pins")
 need(a.products.is_absolute(),"absolute products contract");specr=bind(a.products);need(hashlib.sha256(specr).hexdigest()==a.products_sha256,"explicit products input SHA");spec=f.parse(specr);need(spec["schema"]=="heptatorch.node12.original2130.products.r40.v1"and set(spec["products"])=={"image","runtime","manifest","build"},"products schema")
 products=spec["products"];C=Path(products["build"]["path"]).parent
 for name,pin in products.items():
  path=Path(pin["path"]);need(path.is_absolute()and path.parent==C,"four product absolute directory");data=bind(path,pin)
  if name in TARGET:need(f.pin(watched[str(path)])==TARGET[name],"exact Node12 executable source manifest")
 cold=f.parse(bind(Path(spec["cold_report"]["path"]),spec["cold_report"]));need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["products"]["cold1"]["directory"]==str(C)and cold["actual_elf_external_calls"]==32768 and cold["native_compiler_and_linker_processes"]==42 and cold["identical_whole_products"]==45,"matching actual cold report")
 need(cold["products"]["cold1"]["build"]==f.pin(products["build"])and cold["limits"]==q["limits"]and len(q["limits"])==14,"exact build and fourteen capacities")
 output=Path(os.path.abspath(a.output));f.no_links(output);need(a.output.is_absolute()and not output.exists()and output.parent.is_dir()and a.timeout>0,"fresh absolute output required");need(repo not in output.parents and output!=repo,"output outside repository")
 need(q["check_helper"]=="tools/current_runtime/grad_owned_f64_dag_r39_v1/check.py" and q["supervisor_helper"]=="tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py","fixed supervisor paths");need(q["resources"][q["check_helper"]]==f.CHECK31 and q["resources"][q["supervisor_helper"]]==f.SUPERVISOR,"fixed supervisor pins")
 helper_path=repo/q["check_helper"];helper=module(helper_path,bodies[q["check_helper"]],"fixed_supervised_phase_helper");supervisor_path=repo/q["supervisor_helper"];supervisor=module(supervisor_path,bodies[q["supervisor_helper"]],"fixed_descendant_supervisor")
 f.unchanged(watched);output.mkdir(mode=0o700);started=time.monotonic();report={"schema":"heptatorch.node12.original2130.public-entry.r40.v1","status":"RUNNING","phases":[],"all17_global_gates":"HOLD","expected_regenerated":False,"Torch_executed":False,"actual_source_compilation_in_this_entry":False,"previously_completed_cold_products_explicitly_bound":True,"products":products};f.save(output/"inputs-before.json",watched);f.save(output/"report.json",report)
 try:
  def phase(name,argv):
   try:receipt=helper.run_phase(output,name,argv,a.timeout,supervisor.supervise)
   except BaseException:
    t=output/(name+"-terminal.json")
    if t.exists():report["phases"].append(f.parse(t.read_bytes()))
    f.save(output/"report.json",report,replace=True);raise
   report["phases"].append(receipt)
   for suffix in("-request.json","-terminal.json",".stdout",".stderr"):bind(output/(name+suffix))
   helper.exact(receipt,f.parse(bind(output/(name+"-terminal.json"))),name+".terminal")
   for stream in("stdout","stderr"):need(f.pin(watched[str(output/(name+"."+stream))])==receipt[stream],"whole phase stream")
   f.save(output/"report.json",report,replace=True)
  def json_phase(name,filename,payload):
   path=output/(name+"-input.json");f.save(path,payload);input_raw=bind(path);source_path=home/filename
   phase(name,[sys.executable,"-I","-S","-B",str(home/"execute-json.py"),"--source",str(source_path),"--source-sha256",q["resources"][PUBLIC_REL+"/"+filename]["sha256"],"--input",str(path),"--input-sha256",hashlib.sha256(input_raw).hexdigest()])
  git_files=[{"path":r["path"],"text":bodies[r["source"]].decode(),"bytes":r["bytes"],"sha256":r["sha256"],"git_blob_sha":r["git_blob_sha"]}for r in q["git_files"]]
  helpers=[{"path":r["path"],"source":str(repo/r["source"]),"bytes":r["bytes"],"sha256":r["sha256"]}for r in q["fixed_helpers"]]
  workspace=output/"workspace"
  prepare={"root":str(workspace),"git_files":git_files,"fixed_helpers":helpers,"cold_report":spec["cold_report"],"cold_directory":str(C),"products":products,"client":str(home/"companion/heptatorch"),"client_index":{"path":str(home/"CLIENT_INPUTS.json"),**q["frontend_index"]},"modules":modules,"limits":q["limits"],"source":bodies[PUBLIC_REL+"/prepare.py"].decode()}
  json_phase("prepare","prepare.py",prepare)
  prepath=workspace/"preparation-report.json";preraw=bind(prepath);prep=f.parse(preraw);need(prep["status"]=="PASS_COMPLETE_FROZEN_INPUTS_AND_NEW_BINDINGS","whole preparation")
  repository_inputs=[{"path":"repository/"+r["path"],"bytes":r["bytes"],"sha256":r["sha256"]}for r in git_files+helpers]
  finite_inputs=[{"repo_path":r["path"],"path":"repository/"+r["path"],"bytes":r["bytes"],"sha256":r["sha256"]}for r in git_files if "/assets/"in r["path"]or"/original/protocol"in r["path"]]
  elf=next(r for r in helpers if r["path"].endswith("inspect_relocations.py"));finite_inputs.append({"repo_path":elf["path"],"path":"repository/"+elf["path"],"bytes":elf["bytes"],"sha256":elf["sha256"]})
  assemble={"root":str(workspace),"preparation":{"path":str(prepath),**f.pin(watched[str(prepath)])},"repository_inputs":repository_inputs,"finite_inputs":finite_inputs,"fixed_helpers":{"check":{"path":"repository/"+q["check_helper"]},"supervisor":{"path":"repository/"+q["supervisor_helper"]}},"driver":bodies[PUBLIC_REL+"/native_check.py"].decode(),"source":bodies[PUBLIC_REL+"/assemble-driver.py"].decode()}
  json_phase("driver-source","assemble-driver.py",assemble)
  child_inputs=workspace/"driver-v1/RUN_INPUTS.json";cr=bind(child_inputs)
  phase("qualification",[sys.executable,"-I","-S","-B",str(workspace/"driver-v1/run.py"),"--inputs-sha256",hashlib.sha256(cr).hexdigest(),"--output",str(output/"qualification"),"--timeout",str(a.timeout)])
  resultpath=output/"qualification/report.json";result=f.parse(bind(resultpath))
  need(result["status"]=="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING"and result["original_numerical_cases"]==2130 and result["declared_protocol_cases"]==14 and result["native_sessions"]==2134 and result["numerical_fields"]==358756 and result["complete_saved_frame_replay_for_cases"]==2114,"complete original finite qualification")
  need(result["all_input_product_bytes_and_nine_fields_unchanged"]is True and result["all_accepted_result_bytes_nine_fields_membership_unchanged"]is True and result["all_actual_phase_requests_terminals_and_streams_unchanged"]is True,"all complete qualification integrity checks")
  for name,pin in products.items():helper.exact(f.pin(pin),f.pin(result["products"][name]),"exact copied product."+name)
  helper.exact(modules,result["modules"],"exact thirteen modules")
  f.unchanged(watched);f.save(output/"inputs-after.json",{p:f.read(Path(p))[1]for p in watched})
  report.update(status="PASS_PUBLIC_NODE12_ORIGINAL_2130_AND_14",qualification_report={"path":str(resultpath),**f.pin(watched[str(resultpath)])},original_numerical_cases=2130,declared_protocol_cases=14,native_sessions=2134,numerical_fields=358756,native_frames=result["native_frames"],native_commands=result["native_commands"],whole_saved_frame_replay_cases=2114,all_original_source_fields_expected_values_and_lifetime_checks_preserved=True,all_entry_input_bytes_and_nine_fields_unchanged=True,elapsed_seconds=time.monotonic()-started)
 except BaseException as e:
  report.update(status="FAIL",error=str(e),error_type=type(e).__name__,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started);f.save(output/"report.json",report,replace=True);raise
 f.save(output/"report.json",report,replace=True);print(json.dumps({k:report[k]for k in("status","original_numerical_cases","declared_protocol_cases","native_sessions","numerical_fields","native_frames","native_commands","elapsed_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":
 main()
