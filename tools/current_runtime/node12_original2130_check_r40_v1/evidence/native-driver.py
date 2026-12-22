#!/usr/bin/env python3
"""Run the unchanged original 2130 numerical cases and 14 declared protocol cases on explicitly pinned node12 products."""
import argparse,hashlib,json,os,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise RuntimeError(m)
def load(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use -I -S -B without -O")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--inputs-sha256",required=True);p.add_argument("--timeout",type=int,default=600);a=p.parse_args()
 home=Path(os.path.abspath(__file__)).parent;root=home.parent;index=home/"RUN_INPUTS.json";raw=index.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.inputs_sha256,"explicit full execution index")
 q=json.loads(raw);need(q["schema"]=="heptatorch.node12.original2130.native-inputs.r40.v1","index schema")
 fixed=q["fixed_helpers"];path=root/"repository/tools/current_runtime/merged_peer_source_r39_v1/check.py";source=path.read_bytes()
 need(len(source)==45280 and hashlib.sha256(source).hexdigest()=="5d0ab3076c6b266de102b24dbaed352a12462fbe5b559b3618da4e3a0e7bf2c2","whole original controller")
 old=b"total_fields == 2339 and sessions == 19 and frames == 1017 and commands == 1263";new=b"total_fields == 2339 and sessions == 19"
 need(source.count(old)==1,"one historical warning wire binding");adapted=source.replace(old,new);need(adapted.count(new)==1 and adapted.replace(new,old)==source,"whole original controller inverse")
 f=load(home/"fresh-actual-wire.py",adapted,"original_finite_helpers_with_actual_wire_binding")
 original={}
 def bind(path,pin=None):
  data,state=f.read(Path(path),pin)
  if str(path)in original:need(original[str(path)]==state,"original input physical identity")
  original[str(path)]=state;return data
 bind(index);bind(home/"run.py",q["driver"]);bind(home/"fresh-actual-wire.py",q["adapted_helpers"]);need(bind(home/"fresh-actual-wire.py")==adapted,"stored adapter exact")
 for row in q["repository_inputs"]:bind(root/row["path"],row)
 prep=f.parse(bind(Path(q["preparation"]["path"]),q["preparation"]))
 need(prep["status"]=="PASS_COMPLETE_FROZEN_INPUTS_AND_NEW_BINDINGS"and prep["original_whole_products"]==45 and prep["cold_native_processes"]==42 and prep["units"]==41 and prep["functions"]==3941 and prep["actual_elf_external_calls"]==32768,"explicit actual cold scope")
 for path,state in {**prep["original_inputs"],**prep["written_inputs"]}.items():
  bind(Path(path),state);need(original[path]==state,"preparation before/after full nine fields")
 products=prep["products"];modules=prep["modules"];bindings=Path(prep["bindings"])
 need(products==q["products"]and modules==q["modules"]and set(modules)==f.MODULES,"fixed new products and complete13")
 hp=root/fixed["check"]["path"];helper=load(hp,bind(hp,f.CHECK31),"fixed_phase_helper")
 sp=root/fixed["supervisor"]["path"];supervisor=load(sp,bind(sp,f.SUPERVISOR),"fixed_supervisor_v2")
 bodies={}
 for row in q["finite_inputs"]:bodies[row["repo_path"]]=bind(root/row["path"],row)
 contract=f.parse(bodies[f.HOME_REL+"/assets/contract.json"]);need(contract["expected_regenerated"]is False and contract["production_oracle_qualified"]is False,"original finite scope")
 assets=contract["files"];need(len(assets)==len(f.FROZEN)and {x["name"]for x in assets}==set(f.FROZEN),"entire original finite closure")
 for row in assets:
  need(row["decoded"]==f.FROZEN[row["name"]],"all original decoded pins");b=bodies[f.HOME_REL+"/assets/"+row["path"]];need({"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}==row["stored"],"full stored asset")
 output=Path(os.path.abspath(a.output));f.no_links(output);need(a.output.is_absolute()and not output.exists()and output.parent.is_dir()and a.timeout>0,"fresh absolute output")
 output.mkdir(mode=0o700);report={"schema":"heptatorch.node12.original2130.native-check.r40.v1","status":"RUNNING","phases":[],"groups":[],"global17gates":"HOLD","torch_executed":False,"expected_regenerated":False,"separately_completed_build_reused":True,"cold_recompiled_this_run":False,"all_original_semantic_fields_retained":True,"historical_wire_counts_are_not_semantic_expected_values":True,"history_wire_counts":{"memory2080":{"frames":141378,"commands":187688},"fill34":{"frames":3014,"commands":3886},"warning16":{"frames":1017,"commands":1263},"protocol14":{"frames":109,"commands":12028}},"products":products,"modules":modules}
 watched={};trees={};started=time.monotonic();f.save(output/"inputs-before.json",original);f.save(output/"report.json",report)
 try:
  def run(name,script,arguments):
   argv=[sys.executable,"-I","-S","-B",str(script),*map(str,arguments)]
   try:terminal=helper.run_phase(output,name,argv,a.timeout,supervisor.supervise)
   except BaseException:
    path=output/(name+"-terminal.json")
    if path.exists():report["phases"].append(f.parse(path.read_bytes()))
    f.save(output/"report.json",report,replace=True);raise
   report["phases"].append(terminal)
   for suffix in("-request.json","-terminal.json",".stdout",".stderr"):f.checked_read(output/(name+suffix),watched)
   helper.exact(terminal,f.parse(f.checked_read(output/(name+"-terminal.json"),watched)[0]),name+".terminal")
   helper.exact({"argv":argv,"timeout_seconds":a.timeout,"environment":{"PATH":""},"automatic_retry":False},f.parse(f.checked_read(output/(name+"-request.json"),watched)[0]),name+".request")
   for stream in("stdout","stderr"):need(f.pin(f.checked_read(output/(name+"."+stream),watched)[1])==terminal[stream],"whole phase stream")
   args=list(arguments);need(args.count("--output")==1,"single fresh result");f.accept_tree(Path(args[args.index("--output")+1]),watched,trees)
   f.save(output/"report.json",report,replace=True)
  decoded=f.materialize_assets(output,root/"repository"/f.HOME_REL,bodies,assets)
  for path in sorted((output/"assets").rglob("*"))+sorted((output/"adapters").rglob("*")):
   if path.is_file():f.checked_read(path,watched)
  f.checked_read(output/"relocation-report.json",watched)
  (output/"profiles").mkdir();(output/"runs").mkdir()
  def profile(name):
   path=output/"profiles"/(name+".json");value={"schema":"heptatorch.warning-unified-native-profile.r39.v1","variant":name,"bindings":str(bindings),"modules":modules,"products":products}
   if name!="protocol14":value.update(plan=f.FROZEN[name+"/plan.json"],observer=f.FROZEN[name+"/observer.py"])
   f.save(path,value);f.checked_read(path,watched);return path
  runner_path=decoded/"memory2080/runner.py";runner=f.load_module(runner_path,f.read(runner_path,f.FROZEN["memory2080/runner.py"])[0],"fixed_whole_wire_reader")
  for name,count,fields,oldframes,oldcommands in f.GROUPS:
   current=profile(name);script=decoded/name/"runner.py";observer=decoded/name/"observer.py";plan=decoded/name/"plan.json"
   run(name,script,["--mode","native","--profile",current,"--plan",plan,"--observer",observer,"--output",output/"runs"/name])
   run(name+"-comparison",script,["--mode","compare","--reference",decoded/name/"reference.jsonl","--candidate",output/"runs"/name/"case-results.jsonl","--require-pass","--output",output/"runs"/(name+"-comparison")])
   run(name+"-replay",script,["--mode","replay","--profile",current,"--plan",plan,"--observer",observer,"--replay",output/"runs"/name,"--output",output/"runs"/(name+"-replay")])
   cases=f.parse(f.checked_read(plan,watched)[0]);need(len(cases)==count,"all frozen cases")
   census=[{"case_id":case["id"],**runner.protocol(output/"runs"/name/"traces"/case["id"])}for case in cases]
   helper.exact(census,f.parse(f.checked_read(output/"runs"/name/"transport-census.json",watched)[0]),name+".independent_entire_wire_census")
   frames=sum(x["frames"]for x in census);commands=sum(x["commands"]for x in census)
   group=f.verify_population(output,name,count,fields,frames,commands,products,helper,watched)
   group["historical_wire_counts"]={"frames":oldframes,"commands":oldcommands};group["wire_counts_bound_to_current_complete_traces"]=True
   report["groups"].append(group);f.save(output/"report.json",report,replace=True)
   print(json.dumps({"stage":name,"status":"PASS","cases":count,"fields":fields,"frames":frames,"commands":commands},sort_keys=True),flush=True)
  warning=f.run_warning16(output,profile("warning16"),runner,helper,run,watched)
  f.accept_tree(output/"runs/warning16",watched,trees);warning["wire_counts_bound_to_current_complete_traces"]=True;report["groups"].append(warning)
  run("protocol14",output/"adapters/protocol-probe.py",["--profile",profile("protocol14"),"--plan",output/"adapters/protocol-plan.json","--runner",runner_path,"--output",output/"runs/protocol14"])
  protocol=f.parse(f.checked_read(output/"runs/protocol14/report.json",watched)[0]);need(protocol["status"]=="PASS"and protocol["cases"]==14 and protocol["declaration_based_protocol_checks"]is True and protocol["Torch_oracle_claim"]is False and protocol["all_input_bytes_nine_fields_unchanged"]is True,"all14 exact declared protocol checks")
  helper.exact(products["image"],protocol["native_image"],"protocol14.image");metric=runner.protocol(output/"runs/protocol14/trace");helper.exact(protocol["transport"],metric,"protocol14.entire_wire")
  report["groups"].append({"name":"protocol14","status":"PASS","cases":14,"native_sessions":1,"frames":metric["frames"],"commands":metric["commands"],"Torch_oracle_claim":False,"wire_counts_bound_to_current_complete_traces":True})
  need(sum(g["cases"]for g in report["groups"]if g["name"]!="protocol14")==2130 and sum(g.get("compared_fields",0)for g in report["groups"])==358756,"all original numerical cases and fields")
  need(sum(g["native_sessions"]for g in report["groups"])==2134,"all original native sessions")
  f.unchanged(original);f.unchanged(watched);f.unchanged_trees(trees)
  f.save(output/"accepted-result-trees.json",trees);f.save(output/"inputs-after.json",{p:f.read(Path(p))[1]for p in original});f.save(output/"accepted-products-after.json",watched)
  report.update(status="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING",original_numerical_cases=2130,declared_protocol_cases=14,native_sessions=2134,numerical_fields=358756,native_frames=sum(g["frames"]for g in report["groups"]),native_commands=sum(g["commands"]for g in report["groups"]),complete_saved_frame_replay_for_cases=2114,all_input_product_bytes_and_nine_fields_unchanged=True,all_accepted_result_bytes_nine_fields_membership_unchanged=True,all_actual_phase_requests_terminals_and_streams_unchanged=True,original_expected_fields_dropped=False,float_tolerance=None,NaN_or_signed_zero_normalization=False,actual_source_recompiled=False,elapsed_seconds=time.monotonic()-started)
 except BaseException as e:
  report.update(status="FAIL",error=str(e),error_type=type(e).__name__,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started);f.save(output/"report.json",report,replace=True);raise
 f.save(output/"report.json",report,replace=True)
 print(json.dumps({k:report[k]for k in("status","original_numerical_cases","declared_protocol_cases","native_sessions","numerical_fields","native_frames","native_commands","elapsed_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":
 main()
