"""Derive a targeted invocation of the unchanged original32 case30 mutation."""
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
before=(ROOT/'RUN_MACHINE_ARCHIVE_REPLAY.py').read_bytes()
raw=before
edits=[]
def replace(old,new):
 global raw
 old=old.encode();new=new.encode();assert raw.count(old)==1
 at=raw.index(old);prior=raw;raw=raw[:at]+new+raw[at+len(old):]
 edits.append(dict(offset=at,before=pin(prior),after=pin(raw),old=old.decode(),new=new.decode()))
replace("OUT=ROOT/'machine-archive-replay-v1'", "OUT=ROOT/'original30-exact-machine-actual-v1'")
replace("schema='heptatorch.current110.source147.original32-ci-machine-actual-replay.v1'", "schema='heptatorch.current110.source147.original30-exact-machine-actual.v1'")
replace("ROOT/'machine-archive-replay-v1/CI_MACHINE_INPUTS.json'", "ROOT/'original30-exact-machine-actual-v1/CI_MACHINE_INPUTS.json'")
start=raw.index(b"  guard=X.NoEffects()\n")
end=raw.index(b"  stable_zip_pin();z.close();report['status']=",start)
old=raw[start:end].decode()
new='''  # This is a targeted real-machine regression.  The minimal SC shell is a
  # preparation fixture; it is never passed off as a full SOURCE positive.
  scraw=enc(dict(machine_request=request))
  scrow=row(OUT/'MACHINE_ONLY_CONTEXT.json',scraw)
  add(scrow['path'],scraw,'explicit machine-only test context, no SOURCE success')
  G=X.Graph(read,{actual['machine_proof']['compressed']['path']:actual['machine_proof']['compressed']},scrow,[],{})
  C=object.__new__(X.Context);C.g=G;C.request=dict(source_contract=scrow)
  C.scrow=scrow;C.SC=json.loads(scraw);C.R={}
  original_plan=(ROOT/'prepared-v2/ORIGINAL_PLAN.json').read_bytes()
  need(pin(original_plan)==X.PLAN,'entire original32 plan')
  v,unused=X.prepare_case(30,C)
  target=actual['machine_proof']['compressed']
  before_kind,before_doc,before_pin=X.decode_document(target['path'],G.original(target),True)
  after_kind,after_doc,after_pin=X.decode_document(target['path'],v.fault['raw'],True)
  paths=before_doc['complete_stack']['per_function_path_bytes'];name=sorted(paths)[0]
  expected=json.loads(json.dumps(before_doc));expected['complete_stack']['per_function_path_bytes'][name]+=8
  need(before_kind==after_kind=='zlib' and after_doc==expected,
       'exact original30 single integral stack path plus8; all remaining fields unchanged')
  need(v.fault['phase']=='verify_machine_only' and v.fault['require_machine']is True,
       'unchanged original30 late-machine fault boundary')
  proof_events.clear();fault_events.clear();guard=X.NoEffects();error=None
  with guard:
   try:M.verify_machine_only(v.reader,request)
   except(AssertionError,ValueError,FileNotFoundError)as e:error=X.error_record(e)
  need(error is not None and X.refusal_matches(30,error,v),
       'original exact30 refusal_matches accepts its genuine expected machine refusal')
  need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),
       'no write, process, stdout or stderr attempt under original NoEffects')
  need(v.fault_events and all(e['all64_machine_recomputed']for e in v.fault_events),
       'all64 complete object/stack/link recomputation precedes every mutated proof read')
  proof=v.proof();proofraw=enc(proof);(OUT/'COMPLETE_ORIGINAL30_MUTATION_PROOF.json').write_bytes(proofraw)
  report['controls'].append(dict(name='unchanged_original30_single_stack_path_plus8',
   status='PASS_EXPECTED_ORIGINAL_REFUSAL',original_control=json.loads(original_plan)['controls'][29],
   original_plan=pin(original_plan),changed_name=name,before_path_bytes=paths[name],after_path_bytes=paths[name]+8,
   whole_decoded_before=before_pin,whole_decoded_after=after_pin,mutation_algorithm_unchanged=True,
   expected_stage=list(X.STAGES[30][0]),expected_message_fragments=list(X.STAGES[30][1]),
   actual_rejection=error,events=v.fault_events,complete_original_mutation_proof=row(OUT/'COMPLETE_ORIGINAL30_MUTATION_PROOF.json',proofraw)))
  report['executed_test_code']={
   'bridge':row(ROOT/'prepared-v2/CI_MACHINE_BINDING.py',mraw),
   'executor':row(ROOT/'prepared-v2/EXECUTOR.source147.py',xraw),
   'controller':row(Path(__file__),Path(__file__).read_bytes())}
  report['scope']='Exact original30 constructor, Variant, frame_chain, NoEffects and refusal_matches against actual whole CI bytes; not the full SOURCE/original32 execution.'
'''
replace(old,new)
replace("'PASS_COMPLETE_RECORDED_CI_MACHINE_AND_LATE_FAULT_REGRESSIONS_ONLY'", "'PASS_EXACT_ORIGINAL30_MACHINE_REGRESSION_ONLY'")
inverse=raw
for e in reversed(edits):
 assert pin(inverse)==e['after'];at=e['offset'];n=e['new'].encode();o=e['old'].encode()
 assert inverse[at:at+len(n)]==n
 inverse=inverse[:at]+o+inverse[at+len(n):];assert pin(inverse)==e['before']
assert inverse==before
(ROOT/'RUN_EXACT_ORIGINAL30_MACHINE.py').write_bytes(raw)
(ROOT/'RUN_EXACT_ORIGINAL30_MACHINE.inverse.json').write_bytes(enc(dict(schema='whole-source-inverse.v1',before=pin(before),after=pin(raw),before_utf8=before.decode(),after_utf8=raw.decode(),edits=edits)))
print(json.dumps(dict(controller=pin(raw),edits=len(edits))))
