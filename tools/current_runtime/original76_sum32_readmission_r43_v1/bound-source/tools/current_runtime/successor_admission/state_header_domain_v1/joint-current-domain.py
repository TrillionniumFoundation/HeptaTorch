"""Complete actual state-header modes with the unchanged original error domain."""
import hashlib,itertools,json
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("original35 current header source: "+m)
def bind_roots(bodies,pins,inverses):
 need(set(inverses)=={"init_state","state_header"},"two complete changed roots")
 current={name:dict(row)for name,row in pins.items()};proof={}
 for name,row in inverses.items():
  before=row["before"].encode();after=row["after"].encode()
  need(dict(bytes=len(before),sha256=sha(before))==pins[name],"whole original root pin")
  need(bodies[name]==after and before!=after,"complete actual changed root")
  if name=="init_state":
   added=b'  session_mode_at:u64 = const() {"value":4064}\n  session_mode_legacy:u64 = const() {"value":3}\n  session_mode_initialized:u64 = call(v12,session_mode_at,session_mode_legacy) {"function":"putw"}\n'
   need(after.count(added)==1 and after.replace(added,b"",1)==before,"entire original initializer except explicit mode write")
   need(before.endswith(b'  v28:u64 = call(v12,v26,v27) {"function":"putw"}\n  ret(v24)\nend\n'),"new write only on old successful initialized owner path")
   need(after.count(b'  ret(v24)\n')==1 and after.replace(added,b"",1).replace(b'  ret(v24)\n',added+b'  ret(v24)\n',1)==after,"whole initializer forward and inverse")
  else:
   old=b'  answer:u64 = select(accepted,zero3,seven)\n  jump done(answer)\n'
   new=after[after.index(b'  branch accepted session_mode(ds) done(seven)\n'):after.index(b'block done(result:u64)\n')]
   need(before.count(old)==1 and after.count(new)==1 and before.replace(old,new,1)==after and after.replace(new,old,1)==before,"whole original wrapper inverse and forward")
  current[name]=dict(bytes=len(after),sha256=sha(after))
  proof[name]=dict(original=pins[name],actual=current[name],before=row["before"],after=row["after"],whole_forward_and_inverse_exact=True)
 for name,row in current.items():need(dict(bytes=len(bodies[name]),sha256=sha(bodies[name]))==row,"complete header dependency "+name)
 return dict(current_pins=current,complete_root_derivations=proof,all_original_six_roots_retained=True,unchanged_roots=sorted(set(pins)-set(inverses)),initializer_only_additional_write=dict(offset=4064,value=3,bytes=8),old_failure_paths_and_tag_writes_unchanged=True)
def _classes(bodies,G):
 alias="ua2019_state_header";state=G.Symbol("complete-original-state")
 rows=[];cases=[
  ("all_original_rejections",G.Symbol("any-original-nonzero-result",minimum=1),G.Symbol("any-buffer-length"),None,None,None,"inherited"),
  ("original_accepted_empty",0,0,None,None,None,0)]
 for dtype,mode_ok,gradient_ok in itertools.product((0,4),(False,True),(False,True)):
  mode=G.Symbol("all-valid-session-modes",maximum=3)if mode_ok else G.Symbol("all-invalid-session-modes",minimum=4)
  gradient=G.Symbol("all-valid-gradient-modes",maximum=1)if gradient_ok else G.Symbol("all-invalid-gradient-modes",minimum=2)
  cases.append(("live-dtype"+str(dtype)+"-mode"+str(mode_ok)+"-gradient"+str(gradient_ok),0,G.Symbol("whole-live-owner-length",minimum=139264),dtype,mode,gradient,0 if mode_ok and gradient_ok else 7))
 for dtype in(G.Symbol("all-invalid-defaults-between",minimum=1,maximum=3),G.Symbol("all-invalid-defaults-above",minimum=5)):
  cases.append(("old-invalid-default-"+repr(dtype),0,G.Symbol("whole-live-owner-length",minimum=139264),dtype,None,None,7))
 for label,result,length,dtype,mode,gradient,wanted in cases:
  calls=[];reads=[]
  def old(args):need(args==(state,),"one complete old state");calls.append(args);return result
  def getw(args):
   need(args[0]==state and dtype is not None,"same actual live owner")
   offset=args[1];need(offset in(4064,4072,4080,4088),"all actual read fields explicit")
   if offset in(4064,4080):need(mode is not None and gradient is not None,"invalid original default does not read new mode fields")
   reads.append(offset);return{4064:mode,4072:dtype,4080:gradient,4088:0}[offset]
  vm=G.GuardVM(bodies,readers={"getw":getw},delegates={alias:old},inline={"state_header","default_scalar_previous_state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid"})
  vm.buffer_lengths={state:length};got=vm.run("state_header",(state,))
  expected=result if wanted=="inherited"else wanted
  need(got==expected and calls==[(state,)],"entire current return and exactly one old checker invocation")
  need(reads==([]if dtype is None else[4088,4072]if mode is None else[4088,4072,4064,4080]),"complete exact physical field read order")
  rows.append(dict(partition=label,expected_result=repr(expected),actual_result=repr(got),read_offsets=reads,complete_evidence=vm.evidence()))
 return rows
def prove_modes(bodies,G):
 rows=_classes(bodies,G);need(len(rows)==12,"all original and new mode classes")
 original=bodies["state_header"]
 edits=[
  ('mode_limit:u64 = const() {"value":4}','mode_limit:u64 = const() {"value":5}'),
  ('gradient_limit:u64 = const() {"value":2}','gradient_limit:u64 = const() {"value":3}'),
  ('mode_at:u64 = const() {"value":4064}','mode_at:u64 = const() {"value":4065}'),
  ('gradient_mode_at:u64 = const() {"value":4080}','gradient_mode_at:u64 = const() {"value":4081}'),
  ('settings_valid:bool = bool.and(mode_valid,gradient_valid)','settings_valid:bool = bool.or(mode_valid,gradient_valid)'),
  ('branch good size(s) previous(inherited)','branch good previous(inherited) size(s)')]
 controls=[]
 for before,after in edits:
  a,b=before.encode(),after.encode();need(original.count(a)==1,"unique complete negative control")
  changed=original.replace(a,b,1);mutated=dict(bodies);mutated["state_header"]=changed
  try:_classes(mutated,G)
  except Exception as error:controls.append(dict(before=before,after=after,rejected=True,error=dict(type=type(error).__name__,message=str(error)),whole_inverse_exact=changed.replace(b,a,1)==original))
  else:raise ValueError("new semantic control accepted "+before)
 return dict(status="PASS_ALL_ORIGINAL_AND_CURRENT_MODE_HEADER_SOURCE_CLASSES",cases=len(rows),rows=rows,additional_negative_controls=controls,original_nonzero_errors_and_empty_owner_unrestricted=True,original_live_family_word=0,original_default_scalar_dtypes=[0,4],current_additional_live_preconditions={"4064":[0,3],"4080":[0,1]},new_mode_fields_read_from_actual_full_owner_required=True,complete_original_raw_physical_gate_still_required=True,writes_or_allocations=False,whole_original_guard_inverse=G.complete_source_inverse,native_executed=False,numerical_qualification=False)
