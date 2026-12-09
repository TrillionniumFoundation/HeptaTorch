#!/usr/bin/env python3
"""Public create/release page-boundary witness and offline corrupted-owner controls."""
import hashlib,importlib.util,json,lzma,struct,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development"
V=R/"tools/current_runtime/empty_saved_view_lifetime/validation"
O=B/"threshold-descriptor-page-boundary-v1"
SOURCE="3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9"
NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
BUILD=B/"empty-saved-view-lifetime-build-v1/native-1"
def sha(x):return hashlib.sha256(x).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def load(p,name,digest):
 raw=p.read_bytes();assert sha(raw)==digest
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 assert __debug__ and not sys.flags.optimize
 O.mkdir(exist_ok=False)
 q=load(V.parent/"qualify.py","descriptor_boundary_original_q","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7")
 tail=load(V/"threshold_tail.py","descriptor_boundary_original_capture","3a68e1c227b50243070fddf2085dddb4a42fff45f6af22ec8c1fc48e575525aa")
 cleanup=load(V/"descriptor_page_cleanup.py","descriptor_boundary_cleanup","6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3")
 common=load(R/"tools/current_runtime/unified_cpu/qualify.py","descriptor_boundary_common","4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b")
 ctx=q.helpers();wire,prod,count,life,Memory=(ctx[x] for x in ("wire","prod","count","life","Memory"))
 built,_=common.admit_build(R,BUILD)
 assert built["source_sha256"]==SOURCE and built["native_sha256"]==NATIVE
 assert len(built["units"])==17
 inputs=q.bind_sources(ctx,O)[0]
 for p in (Path(__file__).resolve(),V/"descriptor_page_cleanup.py",V/"threshold_tail.py",BUILD/"runtime.hepta",BUILD/"build.json"):
  inputs[p]=p.read_bytes()
 for p,b in inputs.items():
  target=O/"source-inputs"/(sha(b)+".bin")
  if target.exists():assert target.read_bytes()==b
  else:target.write_bytes(b)
 dump(O/"source-input-manifest.json",[{ "path":str(p),"bytes":len(b),"sha256":sha(b),"snapshot":"source-inputs/"+sha(b)+".bin"} for p,b in sorted(inputs.items(),key=lambda x:str(x[0]))])
 actual=wire.Session(BUILD/"heptatorch",directory=O/"native")
 window=None;capture=None
 try:
  count.initialize(prod,wire,actual,Memory,life)
  initial=actual.owner();first_high=Memory(initial["bytes"]).q(8)
  assert first_high==2
  window=tail.CaptureWindow(actual,O/"capture");window.start()
  created=released=0
  while Memory(actual.owner()["bytes"]).q(8)<256:
   window.phase="public-prewarm-create-release"
   x=prod.create(wire,actual,0,(0,),b"",0);created+=1
   response=actual.run([(41,x)])[0];assert response["value"]==1;released+=1
   assert created<=254
  baseline=actual.owner()
  prewarm=cleanup.check(initial,baseline,life,Memory)
  assert prewarm["baseline_pages"]==prewarm["terminal_pages"]==1 and prewarm["terminal_highwater"]==256
  window.phase="public-create-crosses-descriptor-256"
  crossing_frame=actual.frames+1
  x=prod.create(wire,actual,0,(0,),b"",0);created+=1
  live=actual.owner()
  meta=prod.meta(wire,actual,x)
  assert meta["numel"]==meta["storage_bytes"]==0 and meta["requires_grad"]==0
  answer=actual.run([(98,x,0,0)])[0]
  assert answer["value"]==0 and answer["payload"]==b""
  window.phase="public-release-after-page-growth"
  assert actual.run([(41,x)])[0]["value"]==1;released+=1
  terminal=actual.owner()
  proof=cleanup.check(baseline,terminal,life,Memory)
  assert proof["added_pages"]==1 and proof["baseline_highwater"]==256 and proof["terminal_highwater"]==257
  assert life.counts(baseline,Memory)!=life.counts(terminal,Memory)
  assert created==released==255
  window.phase="stale-handle-full-rollback"
  before=actual.owner();actual.error([(13,x)],1);assert actual.owner()==before
  window.phase="public-final-audit"
  assert actual.run([(53,)])[0]["value"]==1
  assert cleanup.check(baseline,actual.owner(),life,Memory)==proof
  capture=window.finish();window=None
  actual.finish()
  tr=json.loads((O/"native/transport.json").read_bytes())
  assert tr["exit_code"]==0 and tr["executable_sha256"]==NATIVE and tr["responses_before_stdin_eof"] is True
  assert actual.input is actual.output is actual.stderr is None and actual.exit_code==0
  terminal_memory=Memory(terminal["bytes"]);counts=life.counts(terminal,Memory)
  negatives=[];nd=O/"negative-owners";nd.mkdir()
  def changed_word(raw,at,value):
   raw=bytearray(raw);struct.pack_into("<Q",raw,at,value);return bytes(raw)
  def reject(label,mutated):
   path=nd/(label+".owner.xz");packed=lzma.compress(mutated,preset=0);path.write_bytes(packed)
   owner=dict(terminal,bytes=mutated)
   try:cleanup.check(baseline,owner,life,Memory)
   except (AssertionError,ValueError) as error:
    negatives.append(dict(name=label,rejected=True,error_type=type(error).__name__,error=str(error),raw_sha256=sha(mutated),raw_bytes=len(mutated),compressed_sha256=sha(packed),compressed_bytes=len(packed),path=str(path.relative_to(O))))
   else:raise AssertionError("corrupted offline owner accepted: "+label)
  raw=terminal["bytes"];base=139264
  def at(kind,token):return base+128+((kind-1)*terminal_memory.slots+(token&0xffffff)-1)*64
  pages=counts["descriptor_pages"];old,new=pages[0],pages[1]
  reject("prior-page-binding-changed",changed_word(raw,4096,terminal_memory.q(4096+8)))
  reject("prior-page-missing",changed_word(raw,4096,0))
  reject("only-legacy-growth",changed_word(raw,at(2,new["storage_handle"])+8,0))
  reject("only-storage-growth",changed_word(raw,at(6,new["legacy_handle"])+8,0))
  reject("old-support-row-refcount-changed",changed_word(raw,at(2,old["storage_handle"])+40,2))
  oldpos=terminal_memory.start+old["relative_offset"]
  reject("previously-allocated-descriptor-byte-changed",changed_word(raw,oldpos+8,terminal_memory.q(oldpos+8)^1))
  newpos=terminal_memory.start+new["relative_offset"]
  reject("new-descriptor-left-live",changed_word(raw,newpos+304,1))
  reject("new-unused-descriptor-suffix-changed",changed_word(raw,newpos+672,1))
  for kind,label in ((2,"extra-nonpage-storage"),(3,"extra-version")):
   start=base+128+(kind-1)*terminal_memory.slots*64
   slot=next(i for i in range(terminal_memory.slots) if terminal_memory.q(start+i*64+8)==0)
   atrow=start+slot*64;mutated=bytearray(raw)
   row=(max(1,terminal_memory.q(atrow)),1,0,0,0,1,1,0) if kind==2 else (max(1,terminal_memory.q(atrow)),1,0,0,0,0,0,0)
   struct.pack_into("<8Q",mutated,atrow,*row);reject(label,bytes(mutated))
  assert len(negatives)==10 and all(x["rejected"] for x in negatives)
  assert all(p.read_bytes()==raw for p,raw in inputs.items())
  result=dict(schema="heptatorch.descriptor-page-public-boundary.v1",status="PASS_PUBLIC_CROSS_PAGE_AND_TEN_OFFLINE_REJECTIONS",
   native_executed=True,pytorch_executed=False,original_full_threshold_run_still_FAIL=True,
   source_sha256=SOURCE,native_sha256=NATIVE,build_sha256=sha((BUILD/"build.json").read_bytes()),
   public_creates=created,successful_public_releases=released,prewarm=prewarm,crossing=proof,
   crossing_native_frame=crossing_frame,crossing_public_handle=x,crossing_live_counts=life.counts(live,Memory),
   native_pid=actual.pid,native_frames=tr["frames"],native_exit_code=actual.exit_code,
   stdout_EOF=True,stderr_EOF=True,capture=capture,negative_controls=negatives,
   source_inputs=len(inputs),all_inputs_unchanged=True,old_equality_hypothesis_rejected=True,
   process_memory_writes_performed=False,address_read_range_extended=False,
   offline_negative_owner_mutations_only=True,full_matrix_qualified=False)
  dump(O/"report.json",result)
  print(json.dumps({k:v for k,v in result.items() if k not in ("capture","negative_controls","crossing_live_counts")},sort_keys=True))
 except BaseException:
  if window is not None:capture=window.finish()
  if actual.poll() is None:actual.finish()
  dump(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),capture=capture));raise
if __name__=="__main__":main()
