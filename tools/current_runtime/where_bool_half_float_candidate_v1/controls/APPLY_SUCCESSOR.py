#!/usr/bin/env python3
"""Apply both fixed where promotion increments and reverse all64 exact source units."""
import argparse,ast,copy,hashlib,importlib.util,json,os,platform,resource,signal,time
from pathlib import Path
PACKAGE=Path(__file__).resolve().parent.parent
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
OLD_LINE=b'  w_exact:bool = compare.eq(w_result,w_target)\n  branch w_exact choose(w_s,w_left,w_right,w_left_dtype,w_target) rejected()\n'
NEW_LINE=b'  w_exact:bool = compare.eq(w_result,w_target)\n  w_float:u64 = const() {"value":0}\n  w_narrow:bool = compare.eq(w_result,w_float)\n  w_supported:bool = bool.or(w_exact,w_narrow)\n  branch w_supported choose(w_s,w_left,w_right,w_left_dtype,w_result) rejected()\n'
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def checked(p,n,h):
 b=p.read_bytes();assert pin(b)=={"bytes":n,"sha256":h},str(p);return b
def main():
 p=argparse.ArgumentParser();p.add_argument("--baseline-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 p.add_argument("--builder",type=Path,default=PACKAGE/"controls/ORIGINAL_BUILDER.py");p.add_argument("--before-function",type=Path,default=PACKAGE/"original-before/u1524_rankn_where_promoted_dtype.hepta");p.add_argument("--after-function",type=Path,default=PACKAGE/"after/u1524_rankn_where_promoted_dtype.hepta")
 a=p.parse_args();started=time.monotonic();cpu=time.process_time();signal.alarm(120);resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);os.nice(19-os.nice(0))
 raw=checked(a.builder,18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c");ast.parse(raw)
 sp=importlib.util.spec_from_file_location("fixed_original_builder",a.builder);B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B);assert B.LIMITS==LIMITS
 manifest=json.loads(checked(a.baseline_root/"manifest.json",12332,"5e3b53767bbf90dcfd50fd4fbe008516a0e8a9f381309f0b14e07d49dc17bfd1"))
 before=checked(a.before_function,3834,"e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3")
 after=checked(a.after_function,4975,"ab109d24881e438fe74dd0dd01b55fc02b48bc4d4272b4f547a956fc20d442c4")
 assert before.count(OLD_LINE)==1
 previous=before.replace(OLD_LINE,NEW_LINE);assert pin(previous)=={"bytes":3968,"sha256":"46ceb057549c572e20d7ba4381ad9eb1e19a14d29d5ee4a4ef0286756e92253e"}
 changes=[{"before":"integer_pair(s,left,right,left_dtype,left_f32,right_f32,left_i64,right_i64)","after":"integer_pair(s,left,right,left_dtype,right_dtype,left_f32,right_f32,left_i64,right_i64)"},{"before":"block integer_pair(i_s:mutbuf,i_left:u64,i_right:u64,i_left_dtype:u64,i_left_f32:bool,i_right_f32:bool,i_left_i64:bool,i_right_i64:bool)","after":"block integer_pair(i_s:mutbuf,i_left:u64,i_right:u64,i_left_dtype:u64,i_right_dtype:u64,i_left_f32:bool,i_right_f32:bool,i_left_i64:bool,i_right_i64:bool)"},{"before":"  branch i_pair choose(i_s,i_left,i_right,i_left_dtype,i_target) rejected()\nblock choose","after":"  branch i_pair choose(i_s,i_left,i_right,i_left_dtype,i_target) low_pair(i_s,i_left,i_right,i_left_dtype,i_right_dtype,i_left_f32,i_right_f32)\nblock low_pair(low_s:mutbuf,low_left:u64,low_right:u64,low_left_dtype:u64,low_right_dtype:u64,low_left_f32:bool,low_right_f32:bool)\n  low_other_dtype:u64 = select(low_left_f32,low_right_dtype,low_left_dtype)\n  low_bool:u64 = const() {\"value\":1}\n  low_half:u64 = const() {\"value\":5}\n  low_is_bool:bool = compare.eq(low_other_dtype,low_bool)\n  low_is_half:bool = compare.eq(low_other_dtype,low_half)\n  low_kind:bool = bool.or(low_is_bool,low_is_half)\n  low_float:bool = bool.or(low_left_f32,low_right_f32)\n  low_supported:bool = bool.and(low_kind,low_float)\n  branch low_supported low_result(low_s,low_left,low_right,low_left_dtype) rejected()\nblock low_result(result_s:mutbuf,result_left:u64,result_right:u64,result_left_dtype:u64)\n  result_dtype:u64 = call(result_s,result_left,result_right) {\"function\":\"half_mul_result_dtype\"}\n  jump choose(result_s,result_left,result_right,result_left_dtype,result_dtype)\nblock choose"}]
 derived=previous
 for e in changes:
  x,y=e["before"].encode(),e["after"].encode();assert derived.count(x)==1;derived=derived.replace(x,y)
 assert derived==after
 for e in reversed(changes):
  x,y=e["before"].encode(),e["after"].encode();assert derived.count(y)==1;derived=derived.replace(y,x)
 assert derived==previous and derived.replace(NEW_LINE,OLD_LINE)==before
 def bind(path,expected=None):return B.read_file(path,expected)
 runtime,units,oldsummary=B.check_sources(manifest,a.baseline_root,bind)
 assert pin(runtime)=={"bytes":15674964,"sha256":"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"} and len(units)==64 and runtime.count(before)==1
 new=runtime.replace(before,after);assert new.replace(after,before)==runtime and pin(new)=={"bytes":15676105,"sha256":"71017be66341a04c09e3bd58ac9f0c876792432b964eb1bb979990c504bf93bf"}
 a.output.mkdir(mode=0o700)
 def write(rel,b):
  target=B.relative(a.output,rel);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as f:f.write(b)
 nm=copy.deepcopy(manifest);nm["name"]+="__where_bool_half_float_v1";nm["runtime"]["sha256"]=pin(new)["sha256"];nm["runtime"]["instructions"]+=12;nm["runtime"]["blocks"]+=2
 write(nm["runtime"]["path"],new);changed=[]
 for entry,body,parsed in units:
  if entry["name"]=="scan3920v1_12":
   assert pin(body)=={"bytes":527641,"sha256":"0e17b8bf33b399dfd6f6f6b747aaaba87c8c971d9cc570756fd84821bb116536"} and body.count(before)==1
   replacement=body.replace(before,after);assert replacement.replace(after,before)==body and pin(replacement)=={"bytes":528782,"sha256":"73f6747657565a86dd69e23e1e456864074203ef94126d2325ad4ed7bdbb53ec"}
   next(x for x in nm["units"] if x["name"]==entry["name"])["sha256"]=pin(replacement)["sha256"];changed.append(entry["name"])
  else:replacement=body
  write(entry["path"],replacement)
 assert changed==["scan3920v1_12"] and "expected_native_sha256" not in nm and not any("expected_object_sha256" in x for x in nm["units"])
 write("manifest.json",enc(nm));rr,ru,newsummary=B.check_sources(nm,a.output,bind);assert rr==new and len(ru)==64
 for key in ("functions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):assert oldsummary[key]==newsummary[key],key
 assert newsummary["instructions"]==oldsummary["instructions"]+12 and newsummary["blocks"]==oldsummary["blocks"]+2
 records=[]
 for (entry,ob,op),(entry2,nb,np) in zip(units,ru):
  assert entry["name"]==entry2["name"]
  for key in ("imports","signatures","exports","calls","functions"):assert op[key]==np[key],(entry["name"],key)
  diffs=[n for n in op["definitions"] if op["definitions"][n]!=np["definitions"][n]]
  assert diffs==(["u1524_rankn_where_promoted_dtype"] if ob!=nb else [])
  assert np["instructions"]==op["instructions"]+(12 if diffs else 0) and np["blocks"]==op["blocks"]+(2 if diffs else 0)
  records.append({"name":entry["name"],"before":pin(ob),"after":pin(nb),"instruction_before":op["instructions"],"instruction_after":np["instructions"],"blocks_before":op["blocks"],"blocks_after":np["blocks"],"changed_definitions":diffs,"full_ABI_calls_exports_equal":True})
 report={"schema":"heptatorch.where-bool-half-float.complete64-source-application.v1","status":"PASS_FIXED_SOURCE_APPLICATION_AND_FULL64_ORIGINAL_BUILDER","before":oldsummary,"after":newsummary,"runtime_before":pin(runtime),"runtime_after":pin(new),"manifest_after":pin(enc(nm)),"units":records,"unchanged_functions":4482,"unchanged_units":63,"exact_full_function_unit_runtime_inverse":True,"all14_original_limits":LIMITS,"native_compiler_or_linker_executed":False,"native_qualification":False,"full_SOURCE_admission":False,"Core_grant":False,"production_default_or_registry_changed":False,"cgroup_qualification":False,"hard_resource_enforcement_claimed":False,"platform":platform.platform(),"wall_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"limits_readback":{"AS":resource.getrlimit(resource.RLIMIT_AS),"CPU":resource.getrlimit(resource.RLIMIT_CPU),"nice":os.nice(0)},"program":pin(Path(__file__).read_bytes())}
 assert report["wall_seconds"]<=120 and report["cpu_seconds"]<=90
 write("APPLICATION_REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report)),"runtime":pin(new),"manifest":pin(enc(nm))}),flush=True)
if __name__=="__main__":main()
