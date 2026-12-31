"""Prepare the exact c8fd whole-query SSA controller; no model execution or I/O."""
import hashlib,json,re
TARGET="native_f32_graph_external_owner_r46_v1"
RUNTIME={'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}
ORIGINAL_MODEL={"bytes":51758,"sha256":"e4741d685ec559af3b0444942a28c562a7f210c716c1c214ec09b78ebcf051c1"}
CURRENT_MODEL={'bytes': 51758, 'sha256': '28ff54273ffb0c0e72bd6ff859bbf08c7bf163fbbecee08b6882cc2af0b393b0'}
ORIGINAL_PREFIX={"bytes":38652,"sha256":"f496be158c18d81a2a1260c31d2746f4988153828f4c601b082d651c98e2ef60"}
BEFORE={"bytes":12943,"sha256":"3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7"}
AFTER={"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"}
DERIVATION={"bytes":10803,"sha256":"72855db109c4fff62f16fdc7500f5af6e306d03036ed7e195ad662ef6d37dcbf"}
CURRENT_COUNTS=(4470, 44441, 210404)
BEFORE_COUNTS=(4470, 44438, 210404)
CALL=re.compile(rb'^  .* = call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}$',re.M)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"whole immutable bytes")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 out={}
 for k,v in rows:
  need(k not in out,"duplicate JSON key");out[k]=v
 return out
def exact(raw,before,after,label):
 need(type(raw)is bytes and type(before)is bytes and type(after)is bytes,"complete byte edit")
 need(before and before!=after and raw.count(before)==1,"unique preimage: "+label)
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"whole inverse: "+label)
 return result
def calls(body):
 rows=CALL.findall(body)
 need(sum(b" = call("in line for line in body.splitlines())==len(rows),"every full call instruction")
 return {v.decode("ascii")for v in rows}
def closure(parsed,root):
 definitions=parsed["definitions"];names=set(definitions);pending=[root];seen=set()
 while pending:
  n=pending.pop()
  if n in seen:continue
  need(n in names and n in parsed["signatures"]and n in parsed["calls"],"complete defined closure: "+n)
  seen.add(n);actual=calls(definitions[n])
  need(actual==set(parsed["calls"][n]),"parser/full-body call agreement: "+n)
  need(actual<=names,"no missing/external closure body: "+n)
  pending.extend(sorted(actual-seen))
 return sorted(seen)
def graph_rows(parsed,names):
 rows={}
 for n in names:
  raw=parsed["definitions"][n];header=raw.splitlines()[0]
  need(header.startswith(("fn "+n+"(").encode())and raw.endswith(b"end\n"),"whole named function")
  rows[n]=dict(body=pin(raw),header_utf8=header.decode("ascii"),calls=sorted(calls(raw)))
 return rows
def derive(original_model,current_runtime,current_parsed,before,after,derivation,expected_closure_rows):
 """current_parsed is SOURCE's complete original-parser result.
 The generated main independently parses its entire current-derived baseline.
 expected_closure_rows is a separately frozen current graph, not an old model.
 """
 need(pin(original_model)==ORIGINAL_MODEL and pin(current_runtime)==RUNTIME,"fixed controller/c8fd runtime")
 need(pin(before)==BEFORE and pin(after)==AFTER and pin(derivation)==DERIVATION,"exact twelve-step relation")
 need(len(current_parsed["definitions"])==CURRENT_COUNTS[0]
  and(current_parsed["blocks"],current_parsed["instructions"])==CURRENT_COUNTS[1:],"actual4470/44441/210404")
 need(set(current_parsed["definitions"])==set(current_parsed["signatures"])==set(current_parsed["calls"]),
  "all current defined ABIs and call sets")
 need(current_parsed["definitions"][TARGET]==after,"actual current target")
 document=json.loads(derivation,object_pairs_hook=unique)
 need(len(document["edits"])==12,"all original twelve changes")
 transformed=before
 for e in document["edits"]:transformed=exact(transformed,e["before"].encode(),e["after"].encode(),e["label"])
 need(transformed==after,"twelve-step forward")
 for e in reversed(document["edits"]):transformed=exact(transformed,e["after"].encode(),e["before"].encode(),e["label"])
 need(transformed==before,"twelve-step inverse")
 need(before.splitlines()[0]==after.splitlines()[0]and calls(before)==calls(after),"whole target ABI/callee set")
 baseline=exact(current_runtime,after,before,"only current target reverted")
 need(len(baseline)==15696602,"complete current baseline size")
 names=closure(current_parsed,TARGET);rows=graph_rows(current_parsed,names)
 need(len(names)==395,"actual complete current395 closure")
 need(type(expected_closure_rows)is dict and rows==expected_closure_rows,
  "whole current closure names/body pins/headers/edges equal frozen graph")
 edits=[
  ("exact current full population",
   b'require(len(definitions) == 4461, "full runtime population changed")',
   b'require(len(definitions) == 4470, "full runtime population changed")'),
  ("exact current target-before full shape",
   b'require(parsed["blocks"] == 44269 and parsed["instructions"] == 211637, "runtime shape")',
   b'require(parsed["blocks"] == 44438 and parsed["instructions"] == 210404, "runtime shape")'),
  ("exact current complete static callee population",
   b'require(len(closure) == 390, "original static callee closure changed")',
   ('require(len(closure) == '+str(len(names))+', "original static callee closure changed")').encode())]
 output=original_model;inverse=[]
 for label,old,new in edits:
  if old==new:
   need(output.count(old)==1,"unchanged unique closure-count anchor")
   inverse.append(dict(label=label,unchanged=True,text_utf8=old.decode()));continue
  prior=output;offset=output.index(old)if output.count(old)==1 else -1
  output=exact(output,old,new,label)
  inverse.append(dict(label=label,unchanged=False,offset=offset,before_utf8=old.decode(),after_utf8=new.decode(),
   whole_before=pin(prior),whole_after=pin(output)))
 restored=output
 for e in reversed(inverse):
  if not e["unchanged"]:restored=exact(restored,e["after_utf8"].encode(),e["before_utf8"].encode(),e["label"])
 need(restored==original_model,"whole generated model inverse")
 need(pin(output)==CURRENT_MODEL,"exact derived current whole SSA controller")
 prefix=original_model[:ORIGINAL_PREFIX["bytes"]]
 need(pin(prefix)==ORIGINAL_PREFIX and output[:len(prefix)]==prefix,"all original VM/fixture/case/tail/mutant callables")
 baseline_rows={n:dict(r)for n,r in rows.items()}
 baseline_rows[TARGET]=dict(rows[TARGET],body=BEFORE)
 return dict(baseline_bytes=baseline,model_bytes=output,proof=dict(
  schema="r54.c8fd.current-query-whole-ssa-controller-derivation.v1",
  status="PREPARED_COMPLETE_SOURCE_BOUND_CONTROLLER_NOT_EXECUTED",
  current_runtime=pin(current_runtime),baseline_runtime=pin(baseline),
  current_counts=list(CURRENT_COUNTS),baseline_counts=list(BEFORE_COUNTS),
  function_inverse=dict(before=BEFORE,after=AFTER,derivation=DERIVATION,steps=12,whole_forward_and_inverse=True),
  only_page_cursor_target_reverted=True,all_other_current_source_bytes_preserved=True,
  complete_current_closure=rows,current_closure_count=len(names),current_baseline_closure=baseline_rows,
  baseline_full_original_parser_execution_pending=True,
  original_model=ORIGINAL_MODEL,current_model=pin(output),
  whole_model_inverse=dict(before=dict(ORIGINAL_MODEL,whole_utf8=original_model.decode()),
   after=dict(pin(output),whole_utf8=output.decode()),edits=inverse),
  entire_original_callable_prefix=ORIGINAL_PREFIX,
  original_populations=dict(cases=67,descriptors=65535,page_tails=256,reader_calibrations=822,dptr_calibrations=117,mutants=6),
  original_all_case_assertions_and_VM_unchanged=True,
  original_all_main_predicates_except_exact_source_identity_unchanged=True,
  all_verifier_callables_original=False,model_executed=False,SOURCE_executed=False,native_executed=False,compiler_executed=False,
  full_SOURCE_admission=None,native_qualification=None,
  outer_source_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648)))
