"""Incremental3838 full source/capacity verification after complete actual3837 J."""
from pathlib import Path
import copy,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12576479,sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")
PREVIOUS=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
PARENT=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")
PROJECTED=dict(bytes=11435500,sha256="d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee")
ORIGINAL_PROJECTION=dict(bytes=11428116,sha256="91559e7eebfa014951a5babdb5d6e796a2896d26eb4cd766e8f40c800e2b5904")
PROJECTION_LOCK=dict(bytes=2889,sha256="8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
SOURCE_CONTROLLER=dict(bytes=8432,sha256="ed1e46df1214cdc6ae0c855f3180ba8b085b32c0ccd61751e799fe6b4055ffa8")
PROJECTION_PREPARER=dict(bytes=11429,sha256="f332bbc25748217a0f164f6e5edc717edba9a745c35cef410a913363d6b54f86")
SUPERVISOR=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
HISTORICAL_SOURCE_PROOF=dict(bytes=1970697,sha256="4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b")
LOCKS={
 "parent":("source-lock.json",36,dict(bytes=6642,sha256="85669a995eb81f688ee532f1d162ae4d097ed92978286a71a53db399d60c95bd")),
 "joint":("stage-lock.json",34,dict(bytes=5904,sha256="12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea")),
 "incoming":("source-lock.json",12,dict(bytes=1757,sha256="4cdcbf94bbe775cc11ec01536878cb80841bb40626dc4ba412d1990fe4dd3da1")),
 "verifier":("source-lock.json",16,dict(bytes=2952,sha256="1b14e12a02b89ec1157b99ea7b67840531a88454e3eb546c6739ff6f840a5be7"))}
ROOT_NAMES=("source_root","source_package","basis","build_root","previous_source_root","previous_build_root","previous_source_package","previous_admission_package","previous_admission_report","source_request","source_control","projection_package","preflight","projection_preparer","projection_preparer_basis","original_projection_package","original_parent_projection","original_status_source","canonical")
REPORT_NAMES=("source_proof","source_request","source_terminal","projection_adaptation","projection_supervisor_request","preflight","supervised_preflight","previous_admission","paired","native_request","native_terminal")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
PARTITION_LIMITS={k:v for k,v in LIMITS.items()if k!="image_bytes"}
PARTITION_LIMITS["link_bytes"]=8388608
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
ORIGINAL_NEGATIVE=["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"]
ADAPTER_NEGATIVE=["remove-original-reachable-body","omit-required-retained-root","reuse-original-projection-with-missing800","alter-complete-added-body","alter-complete-inverse-added-body","reinsert-unrequested-unreachable-body"]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def receipt(t,seconds):
 need(t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0 and t["timeout_seconds"]==seconds and not any(t.get(k)for k in BAD),"entire original supervised terminal")
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def encode_original(v):return (json.dumps(v,indent=2,allow_nan=False)+"\n").encode()
def whole_inverse(before,after,d):
 need(pin(before)==d["original"]and pin(after)==d["derived"],"whole inverse input identities");value=before
 for e in d["changes"]:
  a,b=e["before"].encode(),e["after"].encode();need(value.count(a)==e["count"],"unique complete forward edit");value=value.replace(a,b)
 need(value==after,"whole forward result")
 for e in reversed(d["changes"]):
  a,b=e["before"].encode(),e["after"].encode();need(value.count(b)==e["count"],"unique complete inverse edit");value=value.replace(b,a)
 need(value==before,"whole original recovered")
def context(binding,source_root,build_root,basis,source_package):
 need(set(binding)=={"schema","roots","reports"}and binding["schema"]=="heptatorch.joint3838.explicit-current-physical-inputs.v1","closed explicit current context")
 need(set(binding["roots"])==set(ROOT_NAMES)and set(binding["reports"])==set(REPORT_NAMES),"all named physical roots and original report identities")
 roots={k:Path(v)for k,v in binding["roots"].items()}
 need(all(p.is_absolute()and ".."not in p.parts for p in roots.values()),"absolute bounded explicit roots")
 for k,p in [("source_root",source_root),("build_root",build_root),("basis",basis),("source_package",source_package)]:need(roots[k].resolve(strict=True)==p.resolve(strict=True),"actual caller/context join "+k)
 for p in binding["reports"].values():need(set(p)=={"bytes","sha256"}and type(p["bytes"])is int and p["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",p["sha256"]),"complete declared raw report identity")
 return roots
# validate_preflight is inserted verbatim from the original reader with only
# the exact3838/3632/3634 census and31568 relocation values changed.
def validate_preflight(p,outer,*,expected_preflight):
 need(p['schema']=='heptatorch.original800.retain-projection-preflight.v1'and p['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY','actual original complete capacity preflight')
 need(p['source']==SOURCE and p['original_projection']==ORIGINAL_PROJECTION and p['projected']==PROJECTED and p['source_lock']==PROJECTION_LOCK and p['functions']==3634,'whole projected source and adapter identities')
 need(p['original_negative_controls']==ORIGINAL_NEGATIVE and p['adapter_negative_controls']==ADAPTER_NEGATIVE,'all five original and six adapter refusals')
 need(p['complete_two_layer_inverse']and p['all_original800_in_actual_partition']and p['additional_roots']==['conv_no_grad_forward','conv_term_forward']and p['added_functions']==['conv_term_forward','conv_no_grad_forward'],'complete original800 retention and both inverses')
 cap=p['partition_capacity'];need(cap['status']=='PASS_SOURCE_ONLY'and cap['units']==len(p['units'])==31 and cap['external_call_sites']==31568 and cap['global_patch_capacity']==32768,'original31 units and32768 global call capacity')
 need(cap['external_call_sites']<=cap['global_patch_capacity']and cap['conservative_instruction_ceiling']==7000 and max(x['instructions']for x in cap['source_units'])<=7000,'original global and per-unit capacities')
 need(cap['all_complete_function_bodies_unchanged']and cap['all_original_unit_limits_preserved']and cap['original_unit_limits']==PARTITION_LIMITS and cap['complete_original_partition_source_inverse']and cap['partition_derivation']['complete_original_file_inverse'],'complete original partition and limits')
 need(p['unchanged_required_image_capacity_bytes']==16777216 and p['pure_source_audit']==dict(process_attempts=0,Torch_import_attempts=0),'original image boundary and source audit')
 need(not any(p[k]for k in ('compiler_executed','linker_executed','native_executed','Torch_executed','original35_qualified','original_F64_1124_1175_qualified','whole_pytorch_rewrite_complete')),'source-only scope')
 run=p['original_partition_execution'];need(run['exit_code']==0 and run['stderr']==pin(b'')and run['mode']=='complete_original_main_in_same_checked_process','actual entire partition execution')
 for name,want,count in [('full3836',SOURCE,3838),('original3630',ORIGINAL_PROJECTION,3632),('retained800',PROJECTED,3634)]:
  x=p['whole_source_checks'][name];need(x['source']==want and x['functions']==count and x['complete_original_parser_and_all_function_checks']and x['complete_call_DAG']and x['highest_ssa_slot']<=2047,'whole original source checks '+name)
 need(outer['schema']=='heptatorch.original800.supervised-retain-projection.v1'and outer['status']=='PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY'and outer['inner_report']==expected_preflight and outer['source_lock']==PROJECTION_LOCK and outer['original_phase_seconds']==1200,'original complete source supervisor')
 receipt(outer['terminal'],1200)
def validate_source_request(request,source_root):
 need(type(request)is dict and set(request)=={"argv","cwd","timeout_seconds","original_supervisor"},"exact four-key actually executed source request")
 need(type(request["timeout_seconds"])is int and request["timeout_seconds"]==1200 and request["original_supervisor"]==SUPERVISOR,"entire original source supervisor and1200 budget")
 argv=request["argv"];names=["--parent","--parent-source-package","--joint-package","--incoming-package","--verifier-package","--parent-admission-original","--output"]
 need(type(argv)is list and len(argv)==19 and all(type(v)is str and v for v in argv),"entire19 source arguments")
 need(argv[1:4]==["-I","-S","-B"]and argv[5::2]==names,"unchanged original interpreter flags and seven source flags in order")
 need(all(Path(argv[i]).is_absolute()and ".."not in Path(argv[i]).parts for i in [0,4,*range(6,19,2)]),"bounded absolute interpreter/controller/input/output paths")
 need(source_root.is_absolute()and ".."not in source_root.parts and argv[-1]==str(source_root),"same actual source output")
 need(type(request["cwd"])is str and Path(request["cwd"]).is_absolute()and ".."not in Path(request["cwd"]).parts and Path(request["cwd"])==source_root.parent,"same actual source controller working directory")
 return argv
def admit(source_root,source_package,projection_package,preflight,basis,canonical,read,*,binding,previous,math):
 roots=context(binding,source_root,roots_build:=Path(binding["roots"]["build_root"]),basis,source_package);pins=binding["reports"];ledger={}
 def R(path,want=None,mode=0o644,physical=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,"whole ordinary fixed-mode input "+str(path));b=read(path)
  need(type(b)is bytes and ident(s)==ident(path.lstat())and len(b)==s.st_size,"complete stable callback read")
  if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole input identity "+str(path))
  if physical is not None:need(ident(s)==physical,"same explicitly recorded physical input "+str(path))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,"whole physical input unchanged")
  ledger[key]=row;return b
 def closed(root,key):
  lockname,count,want=LOCKS[key];lock=json.loads(R(root/lockname,want));names={r["path"]for r in lock["files"]}|{lockname}
  need(len(names)==count and len(lock["files"])==count-1 and not any(p.is_symlink()for p in root.rglob("*"))and{p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==names,"complete original closed package "+key)
  for row in lock["files"]:R(root/row["path"],row,row.get("mode",0o644))
  return {root/n for n in names}
 def module(path,name,want=None):
  R(path,want);return load(path,name)
 need(previous["source"]==PREVIOUS and previous["units"]==31 and previous["products_per_side"]==66 and previous["processes"]==64 and previous["original_limits"]==LIMITS and previous["all_inputs_whole_bytes_and_identity_rechecked"],"complete actual parent J required")
 request=json.loads(R(roots["source_request"],pins["source_request"]));argv=validate_source_request(request,source_root)
 args={k:Path(v)for k,v in zip(argv[5::2],argv[6::2],strict=True)};parent_package=args["--parent-source-package"];joint_package=args["--joint-package"];incoming=args["--incoming-package"];verifier=args["--verifier-package"]
 need(args["--output"]==source_root and incoming==source_package,"same actual current source root and component")
 controller=Path(argv[4]);R(controller,SOURCE_CONTROLLER)
 expected_inputs={controller,args["--parent"],args["--parent-admission-original"],source_root/"joint3837/aggregate.hepta",source_root/"joint3837/graft-report.json",source_root/"joint3838/aggregate.hepta",source_root/"joint3838/graft-report.json"}
 for key,root in[("parent",parent_package),("joint",joint_package),("incoming",incoming),("verifier",verifier)]:expected_inputs|=closed(root,key)
 R(joint_package/"basis-process.py",SUPERVISOR)
 terminal=json.loads(R(roots["source_control"]/"runner.json",pins["source_terminal"]));receipt(terminal,1200);need(terminal["argv"]==argv,"entire actual source argv")
 for channel in("stdout","stderr"):R(roots["source_control"]/("runner."+channel),dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]))
 proof_raw=R(source_root/"source-report.json",pins["source_proof"]);proof=json.loads(proof_raw)
 need(set(proof["inputs"])=={str(p.resolve())for p in expected_inputs},"exact36+34+12+16 source population and seven direct inputs")
 for path,row in proof["inputs"].items():R(Path(path),row,row["mode"],row["physical"])
 original=R(args["--parent"],PARENT);before=R(source_root/"joint3837/aggregate.hepta",PREVIOUS);candidate=R(source_root/"joint3838/aggregate.hepta",SOURCE)
 need(before==R(roots["previous_source_root"]/"grafted/aggregate.hepta",PREVIOUS),"whole current3837 source clone equals actually admitted parent")
 historical=json.loads(R(args["--parent-admission-original"],HISTORICAL_SOURCE_PROOF))
 source_check=module(verifier/"source_check.py","joint3838_original16_source_checker");source_controls=source_check.validate()
 G,frozen,D,C,S=math;need(frozen==historical["frozen_source_functions"]==previous["frozen_source_functions"],"all eight complete original verifier functions")
 need(D.LIMITS==PARTITION_LIMITS,"complete original parser limits distinct from native image/linker limits")
 checks=[previous["original_parent_admission"]["source_checks"],previous["source_checks"],G.checked_math(candidate,D,C,S)]
 need(checks==[dict(functions=f,calls=c,highest_ssa_slot=1504,complete_original_parser_and_all_function_checks=True,complete_call_DAG=True)for f,c in[(3836,42822),(3837,42849),(3838,42858)]],"actual full source parser/SSA/ABI/DAG all three parents")
 focus_checker=module(incoming/"source_check.py","joint3838_full_counter_source_checker");focus=focus_checker.check();component=focus_checker.package()
 need(focus["census"]["cases"]==977 and focus["metadata_domain"]["cases"]==2280 and len(focus["negative_controls"])==9 and len(focus["creation_counter_writer_models"])==8,"complete new counter source and refusal partitions")
 graft=module(incoming/"graft.py","joint3838_complete_graft_pure_functions");before_defs=graft.functions(before,3837);after_defs=graft.functions(candidate,3838)
 old,new,helper=(component[n]for n in("before-metadata.hepta","metadata.hepta","incoming.hepta"))
 need(before_defs[graft.TARGET]==old and graft.HELPER not in before_defs and before.count(old)==1 and before.replace(old,new,1)+helper==candidate and candidate.endswith(helper)and candidate[:-len(helper)].replace(new,old,1)==before,"entire new graft and previous inverse")
 need(set(after_defs)-set(before_defs)=={graft.HELPER}and all(after_defs[n]==b for n,b in before_defs.items()if n!=graft.TARGET),"exact one complete replacement and one new helper")
 for n,body in json.loads(component["complete-support.json"]).items():need(before_defs[n]==body.encode(),"whole actual original support "+n)
 oldincoming=component["before-incoming.hepta"];need(original.count(oldincoming)==before.count(oldincoming)==candidate.count(oldincoming)==1,"original counter validator whole body unchanged")
 ro,rn,fo,fn=(R(joint_package/n)for n in("reshape/before-to_command.hepta","reshape/to_command.hepta","fill/before-admit.hepta","fill/admit.hepta"))
 need(old==R(joint_package/"fill/f32savedfill3836_metadata.hepta")and original.count(ro)==original.count(fo)==1 and original.replace(ro,rn,1).replace(fo,fn,1)+old==before and before[:-len(old)].replace(rn,ro,1).replace(fn,fo,1)==original,"entire3837/3836 component inverse")
 previous_graft=R(source_root/"joint3837/graft-report.json",proof["previous_graft"]);need(previous_graft==R(roots["previous_source_root"]/"grafted/graft-report.json"),"entire3837 graft report cloned from actual parent")
 graft_raw=R(source_root/"joint3838/graft-report.json",proof["graft"])
 expected_graft=dict(schema="heptatorch.f32_saved_fill.incoming_counter.whole_graft.v1",status="PASS_WHOLE_FUNCTION_GRAFT_ONLY",parent=PREVIOUS,aggregate=SOURCE,functions=3838,unchanged_functions=3836,changed_functions=[graft.TARGET],added_functions=[graft.HELPER],whole_parent_source_inverse=True,additional_call_sites=9,focused_source=focus,all_function_pins=[dict(name=n,**pin(b))for n,b in after_defs.items()],full_SSA_ABI_gate_pending=True,original_projection_and_capacity_gate_pending=True,paired_native_pending=True,fixed84_numeric_qualification=False,native_executed=False,Torch_executed=False)
 need(encode(expected_graft)==graft_raw,"entire original current graft report regenerated")
 actual_source_inputs={p:ledger[p]for p in proof["inputs"]}
 expected_proof=dict(schema="heptatorch.joint3838.primary.full-source.v1",status="PASS_COMPLETE_GRAFT_AND_ORIGINAL_SOURCE_GATES_ONLY",parent=PARENT,previous=PREVIOUS,source=SOURCE,functions=3838,source_checks=checks,original_source_function_pins=frozen,unchanged_previous_functions=3836,whole_component_and_both_parent_inverses=True,old_counter_validator_unchanged=True,focused_source=focus,original_admission_source_controls=source_controls,previous_graft=pin(previous_graft),graft=pin(graft_raw),inputs=actual_source_inputs,all_inputs_rechecked=True,audit=dict(process_attempts=0,Torch_import_attempts=0),physical_parent_admission_pending=True,projection_capacity_pending=True,paired_native_pending=True,original84_qualified=False,original14_qualified=False,original35_qualified=False,native_executed=False,Torch_executed=False)
 need(encode(expected_proof)==proof_raw,"entire original current source report independently regenerated")
 expected_stdout=(json.dumps({k:proof[k]for k in("status","source","functions","source_checks","audit")},sort_keys=True)+"\n").encode()
 need(R(roots["source_control"]/"runner.stdout")==expected_stdout,"whole actual source stdout")
 projection_base=projection_package.parent;adaptation_raw=R(projection_base/"adaptation.json",pins["projection_adaptation"]);adaptation=json.loads(adaptation_raw)
 preparer_basis=R(roots["projection_preparer_basis"],PROJECTION_PREPARER);preparer_actual=R(roots["projection_preparer"])
 proof_before="SOURCE_PROOF=dict(bytes=55041,sha256='3ad05679ca1609686623a476e15068c7b1a057144320c18fdca86dd78f1298eb')"
 proof_after="SOURCE_PROOF=dict(bytes="+str(pin(proof_raw)["bytes"])+",sha256="+repr(pin(proof_raw)["sha256"])+")"
 need(preparer_basis.count(proof_before.encode())==1 and preparer_basis.replace(proof_before.encode(),proof_after.encode(),1)==preparer_actual and preparer_actual.count(proof_after.encode())==1 and preparer_actual.replace(proof_after.encode(),proof_before.encode(),1)==preparer_basis,"entire original preparer with only actual complete SOURCE_PROOF identity bound")
 preparer_inverse=dict(original=pin(preparer_basis),derived=pin(preparer_actual),changes=[dict(before=proof_before,after=proof_after,count=1)],only_changed_field="SOURCE_PROOF")
 original_adapter=roots["original_projection_package"];parent_projection=R(roots["original_parent_projection"],dict(bytes=11416416,sha256="640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e"))
 need(parent_projection.count(ro)==parent_projection.count(fo)==1,"whole fixed parent projection targets");project37=parent_projection.replace(ro,rn,1).replace(fo,fn,1)+old
 need(project37==R(roots["previous_build_root"]/"reachable/original-project/aggregate.hepta"),"entire original parent projection follows same delta")
 project38=project37.replace(old,new,1)+helper;need(pin(project38)==ORIGINAL_PROJECTION and project38[:-len(helper)].replace(new,old,1)==project37,"entire new original projection inverse")
 oldstatus=R(roots["original_status_source"],dict(bytes=10435,sha256="462c57eddb8ce000a967bf36667b4abf1c70fc53f7de868e348b34187bec807f"))
 need(R(projection_base/"basis-old_admit_readonly.py")==oldstatus,"entire preserved original old-admit checker")
 need(adaptation["old_admit_status_source"]==dict(bytes=10435,sha256="802936d372ff71948cbd4effdd17291ca40ff21c7f0322b2a7df32f6bb0151c7")and adaptation["old_admit_status_proof"]==dict(bytes=34346,sha256="c44fe13dd3a96805ff2cdb41e1a11b1aacbfc936f5965a5f87f1062643f8aa40"),"fixed complete original204 checker and proof before executing the checker")
 status_raw=R(projection_base/"old_admit_readonly.py",adaptation["old_admit_status_source"]);whole_inverse(oldstatus,status_raw,json.loads(R(projection_base/"old-admit-inverse.json")))
 status=module(projection_base/"old_admit_readonly.py","joint3838_original204_status_checker");statusproof=status.prove(candidate)
 need(statusproof==json.loads(R(projection_base/"old-admit-status-proof.json",adaptation["old_admit_status_proof"]))and statusproof["proof"]["complete_closure_functions"]==204 and statusproof["proof"]["old_admit_cannot_leave_error_state_before_fallback"]and len(statusproof["negative_controls"])==7,"full204 closure and all seven controls reexecuted")
 oldlock_raw=R(original_adapter/"source-lock.json",dict(bytes=2889,sha256="7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede"));oldlock=json.loads(oldlock_raw)
 adapter_names={r["path"]for r in oldlock["files"]}|{"source-lock.json"};need(len(adapter_names)==14 and len(oldlock["files"])==13,"complete original14 projection population")
 need(not any(p.is_symlink()for p in original_adapter.rglob("*"))and{p.relative_to(original_adapter).as_posix()for p in original_adapter.rglob("*")if p.is_file()}==adapter_names,"whole original14 closed directory")
 original_files={r["path"]:R(original_adapter/r["path"],r)for r in oldlock["files"]};original_files["source-lock.json"]=oldlock_raw
 need(encode_original(oldlock)==oldlock_raw and encode_original(json.loads(original_files["policy.json"]))==original_files["policy.json"],"complete original lock and policy encoding")
 stages=[];last_policy,last_lock=original_files["policy.json"],oldlock_raw
 for src,proj,count,pcount in[(PREVIOUS,dict(bytes=11424246,sha256="52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04"),3837,3631),(SOURCE,ORIGINAL_PROJECTION,3838,3632)]:
  current=json.loads(last_policy);updated=copy.deepcopy(current);updated["source"].update(src);updated["source"]["functions"]=count;updated["original_projection"].update(proj);updated["original_projection"]["functions"]=pcount
  changed=[k for k in current if current[k]!=updated[k]];need(changed==["source","original_projection"],"only original full source/projection fields change")
  edits=[dict(before=json.dumps(current[n],indent=2).replace("\n","\n  "),after=json.dumps(updated[n],indent=2).replace("\n","\n  "),count=1)for n in changed];newpolicy=encode_original(updated);policy_inverse=dict(original=pin(last_policy),derived=pin(newpolicy),changes=edits);whole_inverse(last_policy,newpolicy,policy_inverse)
  previous_lock=json.loads(last_lock);updated_lock=copy.deepcopy(previous_lock);matches=[r for r in updated_lock["files"]if r["path"]=="policy.json"];need(len(matches)==1,"exact original policy row");matches[0].update(pin(newpolicy));newlock=encode_original(updated_lock);inverse_lock=copy.deepcopy(updated_lock)
  for r in inverse_lock["files"]:
   if r["path"]=="policy.json":r.update(pin(last_policy))
  need(encode_original(inverse_lock)==last_lock,"complete lock reverse")
  stages.append(dict(source=src,original_projection=proj,policy_inverse=policy_inverse,lock_inverse=dict(original=pin(last_lock),derived=pin(newlock),only_changed_row="policy.json")));last_policy,last_lock=newpolicy,newlock
 need(pin(last_lock)==PROJECTION_LOCK and R(projection_package/"policy.json")==last_policy and R(projection_package/"source-lock.json")==last_lock,"entire current policy and complete lock")
 need(not any(p.is_symlink()for p in projection_package.rglob("*"))and{p.relative_to(projection_package).as_posix()for p in projection_package.rglob("*")if p.is_file()}==adapter_names,"closed actual14 package")
 for n,b in original_files.items():
  if n not in("policy.json","source-lock.json"):need(R(projection_package/n)==b,"whole unchanged original12 projection source "+n)
 expected_adaptation_inputs=set(proof["inputs"])|{str(p.resolve())for p in[roots["projection_preparer"],source_root/"source-report.json",roots["original_parent_projection"],roots["original_status_source"]]}|{str((q/n).resolve())for q in(original_adapter,projection_package)for n in adapter_names}
 need(set(adaptation["inputs"])==expected_adaptation_inputs,"exact full original/current projection physical dependency union")
 for path,row in adaptation["inputs"].items():R(Path(path),row,row["mode"],row["physical"])
 expected_adaptation=dict(schema="heptatorch.joint3838.primary.projection-policy.v1",status="PASS_COMPLETE_POLICY_SOURCE_AND_COUNTER_INVERSES_ONLY",source=SOURCE,source_proof=pin(proof_raw),original_projection=ORIGINAL_PROJECTION,source_lock=PROJECTION_LOCK,two_complete_policy_and_lock_inverses=stages,unchanged12_files={n:pin(b)for n,b in original_files.items()if n not in("policy.json","source-lock.json")},whole_source_and_projection_delta_inverses=True,old_admit_status_source=pin(status_raw),old_admit_status_proof=pin(R(projection_base/"old-admit-status-proof.json")),all_original_budgets_unchanged=json.loads(last_policy)["budgets"]==json.loads(original_files["policy.json"])["budgets"],inputs={p:ledger[p]for p in adaptation["inputs"]},physical_parent_J_pending=True,capacity_preflight_pending=True,paired_native_pending=True,native_executed=False,Torch_executed=False)
 need(adaptation==expected_adaptation,"entire original current projection adaptation independently regenerated")
 preflight_raw=R(preflight,pins["preflight"]);p=json.loads(preflight_raw);supervised_raw=R(preflight.parent.parent/"report.json",pins["supervised_preflight"]);supervised=json.loads(supervised_raw);validate_preflight(p,supervised,expected_preflight=pin(preflight_raw))
 raw=candidate
 projection_root=preflight.parent/'projection';projected=R(projection_root/'aggregate.hepta',PROJECTED);original_projection=R(projection_root/'original-project/aggregate.hepta',ORIGINAL_PROJECTION)
 projection_report=json.loads(R(projection_root/'report.json',p['projection_report']));R(projection_root/'inverse.json',p['inverse'])
 for name,data in [('full3836',raw),('original3630',original_projection),('retained800',projected)]:
  need(dict(source=pin(data),**G.checked_math(data,D,C,S))==p['whole_source_checks'][name],'complete actual projected grammar '+name)
 partition_root=preflight.parent/'partition';manifest_raw=R(partition_root/'manifest.json',p['actual_partition_manifest']);manifest=json.loads(manifest_raw);partition=json.loads(R(partition_root/'partition.json',p['actual_partition_report']))
 need(R(partition_root/'runtime.hepta')==projected and partition['partition_capacity']==p['partition_capacity']and len(manifest['units'])==31,'actual selected partition source and complete capacity report')
 names=set()
 for item,want in zip(manifest['units'],p['units']):
  need(item['name']==want['name'],'all units in exact order');unit_raw=R(partition_root/item['path'],want['source']);unit=D.parse_source(unit_raw,unit=True)
  for name,body in unit['definitions'].items():C.check_function(name,body)
  slots=S.inspect_source(unit_raw,D,unit=True);highest=max(x['highest_ssa_slot']for x in slots)
  need(dict(name=item['name'],source=pin(unit_raw),highest_ssa_slot=highest,functions=unit['functions'],signatures=len(unit['signatures']),blocks=unit['blocks'],instructions=unit['instructions'])==want and highest<=2047,'whole actual unit source/checks')
  names.update(unit['definitions'])
 canonical_raw=R(canonical,CANONICAL);original800=D.parse_source(canonical_raw)['definitions'];need(len(original800)==800 and set(original800)<=names,'all original800 physically in actual31 units')
 for path,want in p['unchanged_original_inputs'].items():R(Path(path),want)
 need(R(preflight.parent/'partition.stdout',p['original_partition_execution']['stdout'])is not None and R(preflight.parent/'partition.stderr',p['original_partition_execution']['stderr'])==b'','complete original planner streams')
 for path,row in list(ledger.items()):R(Path(path),row,row["mode"],row["physical"])
 return dict(schema="heptatorch.joint3838.complete-source-capacity-physical-readback.v1",status="PASS_FULL_SOURCE_CAPACITY_AND_PHYSICAL_INPUTS_ONLY",source=SOURCE,projected=PROJECTED,source_proof=pin(proof_raw),preflight=pin(preflight_raw),supervised_preflight=pin(supervised_raw),old_admit_status_proof=pin(R(projection_base/"old-admit-status-proof.json")),source_package=LOCKS["incoming"][2],projection_package=PROJECTION_LOCK,complete_source_phase_request=request,portable_binding=binding,whole_component_and_parent_inverses=True,whole_source_checks_reexecuted=True,old_admit_status_proof_reexecuted=True,all_original800_in_actual_partition=True,functions=3838,projected_functions=3634,units=31,external_call_sites=31568,global_call_capacity=32768,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,source_checks=checks[-1],physical_inputs=ledger,all_inputs_unchanged=True,full_current_source_report_recomputed=True,full_current_graft_report_recomputed=True,full_current_projection_adaptation_recomputed=True,projection_preparer_whole_inverse=preparer_inverse,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)

# Standalone admission is the preserved original run_admission.py.
