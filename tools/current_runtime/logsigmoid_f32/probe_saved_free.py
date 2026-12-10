#!/usr/bin/env python3
"""Observe both saved-free protocol paths on the actual LogSigmoid cold image."""
import argparse,fcntl,hashlib,importlib.util,json,math,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
MAIN="c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60"
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ("build","second-build","output","oracle-lock"):
  p.add_argument("--"+key,type=Path,required=True)
 for key in ("expected-first-build-sha256","expected-second-build-sha256"):
  p.add_argument("--"+key,required=True)
 a=p.parse_args();a.expected_qualifier_sha256=MAIN
 raw=(HERE/"qualify_main.py").read_bytes();assert hashlib.sha256(raw).hexdigest()==MAIN
 spec=importlib.util.spec_from_file_location("logsigmoid_original_main_for_saved_free_probe",HERE/"qualify_main.py")
 gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate
 exec(compile(raw,str(HERE/"qualify_main.py"),"exec",dont_inherit=True,optimize=0),gate.__dict__)
 state=gate.admit(a);strict,q,ctx=state["strict"],state["q"],state["ctx"]
 native=None;processes=[];rows=[]
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   owners=q.Owners(a.output);Capture=q.capture_session_class(ctx["wire"])
   native=Capture(a.build/"heptatorch",a.output/"native-probe",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   prod,wire,old,life,memory=(ctx[k] for k in ("prod","wire","old","life","Memory"))
   for label,shape,strides,extent in (("dense",(2,3),(3,1),6),("overlap",(3,3),(0,1),3),("empty",(2,0),(1,2),4)):
    native.phase="saved-free-protocol-"+label;baseline=life.counts(native.owner(),memory)
    source=struct.pack("<f",0.)*extent;seed_raw=struct.pack("<f",2.)*math.prod(shape)
    tr=strict.tensor(torch,source).requires_grad_();tv=torch.as_strided(tr,shape,strides,0)
    ty,tb=torch.ops.aten.log_sigmoid_forward.default(tv);ts=strict.tensor(torch,seed_raw).reshape(shape)
    root=prod.create(wire,native,0,(extent,),source,1)
    view=native.run([old.view_packet(wire,root,shape,strides,0)])[0]["value"]
    target=native.run([(3,65550,view)])[0]["value"]
    seed=prod.create(wire,native,0,shape,seed_raw,0)
    ty.backward(ts);first=native.run([(58,target,seed,0)])[0]
    assert first["value"]==0
    expected=strict.logical_raw(tr.grad)
    gradient=native.run([(11,root)])[0];assert gradient["payload"]==expected
    public=native.run([(91,root)])[0]["value"];metadata=strict.snapshot(tr.grad)
    strict.check_tensor(ctx,native,public,metadata)
    refused=False
    try:ty.backward(ts)
    except RuntimeError:refused=True
    assert refused and strict.logical_raw(tr.grad)==expected
    before=native.owner();native.error([(29,target,seed)],10)
    assert native.owner()==before,"atomic saved-free request changes no Owner byte"
    before_engine=native.owner();second=native.run([(58,target,seed,0)])[0]
    after_engine=native.owner();after=native.run([(11,root)])[0]
    row=dict(label=label,first_status=first["value"],second_status=second["value"],
      second_payload_hex=second["payload"].hex(),reference_saved_free_refused=refused,
      reference_gradient_hex=expected.hex(),native_gradient_before=gradient["payload"].hex(),
      native_gradient_after=after["payload"].hex(),public_gradient=public,
      engine_owner_bytes_equal=before_engine==after_engine,atomic_owner_bytes_equal=True)
    strict.dump(a.output/("case-"+label+".json"),row);print(json.dumps(row,sort_keys=True),flush=True)
    assert second["value"]==10 and second["payload"]==struct.pack("<4Q",10,0,0,71)
    assert after["payload"]==expected,"actual root cotangent changed on spent graph"
    strict.check_tensor(ctx,native,public,metadata)
    strict.release(native,public,target,seed,view,root)
    terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
    rows.append(row)
   strict.finish_session(native,ctx,a.output,processes,"saved-free-protocol",0,len(rows));native=None
   custody=strict.finish_oracle(state,a.output)
   report=dict(status="PASS_ACTUAL_SAVED_FREE_PROTOCOL_PROBE_ONLY",cases=rows,
    original_main_sha256=MAIN,source_sha256=gate.SOURCE,native_sha256=gate.IMAGE,
    original_reference_custody=custody,native_processes=processes,
    full_lifecycle_matrix_complete=False,full_pytorch_rewrite_complete=False)
   strict.dump(a.output/"report.json",report)
 except BaseException:
  failure=traceback.format_exc();cleanup={}
  if native is not None:
   try:native.finish();cleanup["native"]="normal_exit_and_EOF"
   except BaseException:cleanup["native_error"]=traceback.format_exc()
  if "wheel" in state:
   try:cleanup["reference"]=strict.finish_oracle(state,a.output)
   except BaseException:cleanup["reference_error"]=traceback.format_exc()
  strict.dump(a.output/"failure.json",dict(status="FAIL",traceback=failure,cleanup=cleanup));raise
if __name__=="__main__":main()
