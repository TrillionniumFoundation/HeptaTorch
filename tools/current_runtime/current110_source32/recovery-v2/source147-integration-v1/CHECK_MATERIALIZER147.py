#!/usr/bin/env python3
"""Exercise the frozen materializer payload and real create-only filesystem boundaries."""
import ast,copy,hashlib,json,os,resource,signal,tempfile,time,zlib
from pathlib import Path
ROOT=Path(__file__).parent;OUT=ROOT/"prepared"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 start=time.monotonic_ns();cpu=time.process_time_ns();code=(OUT/"MATERIALIZE_SOURCE147.py").read_bytes()
 q=json.loads((OUT/"MATERIALIZATION_REQUEST.json").read_bytes());ns={"__name__":"_materializer_regression","__file__":q["controller"]["path"]};exec(compile(code,ns["__file__"],"exec"),ns)
 parts=[(ROOT/"transport"/("BUNDLE.part%03d.bin"%i)).read_bytes()for i in range(len(q["bundle_parts"]))]
 values=ns["decode_bundle"](parts,q);spec,review=ns["preflight"](values,q)
 controls=[dict(name="all88_actual_payloads_and_full_preflight",status="PASS",review=review)]
 def rejects(name,fn):
  try:fn()
  except (AssertionError,ValueError,OSError)as e:controls.append(dict(name=name,status="PASS_REJECTED",error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError("accepted "+name)
 p=list(parts);p[0]=bytes([p[0][0]^1])+p[0][1:];rejects("compressed_first_byte_mutation",lambda:ns["decode_bundle"](p,q));del p
 p=list(parts);p[-1]+=b"trailing";x=copy.deepcopy(q);x["compressed_bundle"]=pin(b"".join(p))
 rejects("entire_trailing_compressed_payload_rejected",lambda:ns["decode_bundle"](p,x));del p,x
 x=copy.deepcopy(q);x["decoded_bundle"]["bytes"]-=1;rejects("bounded_decoded_truncation_rejected",lambda:ns["decode_bundle"](parts,x));del x
 x=copy.deepcopy(q);x["bundle_members"].pop("stage/CURRENT_INPUTS.json");rejects("missing_complete_current_input_member",lambda:ns["decode_bundle"](parts,x));del x
 altered=dict(values);v=json.loads(altered["metadata/INSTALL_SPEC.json"]);v["resource"]["cpu_seconds"]=16;altered["metadata/INSTALL_SPEC.json"]=enc(v)
 x=copy.deepcopy(q);x["spec"]=pin(altered["metadata/INSTALL_SPEC.json"]);rejects("installation_cpu_budget_cannot_increase",lambda:ns["preflight"](altered,x));del altered,v,x
 altered=dict(values);v=json.loads(altered["metadata/INSTALL_SPEC.json"]);v["fixed_inputs"]=v["fixed_inputs"][1:];altered["metadata/INSTALL_SPEC.json"]=enc(v)
 x=copy.deepcopy(q);x["spec"]=pin(altered["metadata/INSTALL_SPEC.json"]);rejects("original1833_cannot_omit_first_input",lambda:ns["preflight"](altered,x));del altered,v,x
 altered=dict(values);v=json.loads(altered["metadata/INSTALL_SPEC.json"]);v["closed_directories"].pop(next(iter(v["closed_directories"])));altered["metadata/INSTALL_SPEC.json"]=enc(v)
 x=copy.deepcopy(q);x["spec"]=pin(altered["metadata/INSTALL_SPEC.json"]);rejects("original26_directory_cannot_be_removed",lambda:ns["preflight"](altered,x));del altered,v,x
 # Use the actual frozen Python bodies for physical file/descriptor/rename behavior.
 with tempfile.TemporaryDirectory(prefix="source147-materializer-fs-")as tmp:
  root=Path(tmp);source=root/"inputs.staging";dest=root/"inputs";source.mkdir()
  body=values["stage/SOURCE_CURRENT.py"];r=ns["put"](source/"nested/controller.py",body)
  reread,stamp=ns["read"](r);assert reread==body and len(stamp)==9
  ns["inventory"](source,["nested/controller.py"]);ns["publish_directory"](source,dest)
  final=dict(r,path=str(dest/"nested/controller.py"));assert ns["read"](final)[0]==body
  controls.append(dict(name="actual_create_fsync_whole_readback_and_atomic_directory_publish",status="PASS",bytes=len(body),stat_field_count=len(stamp)))
  rejects("existing_file_never_overwritten",lambda:ns["put"](dest/"nested/controller.py",b"replacement"));assert (dest/"nested/controller.py").read_bytes()==body
  other=root/"other.staging";other.mkdir();ns["put"](other/"sentinel",b"unchanged")
  rejects("existing_directory_never_replaced",lambda:ns["publish_directory"](other,dest));assert other.is_dir()and (other/"sentinel").read_bytes()==b"unchanged"and (dest/"nested/controller.py").read_bytes()==body
  symlink=root/"alias";symlink.symlink_to(dest/"nested/controller.py")
  rejects("symlink_input_refused",lambda:ns["read"](dict(path=str(symlink),**pin(body))))
  hardlink=root/"hardlink";os.link(dest/"nested/controller.py",hardlink)
  rejects("hardlinked_input_refused",lambda:ns["read"](dict(path=str(hardlink),**pin(body))))
  hardlink.unlink()
  rejects("undeclared_directory_member_refused",lambda:ns["inventory"](dest,[]))
  after=ns["read"](final)[0];assert after==body
 result=dict(schema="heptatorch.current110.source147.materializer-real-local-regressions.v1",status="PASS_COMPLETE_PAYLOAD_AND_REAL_FILESYSTEM_BOUNDARIES",
  controller=pin(code),request=pin((OUT/"MATERIALIZATION_REQUEST.json").read_bytes()),controls=controls,
  resource=dict(cpu_seconds=15,alarm_seconds=30,address_space_bytes=268435456),
  elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  real_filesystem_executed=True,H_executed=False,SOURCE_executed=False,model_executed=False,full_SOURCE_admission=None,original32_admission=None)
 raw=enc(result);(OUT/"MATERIALIZER_LOCAL_REGRESSIONS.json").write_bytes(raw);signal.alarm(0)
 print(json.dumps(dict(status=result["status"],controls=len(controls),cpu_ns=result["cpu_ns"],maxrss_kib=result["maxrss_kib"],report=pin(raw)),sort_keys=True))
if __name__=="__main__":main()
