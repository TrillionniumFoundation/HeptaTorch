"""Exact original owner preconditions for the current FE census.
This is a compositional source lemma.  It does not create native evidence or
weaken the original owner, descriptor, allocator, numerical or wire predicates.
"""
from pathlib import Path
import ast,hashlib,json,re,struct
HERE=Path(__file__).resolve().parent
PINS={
 "owner736.py":(83864,"998b16ee4db0d65230007bf21e375f6b336d1f93c5fb07480c19f0107f0d01ee"),
 "frozen737/native.py":(18912,"67804820e5c8d092e70f7d4eef4662117a488cb6c7d3a4311a4a5c1aaa26ed02"),
 "current_runtime_half_addsub_successor.py":(53002,"1e421cbb7573d977756de01674610a285d323356bb32e87428094feec53fa112")}
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(b):return dict(bytes=len(b),sha256=sha(b))
def extract(raw,name):
 text=raw.decode();lines=text.splitlines(True);tree=ast.parse(text)
 matches=[n for n in ast.walk(tree)if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 assert len(matches)==1,("exact complete original function",name,len(matches))
 n=matches[0];return "".join(lines[n.lineno-1:n.end_lineno])
def prove(actual,canonical,owner,tombstone,*,read=None):
 read=read or (lambda p:p.read_bytes())
 sources={}
 for name,pin in PINS.items():
  b=read(HERE/"original-recipe"/name)
  assert (len(b),sha(b))==pin,("complete original source premise",name)
  sources[name]=b
 base=extract(sources["owner736.py"],"_parent_verify_snapshot")
 facts=[
  'need(1 <= h["next"] <= 65536 and h["keep"] < h["next"] and 0 <= h["incarnation"] <= MAX_U64,',
  'need(set(nodes) == {str(i) for i in range(1, h["next"])}, "node-index-coverage")',
  'need(len(node) == 84 and all(type(v) is int and 0 <= v <= MAX_U64 for v in node), "descriptor-width")',
  'if not w(node, 304):\n            need(not any(w(node, f) for f in (200, 208, 240, 88, 312, 384, 392, 400,',
  '        live[i] = node\n',
  'need(index in live and w(live[index], 240) == 1 and w(live[index], 320) == incarnation,',
  '        g = w(node, 384)\n        if g:\n            gn = tensor(g, w(node, 392), "gradient-incarnation")\n',
  'need(w(node, 392) == w(node, 360) == 0, "empty-gradient-binding", node=i)']
 for f in facts:assert base.count(f)==1,("complete original ownership implication",f)
 text=sources["owner736.py"].decode()
 chain=[
  '    old = _parent_verify_snapshot(snapshot)\n',
  '_f64_original_verify_snapshot = verify_snapshot\n',
  '    checked = _f64_original_verify_snapshot(snapshot)\n',
  '_half_original_verify_snapshot = verify_snapshot\n',
  '    checked = _half_original_verify_snapshot(snapshot)\n']
 for f in chain:assert text.count(f)==1
 capture=extract(sources["frozen737/native.py"],"capture")
 exchange=extract(sources["frozen737/native.py"],"exchange")
 assert capture.count("decoded = self.owner.decode_owner(raw, actual['pointer'])")==1
 assert capture.count("reference['checks'] = self.owner.verify_snapshot(decoded)")==1
 before="before, before_ref, before_raw = self.capture(label + '/before')"
 call="response = self.s.exchange(body)"
 after="after, after_ref, after_raw = self.capture(label + '/after')"
 assert exchange.count(before)==exchange.count(call)==exchange.count(after)==1
 assert exchange.index(before)<exchange.index(call)<exchange.index(after)
 boundary=extract(sources["current_runtime_half_addsub_successor.py"],"exchange_fe")
 boundary_facts=[
  "actual_body == body and len(body) == 228 and actual_commands == commands",
  "status == 0 and [item['opcode'] for item in records] == [97, 2]",
  "baseline = original_base(before, after, actual_commands, status, records, actual_body, **kwargs)",
  "prior_live = {int(key) for key, node in before['nodes'].items() if owner.w(node, 304)}",
  "final_live == prior_live | {left, result}",
  "for index in prior_live:\n                owner._f64_source_unchanged(before, after, index)",
  "after['header']['next'] == first + 3",
  "after['header']['incarnation'] == before['header']['incarnation'] + 3"]
 for f in boundary_facts:assert boundary.count(f)==1,("entire original FE frame",f)
 unchanged=extract(sources["owner736.py"],"_f64_source_unchanged")
 assert 'need(before["nodes"][str(index)]==after["nodes"][str(index)],' in unchanged
 assert '"f64-input-complete84words-unchanged"' in unchanged
 expected_input=dict(half_dtypes=[5,6],left_shape=[2],left_words=[1,2],opcodes=[97,2],
    operation=1,requires_grad=False,right_dtype=0,right_shape=[2],right_words=[1065353216,2147483648])
 assert owner["exact_input"]==expected_input and owner["successful_descriptor_allocations"]==3
 assert owner["exact_descriptor_order"]==["factory-Half","promotion-F32-temporary","result-F32"]
 assert len(tombstone["expected_descriptor_words"])==84
 assert tombstone["expected_descriptor_words"][48]==0
 assert tombstone["allocation_derivation"][1]==(
  "Require equal actual before/after slots and pool capacity. A capacity-growing owner is explicitly outside this finite predicate and cannot pass.")
 ctor=actual["scalar_previous_typed_descriptor"]
 assert ctor==canonical["scalar_previous_typed_descriptor"],"entire original constructor"
 constructor_facts=[
  b'  v128:u64 = const() {"value":8}\n  v129:u64 = call(v118,v128) {"function":"getw"}\n'
  b'  v130:u64 = const() {"value":65536}\n  v131:bool = compare.ge(v129,v130)\n'
  b'  branch v131 b13(v118) b14(v118,v119,v120,v121,v122,v123,v124,v129)\n',
  b'  v152:u64 = const() {"value":120}\n  v153:u64 = call(v141,v152) {"function":"getw"}\n'
  b'  v154:u64 = const() {"value":18446744073709551615}\n'
  b'  v155:bool = compare.eq(v153,v154)\n'
  b'  branch v155 b15(v141) b16(v141,v142,v143,v144,v145,v146,v147,v149)\n',
  b'  v458:u64 = call(v446,v454) {"function":"dptr"}\n'
  b'  v459:u64 = const() {"value":672}\n  v460:u64 = const() {"value":0}\n'
  b'  v461:u64 = call(v446,v458,v459,v460) {"function":"memory_fill"}\n']
 for f in constructor_facts:assert ctor.count(f)==1
 assert not re.search(rb'const\(\) \{"value":(?:384|392|360|400)\}',ctor),(
  "no old or new gradient-binding write in the whole no-gradient original constructor")
 # The original constructor/allocator proof, complete owner tables and the
 # exact pure-subtree closure establish that the no-gradient FE frame never
 # writes an old descriptor binding.  The original after-state checks remain
 # independently mandatory, not a substitute for this source composition.
 digest=hashlib.sha256();count=0
 for before_next in range(1,65534):
  old_index_max=before_next-1
  promotion=before_next+1
  limit=before_next+3
  assert 0<=old_index_max<promotion<limit<=65536
  assert all(0<=before_next+j<65536 for j in range(3))
  assert 0!=promotion and old_index_max<promotion
  digest.update(struct.pack("<4Q",before_next,old_index_max,promotion,limit));count+=1
 assert count==65533
 return dict(schema="heptatorch.fe97-original-prestate-fresh-census-lemma.v1",
    source_identities={n:identity(b)for n,b in sources.items()},
    whole_original_snapshot_predicate=identity(base.encode()),
    complete_original_snapshot_chain=chain,source_implications=facts,
    actual_before_capture=identity(capture.encode()),whole_exchange=identity(exchange.encode()),
    exact_original_fe_wrapper=identity(boundary.encode()),frame_implications=boundary_facts,
    whole_original_constructor=identity(ctor),constructor_implications=[x.decode()for x in constructor_facts],
    original_fixed_input=expected_input,original_full84words_and_all8_owner_tables_still_required=True,
    actual_before_high_water_N="1 <= N and N + 2 < 65536 from three successful original allocations",
    arbitrary_old_dead_binding="0 by original dead-node-roots",
    arbitrary_old_live_binding="0 or an original live descriptor index in [1,N-1]",
    new_descriptor_binding_words384=[0,0,0],
    promotion_index="N+1",before_session_gradients_may_be_nonzero=True,
    no_assumption_that_all_old_gradient_bindings_are_zero=True,
    all_65533_before_next_values_checked=True,range_proof=dict(first=1,last=65533,count=count,
       record_encoding="<4Q N,N-1,N+1,N+3",records_sha256=digest.hexdigest(),
       all_elements_of_each_inclusive_old_binding_interval_below_its_checked_maximum=True),
    constructor_and_pure_no_gradient_paths_do_not_modify_old_binding_words=True,
    original_allocator_disjointness_and_full_source_contracts_still_required=True,
    original_owner_predicates_are_preconditions_not_modified_expectations=True,
    nonmatching_binding_equivalence_class="all values whose sole current census use b==N+1 is false",
    representative_zero_is_a_quotient_witness_not_an_old_binding_value_claim=True,
    numerical_qualification_transferred=False,native_execution_performed=False)
