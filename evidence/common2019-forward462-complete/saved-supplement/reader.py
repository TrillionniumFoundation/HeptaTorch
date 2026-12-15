#!/usr/bin/env python3
"""Append exact Tensor/Saved offset evidence after the complete unchanged original replay."""
import argparse,hashlib,importlib.util,json,lzma,stat,struct,sys,traceback
from pathlib import Path
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
HELPER_SHA="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def bind(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"whole ordinary additional input")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable additional input")
 need(expected is None or sha(raw)==expected,"exact additional input pin")
 return raw
def pin(p):
 b=bind(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def load(path,name,reader=bind):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(reader(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"Python -I -S -B")
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--group",choices=("signbit97","index866","indexed331","forward462"),required=True)
 for name in("repository","run","build","helper","authority","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--driver-sha",required=True);a=p.parse_args()
 repo=a.repository.resolve(strict=True);run=a.run.resolve(strict=True);build=a.build.resolve(strict=True)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 (out/"reader.py").write_bytes(Path(__file__).read_bytes())
 cases,sessions={"signbit97":(97,106),"index866":(866,869),"indexed331":(331,334),"forward462":(462,465)}[a.group]
 status={"signbit97":"PASS_COMPLETE_ORIGINAL_SIGNBIT97_COMMON2019","index866":"PASS_COMPLETE_ORIGINAL_INDEX866_COMMON2019","indexed331":"PASS_COMPLETE_ORIGINAL_INDEXED331_COMMON2019","forward462":"PASS_COMPLETE_ORIGINAL_FORWARD462_COMMON2019"}[a.group]
 driver_raw=bind(run/"driver-report.json",a.driver_sha);driver=json.loads(driver_raw)
 authority_raw=bind(a.authority);authority=json.loads(authority_raw)
 state=json.loads(authority["status"]);streams=json.loads(authority["streams"])
 need(state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"],"actual terminal complete original success")
 need(streams["stdout"]["eof"]and streams["stderr"]["eof"]and not streams["stderr"]["text"],"whole original authoritative streams")
 need(driver["status"]==status and driver["source_sha256"]==SOURCE and driver["native_sha256"]==IMAGE and driver["build_sha256"]==BUILD_SHA,"exact qualified current2019 group")
 need(driver["original_cases"]==cases and driver["required_native_sessions"]==sessions and not driver["failures"],"entire original group denominator")
 for flag in("all117_build_artifacts_and_all_source_ancestry_unchanged","all12567_installed_snapshot_files_unchanged","all17482_private_file_bytes_modes_physical_identities_unchanged"):
  need(driver[flag],"complete original before/after custody "+flag)
 need(driver["source_before"]==driver["source_after"]and driver["source_after"]["all_source_bytes_and_modes_unchanged"],"whole original source unchanged")
 helper_raw=bind(a.helper,HELPER_SHA);helper=load(a.helper,"exact_additional_saved_role_offsets")
 report=dict(status="RUNNING",group=a.group,original_cases=cases,original_native_sessions=sessions,native_executed=False,Torch_executed=False,
  original_numerical_and_Owner_predicates_modified=False,additional_original35_cases=0,complete_PyTorch_contracts_closed=0,
  helper=pin(a.helper),original_driver=pin(run/"driver-report.json"),authority=pin(a.authority),full_pytorch_rewrite_complete=False)
 try:
  name={"signbit97":"signbit","index866":"typed_index_select","indexed331":"indexed_f32","forward462":"forward_nograd"}[a.group]
  runner=load(repo/"tests"/name/"run.py","saved_domain_full_"+name)
  inputs=runner.Inputs();actual=json.loads(inputs.bind(run/a.group/"report.json"))
  # Finish the unchanged complete original physical qualifier before the additional scan.
  pure=runner.qualify(actual,repo,build,BUILD_SHA,run/a.group,inputs)
  need(pure==json.loads(inputs.bind(run/a.group/"physical-qualification.json"))==driver["gate"],"entire unchanged original physical replay agrees")
  report["complete_original_physical_replay"]=pure
  current=inputs.bind(build/"runtime.hepta",SOURCE)
  relation_path=repo/"tests/common2019_numeric485_v1/source_binding.py"
  inputs.bind(relation_path,"de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd")
  relation=load(relation_path,"saved_domain_complete_source_relation",inputs.bind)
  historical,relation_proof=relation.restore(current,inputs.bind)
  report["source_contract"]=helper.source_contract(current,historical)
  inputs.bind(repo/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
  if a.group=="signbit97":memory_class=runner.native.Memory
  else:memory_class=runner.Memory
  base=memory_class.__init__.__globals__["BASE"];need(base==139264,"original complete Owner table base")
  rows=[];observations=0;empty=0;tensor_rows=saved_rows=weak_rows=0;max_tensor=max_saved=0
  for item in actual["results"]:
   directory=run/a.group/item["name"];owners=json.loads(inputs.bind(directory/"owners.json"))
   need(item["status"]=="PASS"and len(owners)==item["finish"]["owner_reads"],"every original complete session Owner capture")
   session_max_tensor=session_max_saved=session_tensors=session_saved=session_weak=0
   for ordinal,owner in enumerate(owners):
    decoder=lzma.LZMADecompressor()
    raw=decoder.decompress(inputs.bind(directory/(owner["sha256"]+".owner.xz")),max_length=(64<<20)+1)
    need(decoder.eof and not decoder.unused_data and len(raw)==owner["length"]<=64<<20 and sha(raw)==owner["sha256"],"complete original physical Owner bytes")
    snapshot=dict(pointer=owner["pointer"],length=len(raw),tables={})
    if raw:
     memory=memory_class(raw)
     snapshot["tables"]={str(kind):[list(struct.unpack_from("<8Q",raw,base+128+((kind-1)*memory.slots+i)*64))for i in range(memory.slots)]for kind in range(1,9)}
     need(all(row[1]in(0,1)for table in snapshot["tables"].values()for row in table),"whole original role live flags")
    evidence=helper.verify_offsets(snapshot);observations+=1;empty+=int(evidence["empty_owner"])
    session_tensors+=evidence["tensor_rows"];session_saved+=evidence["saved_rows"];session_weak+=evidence["weak_rows"]
    session_max_tensor=max(session_max_tensor,evidence["maximum_Tensor_byte_offset"])
    session_max_saved=max(session_max_saved,evidence["maximum_Saved_byte_offset"])
   rows.append(dict(name=item["name"],owner_observations=len(owners),tensor_rows=session_tensors,saved_rows=session_saved,weak_rows=session_weak,maximum_Tensor_byte_offset=session_max_tensor,maximum_Saved_byte_offset=session_max_saved))
   tensor_rows+=session_tensors;saved_rows+=session_saved;weak_rows+=session_weak
   max_tensor=max(max_tensor,session_max_tensor);max_saved=max(max_saved,session_max_saved)
  need(len(rows)==sessions and observations==actual["owner_reads"]==pure["owner_snapshots"],"exact complete original Owner denominator")
  inputs.recheck();need(bind(run/"driver-report.json")==driver_raw and bind(a.authority)==authority_raw and bind(a.helper)==helper_raw,"all terminal inputs unchanged")
  dump(out/"complete-session-offsets.json",rows);dump(out/"original-replay-inputs.json",inputs.records)
  report.update(status="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN",owner_observations=observations,empty_owner_observations=empty,
   tensor_rows=tensor_rows,saved_rows=saved_rows,weak_rows=weak_rows,maximum_Tensor_byte_offset=max_tensor,maximum_Saved_byte_offset=max_saved,
   Weak_used_as_Saved=False,all_original_physical_inputs_unchanged=True,all_original_native_sessions_replayed=True,
   whole_original_current2019_to800_inverse_reexecuted=True,full_role_tables_decoded_from_original_raw_bytes=True,
   complete_session_evidence=pin(out/"complete-session-offsets.json"),bound_original_inputs=pin(out/"original-replay-inputs.json"))
 except BaseException as e:
  report.update(status="FAIL",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());raise
 finally:dump(out/"report.json",report)
 print(json.dumps({k:report[k]for k in("status","group","original_cases","original_native_sessions","owner_observations","tensor_rows","saved_rows","maximum_Tensor_byte_offset","maximum_Saved_byte_offset")},sort_keys=True))
if __name__=="__main__":main()
