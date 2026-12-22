"""Verify frozen SiLU376 histories and unchanged native products through an immutable Joint3892 dependency."""
import argparse,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
HANDOFF_PIN={"bytes":12896,"sha256":"f400de8bd947fc932bacb08cdfa3c6479bd0247808592bbe3419a1d886b8fc1a"}
QUALIFICATION_PIN={"bytes":28849,"sha256":"d781c5d72dcd396f39145dd372ad89b5e40aa880ad9bdf9cdfbeb4a879b9815a"}
READER_PIN={"bytes":40017,"sha256":"d55557374a2050007e55901309ccc8d0bbe51c4e01e33ee625fc81cf72c0e058"}
IMAGE_PIN={"bytes":14442496,"sha256":"aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f"}
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(name):
 p=PurePosixPath(name)
 assert name and str(p)==name and not p.is_absolute() and "\\" not in name
 assert all(part not in (".","..") for part in p.parts)
 return name
def physical(path):
 s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
 return {key:str(getattr(s,key)) for key in FIELDS}
def read(path,expected=None):
 before=physical(path);raw=path.read_bytes();assert physical(path)==before and len(raw)==int(before["st_size"])
 if expected is not None:assert pin(raw)=={key:expected[key] for key in ("bytes","sha256")},str(path)
 return raw,before
def save(path,value):
 raw=value if isinstance(value,bytes) else encoded(value);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:assert stream.write(raw)==len(raw);stream.flush();os.fsync(stream.fileno())
 assert path.read_bytes()==raw
 return pin(raw)
PARENT_INDEX={"bytes":191169,"sha256":"51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e"}
PARENT_TREE="feead35fbd362990a6d4cedbc719b2b27e0a64c6"
PARENT_HANDOFF={"bytes":10656,"sha256":"1f1a17dec1edc89043ff336b0b03a5b2d361208d4d5291bd65f9021d04b347ad"}
def git_blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def git_tree(files):
 root={}
 for name,oid in files.items():
  bits=safe(name).split("/");node=root
  for bit in bits[:-1]:
   if bit not in node:node[bit]={}
   assert isinstance(node[bit],dict);node=node[bit]
  assert bits[-1] not in node;node[bits[-1]]=oid
 def build(node):
  entries=[]
  for name,value in node.items():
   tree=isinstance(value,dict);oid=build(value) if tree else value
   entries.append((name.encode()+(b"/" if tree else b""),(b"40000" if tree else b"100644")+b" "+name.encode()+b"\0"+bytes.fromhex(oid)))
  raw=b"".join(body for key,body in sorted(entries))
  return hashlib.sha1(b"tree "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 return build(root)
def inspect_packet(packet,index_pin=None,expected_tree=None):
 iraw,iphysical=read(packet/"EXECUTION_INPUTS.json",index_pin);index=json.loads(iraw);before={};oids={}
 for row in index["files"]:
  name=safe(row["path"]);assert name not in before;path=packet/name;assert path.resolve(strict=True)==path
  raw,current=read(path,row);assert git_blob(raw)==row["git_oid"];oids[name]=row["git_oid"];before[name]={**pin(raw),"physical":current}
 observed=set()
 for path in packet.rglob("*"):
  assert not path.is_symlink()
  if path.is_file():observed.add(path.relative_to(packet).as_posix())
 assert observed==set(before)|{"EXECUTION_INPUTS.json"}
 oids["EXECUTION_INPUTS.json"]=git_blob(iraw);tree=git_tree(oids)
 if expected_tree is not None:assert tree==expected_tree
 return {"index_bytes":iraw,"index_physical":iphysical,"schema":index["schema"],"files":before,"tree":tree}
def recheck_packet(packet,state):
 for name,row in state["files"].items():assert read(packet/name,row)[1]==row["physical"]
 assert read(packet/"EXECUTION_INPUTS.json")==(state["index_bytes"],state["index_physical"])
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--joint-packet",type=Path);args=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=Path(__file__).resolve().parent;parent=(args.joint_packet if args.joint_packet else packet.parent/"abs_softplus_logsigmoid_joint_v1").resolve(strict=True)
 output=args.output.absolute();assert not output.is_relative_to(packet) and not output.is_relative_to(parent);output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 own=inspect_packet(packet);assert own["schema"]=="heptatorch.silu376.public-execution-inputs.v1"
 dependency=inspect_packet(parent,PARENT_INDEX,PARENT_TREE);assert dependency["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.public-execution-inputs.v1" and len(dependency["files"])+1==885
 parent_handoff=json.loads(read(parent/"evidence/scientific-handoff.json",PARENT_HANDOFF)[0]);parent_qualification=json.loads(read(parent/"evidence/qualification-summary.json",QUALIFICATION_PIN)[0])
 assert parent_handoff["private_sdk_included"] is False and parent_handoff["full_PyTorch_rewrite_complete"] is False and parent_handoff["source33_or_original35_or_default_promoted"] is False
 portable=parent_handoff["portable"]["joint"];checker=portable["reader"];assert {k:checker[k] for k in ("bytes","sha256")}==READER_PIN
 terminals=[]
 def execute(name,arguments,timeout):
  control=output/"controls"/name;control.mkdir(parents=True,exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,arguments)]
  save(control/"request.json",{"argv":argv,"cwd":str(output),"stdin_bytes":0,"timeout_seconds":timeout,"new_native_Torch_compiler_allowed":False})
  stamp=time.monotonic();proc=subprocess.Popen(argv,cwd=output,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  save(control/"started.json",{"pid":proc.pid,"started_ns":time.time_ns()});timed_out=False
  try:stdout,stderr=proc.communicate(timeout=timeout)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(proc.pid,signal.SIGTERM)
   try:stdout,stderr=proc.communicate(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
  save(control/"stdout.bin",stdout);save(control/"stderr.bin",stderr)
  terminal={"name":name,"exit_code":proc.returncode,"timed_out":timed_out,"stdout":pin(stdout),"stderr":pin(stderr),"stdout_EOF":True,"stderr_EOF":True,"process_stopped":True,"seconds":time.monotonic()-stamp}
  save(control/"terminal.json",terminal);terminals.append(terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
  assert proc.returncode==0 and not timed_out and not stderr,(name,terminal)
 execute("joint-restore",[parent/"restore.py","--packet",parent,"--output",output/"joint-restore"],1200)
 execute("restore",[packet/"restore.py","--packet",packet,"--joint-restore",output/"joint-restore","--output",output/"restore"],600)
 execute("histories",[packet/"histories/recheck_histories_v1.py","--restored",output/"restore/restored","--manifest",output/"restore/manifest.json","--runs",packet/"histories/history-plan.json","--offline",packet/"offline.py","--output",output/"histories"],600)
 parent_restored=output/"joint-restore/restored"
 def parent_original(source):
  assert Path(source).is_absolute();return parent_restored/"originals"/source.lstrip("/")
 execute("products",[packet/"offline.py","--sha256",checker["sha256"],parent_original(checker["path"]),"--output",output/"products","--image-sha256",IMAGE_PIN["sha256"],"--identity-manifest",output/"joint-restore/product-identity-manifest.json","--historical-inputs",parent_original(portable["historical_inputs"]["path"])],300)
 def report(name):return json.loads((output/name/"report.json").read_bytes())
 restored_report=report("restore");history=report("histories");products=report("products")
 assert restored_report["status"]=="PASS_COMPLETE_6604_SCIENTIFIC_FILES_AND_10_AUXILIARIES" and (restored_report["files"],restored_report["bytes"],restored_report["auxiliary_files"])==(6604,150304046,10)
 assert restored_report["all_file_bytes_and_modes_verified"] and restored_report["all_current_nine_physical_fields_unchanged"] and restored_report["shared_parent_namespace"]==PARENT_TREE
 assert history["status"]=="PASS_ALL_FROZEN_HISTORY_WIRE_AND_ORIGINAL_COMPARISONS"
 assert (history["run_count"],history["replayed_cases"],history["replayed_sessions"],history["replayed_frames"])==(2,752,752,48960)
 assert history["historical_failures_preserved"] and history["profile_whole_byte_inverses"]==2 and history["controls"]==[] and history["control_checks"]==0
 assert [(r["cases"],r["semantic_passed"],r["frames"],r["acceptance_coverage_claimed"]) for r in history["runs"]]==[(376,0,13480,False),(376,376,35480,True)]
 assert all(r["same_original_observer_plan_reference_comparer"] and r["all_original_comparison_differences_exactly_preserved"] for r in history["runs"])
 assert products["status"]=="PASS_PORTABLE_INDEPENDENT_ABS_SOFTPLUS_JOINT_SOURCE_AND_66_COLD_PRODUCTS"
 assert (products["input_count"],products["cold_inputs"],products["cold_processes"],products["complete_products"])==(266,37,32,66)
 assert products["image"]==IMAGE_PIN and products["functions"]==3847 and len(products["limits"])==14 and products["external_calls"]==32707 and products["headroom"]==61
 assert products["complete_runtime_manifest_31_unit_inverse"] and products["original_input_closure_complete"] and products["all_inputs_nine_physical_fields_unchanged"] and products["historical_identity_separate_from_current"] and products["compiler_native_Torch_executed"] is False
 manifest=json.loads(read(output/"restore/manifest.json",restored_report["manifest"])[0]);rows={r["source"]:r for r in manifest["files"]};assert len(rows)==6604
 restored=output/"restore/restored";aux=output/"restore/auxiliary"
 def original(source,want=None):
  row=rows[source];path=restored/safe(row["path"]);raw,current=read(path,row)
  if want is not None:assert pin(raw)=={k:want[k] for k in ("bytes","sha256")}
  return path
 handoff=json.loads(read(aux/"metadata/handoff.json",HANDOFF_PIN)[0])
 assert handoff["status"]=="FROZEN_SILU_F32_OUT_OF_PLACE376_AND_EIGHT_EXPORTS_QUALIFIED" and handoff["operator_SDK_excluded"] and handoff["no_default_source33_original35_promotion"]
 assert handoff["qualified_total"]=={"cases":376,"compared_fields":183176,"frames":35480,"sessions":376}
 assert handoff["population_boundary"]["call_modes"]==["default","explicit_false"] and handoff["population_boundary"]["inplace_true_qualified"] is False and handoff["population_boundary"]["other_dtypes_qualified"] is False
 assert handoff["reference"]["returns"]==360 and handoff["reference"]["raises"]==16 and handoff["reference"]["recaptured"] is False
 assert handoff["expected_reference_context"]=={"default_dtype":"torch.float32","deterministic_algorithms":False,"fill_uninitialized_memory":True,"grad_enabled":True,"num_threads":1}
 for want in handoff["frozen_files"].values():original(want["path"],want)
 for want in handoff["native_products"].values():
  own_product=original(want["path"],want);assert own_product.read_bytes()==read(parent_original(want["path"]),want)[0]
 assert handoff["native_change"]["all_native_bytes_unchanged"] and handoff["native_change"]["image_sha256"]==IMAGE_PIN["sha256"] and handoff["native_change"]["changed_functions"]==handoff["native_change"]["new_functions"]==handoff["native_change"]["whole_function_moves"]==0
 final_want=handoff["frontend"]["profile"];profile=json.loads(original(final_want["path"],final_want).read_bytes())
 base_source="/var/tmp/HeptaTorch-silu-f32-v1/frozen-v1/baseline-profile.json";baseline=json.loads(original(base_source,{"bytes":3012,"sha256":"281d491f0e47ca797aefcd4eba87ec2c15554804ca6d5c5312a50d06cab08bf9"}).read_bytes())
 assert baseline["modules"]==parent_qualification["modules"] and profile["modules"]==handoff["frontend"]["modules"] and len(profile["modules"])==12
 assert baseline["products"]==profile["products"]==handoff["native_products"]
 appended={};unchanged=[]
 for name,want in profile["modules"].items():
  before=original(baseline["bindings"]+"/"+name,baseline["modules"][name]).read_bytes();after=original(profile["bindings"]+"/"+name,want).read_bytes()
  if name in handoff["frontend"]["append"]:
   suffix=handoff["frontend"]["append"][name].encode();assert after==before+suffix and after[:-len(suffix)]==before;appended[name]=len(suffix)
  else:assert after==before;unchanged.append(name)
 assert appended=={"_functional.py":269,"nn.py":392} and len(unchanged)==10
 exports=handoff["exports_smoke"];export_report=json.loads(original(exports["path"],exports).read_bytes())
 assert export_report["status"]=="PASS_EIGHT_NN_STAR_EXPORT_IDENTITIES_AND_INSTANTIATION" and export_report["Torch_executed"] is False and export_report["native_executed"] is False and export_report["frozen376_policy_changed"] is False
 assert [r["name"] for r in export_report["cases"]]==["L1Loss","Softsign","Tanhshrink","Hardshrink","Softshrink","Softplus","LogSigmoid","SiLU"]
 assert all(all(value is True for key,value in r.items() if key!="name") for r in export_report["cases"])
 before_source,bph=read(packet/"histories/derivation/before.py",{"bytes":11985,"sha256":"0c2a17d7846347d29187bdfd288d7ae93adcf245903e11912242d3ffffc6d3cf"})
 after_source,aph=read(packet/"histories/recheck_histories_v1.py",{"bytes":11975,"sha256":"7f4f58a59c9725d37977ca8c7f84f5fa4b62b0a91eafa3ed80b30905c4cc9caf"})
 assert before_source.count(b"Recheck complete saved Shrink histories")==1 and before_source.count(b"heptatorch.shrink-f32.")==4
 assert before_source.replace(b"Recheck complete saved Shrink histories",b"Recheck complete saved SiLU histories").replace(b"heptatorch.shrink-f32.",b"heptatorch.silu-f32.")==after_source
 old_plan=original(handoff["saved_history_plan"]["path"],handoff["saved_history_plan"]).read_bytes();new_plan=read(packet/"histories/history-plan.json",{"bytes":14859,"sha256":"5ebcdebb0c8218edf03d53e2d813fff67f2aa3e2b5c2900849a97bccedd8ea29"})[0]
 old=json.loads(old_plan);new=json.loads(new_plan);assert new.pop("controls")==[]
 for r in new["runs"]:
  assert r.pop("prequalification_invalid_observer") is False
  assert r.pop("acceptance_coverage_claimed")== (r["name"]=="silu-native-op65548-frontend")
 assert new==old and (json.dumps(old,indent=2,allow_nan=False)+"\n").encode()==old_plan
 observed=json.loads(read(output/"restore/restoration-current-identities.json",restored_report["current_identities"])[0])
 for row in observed["files"]:assert read(restored/safe(row["path"]),row)[1]==row["physical"]
 for row in observed["auxiliary"]:assert read(aux/safe(row["path"]),row)[1]==row["physical"]
 for row in observed["shared_parent_atoms"].values():assert read(Path(row["path"]),row)[1]==row["physical"]
 recheck_packet(packet,own);recheck_packet(parent,dependency)
 save(output/"packet-inputs-before-after.json",{"own":own["files"],"joint":dependency["files"],"all_bytes_and_nine_physical_fields_unchanged":True})
 result={"schema":"heptatorch.silu376.complete-public-entry.v1","status":"PASS_SILU376_COMPLETE_ORIGINALS_SAVED_HISTORIES_AND_UNCHANGED_NATIVE_PRODUCTS","scientific_files":6604,"scientific_bytes":150304046,"auxiliary_files":10,"qualified_cases":376,"compared_fields":183176,"qualified_native_sessions":376,"qualified_native_frames":35480,"reference_returns":360,"reference_raises":16,"historical_runs":2,"historical_instances_not_new_coverage":752,"historical_frames":48960,"failed_baseline_cases_preserved":376,"separate_saved_export_smoke_observations":8,"shared_parent_namespace":PARENT_TREE,"shared_parent_is_not_new_coverage":True,"shared_atoms":restored_report["shared_atoms"],"local_atoms":restored_report["local_atoms"],"native_product_input_closure":266,"complete_native_products":66,"units":31,"cold_processes":32,"limits_unchanged":14,"native_image":IMAGE_PIN,"native_bytes_unchanged":True,"frontend_append_bytes":appended,"unchanged_frontend_modules":10,"all_original_observers_plans_comparers_references_and_failure_differences_preserved":True,"inplace_true_qualified":False,"other_dtypes_qualified":False,"all_current_bytes_and_nine_physical_fields_unchanged":True,"historical_physical_identities_separate_from_current":True,"new_native_Torch_compiler_execution":False,"full_PyTorch_rewrite_complete":False,"all17_full_contract_gates_remain_open":True,"source33_original35_default_promoted":False,"private_operator_SDK_excluded":True,"packet_namespace_tree":own["tree"],"packet_files_verified":len(own["files"])+1,"shared_packet_files_verified":885,"restore_report":pin((output/"restore/report.json").read_bytes()),"history_report":pin((output/"histories/report.json").read_bytes()),"product_report":pin((output/"products/report.json").read_bytes()),"terminals":terminals,"seconds":time.monotonic()-started}
 save(output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
