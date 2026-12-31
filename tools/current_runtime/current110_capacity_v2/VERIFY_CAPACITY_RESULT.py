#!/usr/bin/env python3
"""Read-only aggregate of genuine candidate cold65/machine64 CI results."""
import argparse,hashlib,json,os,stat,sys,zlib
from pathlib import Path
BASE_NATIVE={"bytes":16756736,"sha256":"8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"}
NEW_PROFILE={"bytes":21730,"sha256":"40d0d5457f756fedeae1348da60aaf5a3ad358efbe83f51657c5e11eef5a743e"}
NEW_INDEX={"bytes":24070,"sha256":"964bb10c77d6c30b1b391fd673ed21b06e613b25c8ba284ac9af0764fe2abe94"}
NEW_COUNTS={"functions":4470,"blocks":44443,"instructions":210257,"units_planned":64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BUILD_POLICY={"authority":"external-systemd-driver","memory_max_bytes":4294967296,"timeout_seconds":600,"nice":0,"cpu_quota":None}
WATCH={}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(v):
 r={}
 for k,x in v:need(k not in r,"unique JSON key");r[k]=x
 return r
def parse(b):
 def reject(x):raise ValueError("nonfinite JSON")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=reject)
def clean(x):
 p=Path(os.path.abspath(x));need(not any(v.is_symlink()for v in(p,*p.parents)),"ordinary absolute path");return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,expected=None):
 p=clean(path);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and 0<=a.st_size<=33554432,"bounded complete regular input")
  parts=[];n=0
  while n<=a.st_size:
   b=os.read(fd,min(65536,a.st_size-n+1))
   if not b:break
   parts.append(b);n+=len(b)
  raw=b"".join(parts);z=os.fstat(fd)
  need(n==a.st_size and version(a)==version(z)==version(p.lstat()),"stable full input")
 finally:os.close(fd)
 need(expected is None or pin(raw)==ident(expected),"whole fixed input")
 row={"path":str(p),**pin(raw)};v=version(a)
 need(WATCH.setdefault(str(p),(row,v))==(row,v),"single input version");return raw
def row_read(row):return read(row["path"],row)
def metadata(path,expected=None):
 b=read(path,expected);return parse(b),{"path":str(clean(path)),**pin(b)}
def packed(row):
 b=row_read(row["compressed"]);e=row["decoded"]
 need(type(e["bytes"])is int and 0<e["bytes"]<=16777216,"bounded whole proof")
 d=zlib.decompressobj();raw=d.decompress(b,e["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==e,"single exact zlib proof")
 return parse(raw)
def no_execute(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise AssertionError("final readback cannot launch children/network")
def machine(r,native):
 need(r["schema"]=="heptatorch.current110.ci-machine64.v1"
      and r["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and r["error"]is None
      and r["units_decoded"]==64 and r["original_limits"]==LIMITS,"complete actual machine64")
 for k in("all110_files_fully_read","all65_products_fully_read","all64_call_matrices_recomputed",
          "all64_machine_frames_decoded","whole_stack_longest_path_recomputed","all14_limits_unchanged",
          "original65_process_records_fully_verified","original65_child_argv_cwd_env_runtime_observed","all_inputs_unchanged"):
  need(r[k]is True,"complete actual machine fact: "+k)
 for k in("full_SOURCE_admission","numerical_qualification","cgroup_qualification"):need(r[k]is None,"no qualification transfer")
 for k in("native_execution","torch_execution","compiler_execution","linker_execution","runtime_qualified",
          "full_pytorch_rewrite_complete","historical_H_job_completion_claimed"):need(r[k]is False,"diagnostic scope")
 need(ident(r["native"])==native and pin(row_read(r["native"]))==native and native["bytes"]<=LIMITS["image_bytes"],"entire actual image")
 q=packed(r["complete_machine_proof"])
 need(q["original_limits"]==LIMITS and len(q["units"])==64 and q["native"]==r["native"]
      and q["source_index"]==r["source_index"]and q["original_build"]==r["original65"]
      and q["all64_call_matrices_recomputed"]is True and q["all64_machine_frames_decoded"]is True,"entire proof linkage")
 need({k:v for k,v in q["complete_stack"].items()if k!="per_function_path_bytes"}==r["stack"],"complete stack linkage")
 need(r["stack"]["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and r["stack"]["required_stack_bytes"]<=LIMITS["stack_bytes"],"original stack bounds")
 return q

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled Python")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("ci-root","prepared","semantic-report","native-report","machine-report","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();root=clean(a.prepared);out=clean(a.output);ci_root=clean(a.ci_root)
 need(root==ci_root/"capacity-prepare/result"and clean(a.semantic_report)==ci_root/"capacity-semantics/result/RUNNER_REPORT.json"
      and clean(a.native_report)==ci_root/"capacity-native/result/REPORT.json"
      and clean(a.machine_report)==ci_root/"capacity-machine/result/REPORT.json","fixed same-run CI stage layout")
 need(not out.exists(),"fresh final evidence")
 for x in(root,clean(a.semantic_report).parent,clean(a.native_report).parent,clean(a.machine_report).parent):
  need(out!=x and x not in out.parents and out not in x.parents,"disjoint final evidence")
 sys.addaudithook(no_execute)
 P,pr=metadata(root/"REPORT.json");package=root/"package"
 need(P["status"]=="PASS_PRIVATE110_PREPARATION_AND_BASELINE64_READBACK_ONLY"
      and P["candidate_package"]==str(package)and P["candidate_cold_report"]is None
      and P["candidate_machine_report"]is None and P["native_execution"]is False,"genuine preparation only")
 profile,pf=metadata(package/"PROFILE.json",NEW_PROFILE);index,ix=metadata(root/"relations/SOURCE_CANDIDATE_INDEX.json",NEW_INDEX)
 need(profile["source_origin_index"]==NEW_INDEX and profile["source_counts"]==NEW_COUNTS
      and profile["original14_limits"]==LIMITS and profile["expected_native_sha256"]is None
      and profile["runtime_qualified"]is False and profile["files"]==index["files"]
      and P["candidate_profile"]==pf and P["candidate_source_index"]==ix,"entire private profile/index")
 S,sr=metadata(a.semantic_report);semantic=parse(row_read(S["actual_report"]))
 need(S["status"]=="PASS_FULL_NEW_V2_SEMANTIC_CHECKER"and S["native_execution"]is False
      and S["qualification"]is None and semantic["status"]=="PASS_NEW_V2_FULL_TYPED_BOUNDARY_CHECK"
      and semantic["after"]==index["function_after"]and semantic["concrete_cases"]==4271
      and semantic["whole_function_trap_prefixes"]==68 and semantic["symbolic_read_trap_prefixes"]==61
      and semantic["typed_mutants_rejected"]==13 and semantic["native_executed"]is False
      and semantic["old_v1_checks_inherited"]is False,"all new-v2 semantic controls")
 for n,e in semantic["complete_evidence"].items():
  packed({"compressed":{"path":str(Path(S["actual_report"]["path"]).parent/(n+".json.zlib")),**e["compressed"]},"decoded":e["decoded"]})
 B,br=metadata(a.native_report);M,mr=metadata(a.machine_report)
 need(B["status"]=="PASS_CI_FRESH_ORIGINAL65_BUILD"and B["error"]is None
      and B["source_counts"]==NEW_COUNTS and B["source_origin_index"]==NEW_INDEX
      and B["outer_resource_policy"]==BUILD_POLICY and B["qualification"]is None
      and B["native_execution"]is False and B["runtime_qualified"]is False
      and B["historical_H_job_completion_claimed"]is False,"fresh original65 resource/scope")
 need(len(B["children"])==65 and B["all65_children_completed"]is True and B["all65_products_fully_read"]is True
      and B["original65_child_argv_cwd_env_runtime_observed"]is True and B["previous_native_identity_inherited"]is False,"all65 actual children")
 J=parse(row_read(B["build"]));products=parse(row_read(B["product_readback"]))
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["objects_reused"]is False and J["limits"]==LIMITS
      and len(J["processes"])==65 and len(J["units"])==64 and all(J[k]==v for k,v in NEW_COUNTS.items()),"all64 fresh records")
 request=parse(read(clean(a.native_report).parent/"REQUEST.json"))
 need(request["package"]==str(package)and request["output"]==str(clean(a.native_report).parent)
      and request["controller"]==P["controls"]["current110_supervised65.py"]
      and request["entry"]==P["controls"]["current110.py"]and request["outer_resource_policy"]==BUILD_POLICY,"exact private invocation")
 for row in P["controls"].values():row_read(row)
 need(M["actual_ci65_report"]==br and M["native"]==B["native"]and M["original65"]==B["build"]
      and M["ci_identifiers"]==B["ci_identifiers"],"same actual CI build and machine rows")
 current=machine(M,ident(B["native"]))
 projection=parse(row_read(M["source_index"]))
 expected_projection={"schema":"heptatorch.current110.ci-machine64.canonical-source-projection.v1",
 "counts":{"functions":4470,"blocks":44443,"instructions":210257,"external_calls":26562,"unit_count":64},
 "original_limits":LIMITS,"canonical_profile":pf,"source_origin_index":NEW_INDEX,
 "execution_origin":"new-independent-CI-execution","historical_H_source_index_fabricated":False}
 for group,prefix,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  rows={n[len(prefix)+1:]:{"path":str(package/n),**v}for n,v in profile["files"].items()if n.startswith(prefix+"/")}
  need(len(rows)==count,"full projected source group");expected_projection[group]=rows
 need(projection==expected_projection,"entire actual current source projection")
 need(products["native"]==B["native"]and current["original_processes"]==J["processes"]
      and current["runtime_observed_children"]==B["children"],"complete source/products/children")
 old_row=P["baseline"]["report"];old=parse(row_read(old_row));prior=machine(old,BASE_NATIVE)
 need(old["actual_ci65_report"]["path"]==str(ci_root/"native/result/REPORT.json")
      and old["ci_identifiers"]==B["ci_identifiers"]and P["baseline"]["native"]==old["native"]
      and P["baseline"]["proof"]==old["complete_machine_proof"]and P["baseline"]["stack"]==old["stack"],"same-run baseline")
 old_units={r["name"]:r for r in prior["units"]};new_units={r["name"]:r for r in current["units"]}
 need(len(old_units)==len(new_units)==len(products["units"])==64 and set(old_units)==set(new_units),"complete64 populations")
 changed=[];same=0
 for r in products["units"]:
  n=r["name"];o=old_units[n];c=new_units[n];before=row_read(o["object"]);after=row_read(c["object"])
  need(pin(after)==r["object"]and ident(c["original_source"])==r["source"]and ident(c["stderr"])==r["stderr"],"actual products/objects")
  if n=="scan3920v1_00":
   need(o["original_source"]["sha256"]!=c["original_source"]["sha256"],"changed unit source")
   changed.append({"name":n,"before":pin(before),"after":pin(after),"object_bytes_saved":len(before)-len(after)})
  else:
   need(before==after and ident(o["original_source"])==ident(c["original_source"]),"all63 fresh unchanged object bytes");same+=1
 need(same==63 and len(changed)==1,"single fresh unit delta")
 for path,(row,v)in list(WATCH.items()):
  read(path,row);need(version(Path(path).lstat())==v,"whole final versions")
 saved=BASE_NATIVE["bytes"]-B["native"]["bytes"]
 result={"schema":"heptatorch.current110.capacity-ci.actual.v2","status":"PASS_FRESH65_AND_COMPLETE64_DIAGNOSTIC_CAPACITY_CHECK",
 "preparation":pr,"semantic_runner":sr,"candidate_native_report":br,"candidate_machine_report":mr,
 "baseline_machine_report":old_row,"baseline_native":old["native"],"candidate_native":B["native"],
 "original14_limits":LIMITS,"private_profile":pf,"candidate_source_index":ix,
 "complete_machine_proof":M["complete_machine_proof"],"complete_baseline_machine_proof":old["complete_machine_proof"],
 "source_counts":NEW_COUNTS,"units":64,"fresh_compiler_children":64,"fresh_linker_children":1,"objects_reused":False,
 "unchanged_fresh_objects":same,"changed_object":changed[0],"image_bytes_saved":saved,
 "image_headroom_bytes":LIMITS["image_bytes"]-B["native"]["bytes"],"positive_image_saving":saved>0,
 "maximum_path_bytes":M["stack"]["maximum_path_bytes"],"required_stack_bytes":M["stack"]["required_stack_bytes"],
 "all_function_paths":len(current["complete_stack"]["per_function_path_bytes"]),"active_PROFILE_modified":False,
 "old_v1_compilation_result_inherited":False,"native_execution":False,"native_numerical_regression":None,
 "full_SOURCE_admission":None,"runtime_qualified":False,"qualification":None,"outer_cgroup_verified_by_this_reader":False,
 "ci_identifiers":B["ci_identifiers"],"same_run_stage_root":str(ci_root),
 "same_run_outer_authority":"external driver validates job/head/resource receipts; sanitized child env may omit GitHub fields",
 "complete_inputs":[row for row,v in WATCH.values()]}
 out.mkdir(parents=True,exist_ok=False);path=out/"REPORT.json";raw=enc(result)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,"whole final result")
 print(json.dumps({"status":result["status"],"report":{"path":str(path),**pin(raw)},"image_bytes_saved":saved,"qualification":None},sort_keys=True))
if __name__=="__main__":main()
