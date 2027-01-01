#!/usr/bin/env python3
"""Read-only d26 source-bound composition of already observed object bodies; no native run."""
import gc,hashlib,json,resource,signal,struct,sys,time,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/d964-link-capacity-independent-v1")
BASE=ROOT.parents[1]
PACKAGE=BASE/"source/fixed-nonunit24-chain-on-d964-v1/actual-v2/package"
FDEE=BASE/"source/nativefdee6a3e-exact-blocks-local-v1/cold"
D964=BASE/"native-lowprecision015-v1/natived9640966-lowprecision-reachable-local-v1/cold"
OUT=ROOT/"d26-composition-v1"
def main():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(30,30));signal.alarm(60)
 t=time.monotonic();cpu=time.process_time()
 code=(ROOT/"READBACK.v1.py").read_bytes()
 assert len(code)==46278 and hashlib.sha256(code).hexdigest()=="401563ca3ae03590c74427d6e102605a65ee3808ff223909bc08c3acf461d6b1"
 M=types.ModuleType("fixed_independent_layout");M.__file__=str(ROOT/"READBACK.v1.py");exec(compile(code,M.__file__,"exec"),M.__dict__)
 M.need(not OUT.exists(),"new composition identity");OUT.mkdir();M.OUT=OUT;M.read(M.__file__);M.read(Path(__file__));M.bind_linker_source()
 p=M.js(M.read(PACKAGE/"PROFILE.json",{"bytes":75226,"sha256":"28be885edc8ce2309fc9e0209d50d8988d7093ee6f89565f7178f84928b05b40"}))
 M.need(p["original14_limits"]==M.LIMITS and p["source_counts"]=={"functions":4539,"blocks":44704,"instructions":210241,"units_planned":64},"same14caps exact new4539population")
 files={**p["files"],p["builder"]["path"]:p["builder"],p["stack_inspector"]["path"]:p["stack_inspector"]}
 M.need(len(files)==112 and {x.relative_to(PACKAGE).as_posix()for x in PACKAGE.rglob("*")if x.is_file()}==set(files)|{"PROFILE.json"},"entire exact113 package")
 for name,w in files.items():M.read(PACKAGE/name,w)
 br=M.read(PACKAGE/p["builder"]["path"],{"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"})
 B=types.ModuleType("original_source_parser");B.__file__=str(PACKAGE/p["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
 sr=PACKAGE/"source82/tools/current_runtime/source";manifest=M.js(M.read(sr/"manifest.json"))
 def bind(path,sha=None):
  data=M.read(path);M.need(sha is None or hashlib.sha256(data).hexdigest()==sha,"whole fixed source callback");return data
 runtime,units,summary=B.check_sources(manifest,sr,bind)
 M.need(M.brief(M.pin(runtime))=={"bytes":15900511,"sha256":"d26d78697b0f63b475ddf483d164bf7b98a23ea521cf3e0c55c3b3768bbcc2a9"},"whole exact d26 runtime")
 fb=M.js(M.read(FDEE/"build.json",{"bytes":108142,"sha256":"d1b746a70b0aec87b54de7d23cc41bf0f80a079990244256dfa6e9987ad4f81f"}));db=M.js(M.read(D964/"build.json",{"bytes":87263,"sha256":"5533e9b288aa51b91988169a2d76288baa90101192cf8420b82baa10e59f4c5e"}))
 M.need(fb["status"]=="PASS_NATIVE_BUILD_ONLY"and db["status"]=="FAIL"and db["error"]=="native tool refused: link","original two native outcomes preserved")
 for b in(fb,db):M.need(b["limits"]==M.LIMITS and b["compiler_sha256"]==M.TOOLS["compiler"]["sha256"]and b["linker_sha256"]==M.TOOLS["linker"]["sha256"]and len(b["units"])==64 and len(b["processes"])==65,"same original tool and65 recorded populations")
 state={"cursors":{40:4096,48:0},"payload_sum":{40:0,48:0},"alignment_sum":{40:0,48:0},"sections":0,"symbols":0,"first_refusal":None}
 objects=[];joins=[];projected_request=36+64*8
 for i,(entry,source,parsed)in enumerate(units):
  name=entry["name"];root,b=(D964,db)if name=="scan3920v1_24"else(FDEE,fb);u=b["units"][i];pr=b["processes"][i]
  M.need(u["name"]==pr["name"]==name,"same original object order")
  actual_source=M.read(root/(name+".hepta"));obj=M.read(root/(name+".o"));err=M.read(root/(name+".stderr"))
  M.need(source==actual_source and hashlib.sha256(source).hexdigest()==u["source_sha256"]==pr["input_sha256"]and len(source)==pr["input_bytes"],"entire new source equals actual donor compiler input")
  M.need(M.brief(M.pin(obj))=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}=={"bytes":pr["stdout_bytes"],"sha256":pr["stdout_sha256"]}and len(obj)<=1048576,"whole exact actual donor object")
  M.need(pr["exit_code"]==0 and pr["started"]and pr["stdout_EOF"]and pr["stderr_EOF"]and pr["elapsed_seconds"]<=120 and not err,"original bounded successful compiler terminal")
  M.need(all(u[k]==parsed[k]for k in("functions","blocks","instructions")),"entire source population equal original compiled unit")
  objects.append(M.sections_and_layout(obj,name,"d26_unexecuted_composition",i,state,projected_request-64*8+(i+1)*8))
  projected_request+=len(obj);joins.append({"index":i,"name":name,"actual_donor_cold":str(root),"original_compiler_process":pr,"source":M.pin(source),"object":M.pin(obj),"source_exactly_new_package":True})
 ro=state["cursors"][40];rw=state["cursors"][48];rounded=M.align(ro,4096);owner=objects[-1]["allocations"][0]
 M.need(projected_request<=M.LIMITS["link_bytes"],"projected complete link request within original cap")
 result={"schema":"heptatorch.currentd26.object-layout-composition.readonly.v1","status":"PASS_COMPLETE_SOURCE_DONOR_BINDING_AND_LAYOUT_ONLY","source_summary":summary,"original14_limits":M.LIMITS,"actual_new_native_processes":0,"actual_new_link_request_exists":False,"native_image_produced":False,"qualification_inherited":False,"donors":{"fdee_units":63,"d964_units":1},"source_profile":M.pin(M.read(PACKAGE/"PROFILE.json")),"objects":objects,"joins":joins,"first_source_derived_refusal":state["first_refusal"],"text_bytes":state["payload_sum"][40],"section_alignment_bytes":state["alignment_sum"][40],"nonwrite_end":ro,"write_extent":rw,"projected_image_bytes":rounded+rw,"unrounded_gap":max(0,ro+rw-M.CAP),"rounded_gap":max(0,rounded+rw-M.CAP),"remaining_readonly_extent":max(0,M.CAP-ro-rw),"required_prior_cursor_reduction_with_fixed_owner":max(0,owner["aligned_start"]-((M.CAP-owner["size"])//owner["alignment"]*owner["alignment"])),"projected_request_bytes":projected_request,"source_derived_not_native_PC":True}
 for name,row in list(M.CENSUS.items()):M.read(name,row)
 M.put("COMPLETE_SOURCE_AND_OBJECT_BINDINGS.json",{"files":list(M.CENSUS.values()),"all_complete_readbacks_equal":True})
 M.put("COMPLETE_SOURCE_DERIVED_GUARD_TRACE.json",M.GATES)
 result.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t,assertions=M.ASSERTIONS,own_readonly_budget={"CPU_seconds":30,"wall_seconds":60,"address_space_bytes":536870912})
 M.need(result["CPU_seconds"]<30 and result["wall_seconds"]<60,"own final read-only bounds")
 r=M.put("REPORT.json",result);signal.alarm(0);print(json.dumps({"status":result["status"],"report":r,"nonwrite_end":ro,"projected_image":rounded+rw,"gap":result["unrounded_gap"],"prior_reduction":result["required_prior_cursor_reduction_with_fixed_owner"],"first":state["first_refusal"],"CPU":result["CPU_seconds"],"wall":result["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
