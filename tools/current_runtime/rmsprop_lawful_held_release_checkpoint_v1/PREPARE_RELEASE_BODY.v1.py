#!/usr/bin/env python3
"""Create the narrow held-reference fallback body from exact original HIA; no execution."""
import hashlib,json,re,resource,os,signal,time
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/rmsprop-release-v1")
P=B/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1/package/source82/tools/current_runtime/source"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return pin(b)
def main():
 start,cpu=time.monotonic(),time.process_time();assert resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)
 signal.alarm(90);o=R/"release-body-v1";o.mkdir(exist_ok=False)
 raw=(P/"runtime.hepta").read_bytes();assert pin(raw)["bytes"]==15889836 and pin(raw)["sha256"]=="1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"
 bodies={m[1]:m[0]for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [^\n]*entry\([\s\S]*?^end\n",raw,re.M)};assert len(bodies)==4543
 name=b"scanad3845_previous_tensor_row_release";old=bodies[name]
 old_branch=b"  branch v30 yes() bad(r44_hv_s)\n"
 new_branch=b"  branch v30 yes() rms_plain_held(r44_hv_s,r44_hv_node,r44_hv_p)\n"
 addition=b"""block rms_plain_held(rms_s:mutbuf,rms_node:u64,rms_p:u64)
  rms_plain:u64 = call(rms_s,rms_node) {"function":"owned_rankn_adam_plain"}
  rms_one:u64 = const() {"value":1}
  rms_is_plain:bool = compare.eq(rms_plain,rms_one)
  branch rms_is_plain rms_held_counts(rms_s,rms_p) bad(rms_s)
block rms_held_counts(rms_cs:mutbuf,rms_cp:u64)
  rms_private_offset:u64 = const() {"value":312}
  rms_private_at:u64 = int.add.wrap(rms_cp,rms_private_offset)
  rms_private:u64 = call(rms_cs,rms_private_at) {"function":"r43_local_getw_scan3920v1_04"}
  rms_saved_offset:u64 = const() {"value":400}
  rms_saved_at:u64 = int.add.wrap(rms_cp,rms_saved_offset)
  rms_saved:u64 = call(rms_cs,rms_saved_at) {"function":"r43_local_getw_scan3920v1_04"}
  rms_other:u64 = bit.or(rms_private,rms_saved)
  rms_zero:u64 = const() {"value":0}
  rms_no_other:bool = compare.eq(rms_other,rms_zero)
  rms_total_offset:u64 = const() {"value":208}
  rms_total_at:u64 = int.add.wrap(rms_cp,rms_total_offset)
  rms_total:u64 = call(rms_cs,rms_total_at) {"function":"r43_local_getw_scan3920v1_04"}
  rms_held_offset:u64 = const() {"value":600}
  rms_held_at:u64 = int.add.wrap(rms_cp,rms_held_offset)
  rms_held:u64 = call(rms_cs,rms_held_at) {"function":"r43_local_getw_scan3920v1_04"}
  rms_exact:bool = compare.eq(rms_total,rms_held)
  rms_positive:bool = compare.gt(rms_held,rms_zero)
  rms_count_ok:bool = bool.and(rms_no_other,rms_exact)
  rms_keep:bool = bool.and(rms_count_ok,rms_positive)
  branch rms_keep yes() bad(rms_cs)
"""
 assert old.count(old_branch)==1 and old.endswith(b"end\n") and b"rms_plain_held"not in old
 new=old.replace(old_branch,new_branch);new=new[:-4]+addition+b"end\n"
 inverse=new.replace(addition,b"").replace(new_branch,old_branch);assert inverse==old and raw.count(old)==1
 units={}
 for p in(P/"units").glob("*.hepta"):
  b=p.read_bytes()
  if old in b:units[p.name]=pin(b)
 assert set(units)=={"scan3920v1_04.hepta"}
 provider=(P/"units/numeric_capacity_partition_r40_v1.hepta").read_bytes();assert bodies[b"owned_rankn_adam_plain"]in provider
 fixed={n.decode():dict(body=pin(bodies[n]),whole_utf8=bodies[n].decode())for n in [name,b"owned_rankn_adam_plain",b"owned_rankn_adam_basic",b"owned_rankn_adam_counts",b"owned_rankn_adam_geometry",b"mixed_original_tensor_row_release",b"ranknf64suffix_held",b"stridedchain2414_incoming_valid"]}
 relation=dict(schema="heptatorch.rmsprop.legal-held-plain-release-full-body-inverse.v1",before=pin(old),after=pin(new),whole_before_utf8=old.decode(),whole_after_utf8=new.decode(),edits=[dict(before=old_branch.decode(),after=new_branch.decode(),count=1),dict(before="end\n",after=(addition+b"end\n").decode(),location="unique final function terminator")],full_forward_and_inverse_equal=True,original_all_blocks_before_new_fallback_preserved=True,old_success_paths_unchanged=True,new_scope="Only original held validation failure, full owned_rankn_adam_plain==1, zero private/saved counters, positive held600 exactly total208; original public0 and incoming>0 gates already passed",new_HIA_function_count=0,physical_unit=units,provider_unit=pin(provider),fixed_complete_validation_bodies=fixed,original_runtime=pin(raw),native_started=False,source_gate_pass=False,model_pass=False)
 result={"schema":"heptatorch.rmsprop.held-release-body-preparation.v1","status":"PASS_EXACT_SINGLE_BODY_SOURCE_INVERSE","before":put(o/"BEFORE.hepta",old),"after":put(o/"AFTER.hepta",new),"relation":put(o/"COMPLETE_BODY_RELATION.json",enc(relation)),"source_runtime":pin(raw),"whole_remaining4542_bodies_preserved":True,"all_old_ABIs_preserved":True,"native_started":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 put(o/"REPORT.json",enc(result));signal.alarm(0);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
