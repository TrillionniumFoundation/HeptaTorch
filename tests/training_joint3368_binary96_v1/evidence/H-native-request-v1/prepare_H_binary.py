#!/usr/bin/env python3
"""Derive the whole successful3271 controller; preserve every numeric/resource predicate."""
import ast,hashlib,json
from pathlib import Path
BASE=Path('/tmp/HeptaTorch-training-joint3368-shared-source-v1')
R=BASE/'repository-v2';P=R/'tests/training_joint3368_binary96_v1';S=R/'tests/training_joint3368_shared_v1'
OLD=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/H-binary-request-v2')
OUT=BASE/'H-binary-request-v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def raw(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'entire prepared source unchanged')
 else:
  with p.open('xb') as f:f.write(b)
def apply(source,edits):
 text=source.decode()
 for a,b,n in edits:need(text.count(a)==n and b not in text,'whole controller forward cardinality '+a[:90]);text=text.replace(a,b)
 inverse=text
 for a,b,n in reversed(edits):need(inverse.count(b)==n,'whole controller inverse cardinality '+b[:90]);inverse=inverse.replace(b,a)
 need(inverse.encode()==source,'complete original successful3271 controller')
 return text.encode(),dict(original=pin(source),effective=pin(text.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
old=(OLD/'H-union-binary-controller-v2.py').read_bytes()
need(pin(old)==dict(bytes=10421,sha256='82255c638869500e59af081d3dca0499327531f2cf27095fae042e880f8506e2'),'actual succeeded3da5 controller identity')
consumer=json.loads((P/'source-lock.json').read_bytes());shared=json.loads((S/'source-lock.json').read_bytes());contract=json.loads((S/'cold-contract.json').read_bytes());profile=json.loads((S/'execution-lock.json').read_bytes())
gate=dict(consumer['frozen_sources']);binding={str((S/n).relative_to(R)):w for n,w in shared['own_sources'].items()};binding.update(shared['admission_sources']);binding[str((S/'source-lock.json').relative_to(R))]=pin((S/'source-lock.json').read_bytes());binding.update({str((P/n).relative_to(R)):w for n,w in consumer['own_pins'].items()});binding[str((P/'source-lock.json').relative_to(R))]=pin((P/'source-lock.json').read_bytes())
reader=dict(contract['cold_source_inputs']);reader['tools/current_runtime/f64_training_joint3368_cold_v1/build-inputs-lock.json']=contract['cold_source_lock_pin']
need(len(gate)==277 and len(binding)==39 and len(reader)==5,'entire original/new gate and exact actual cold-producer inventories')
edits=[
 ("H-union-binary-spec-v2.json","H-joint-binary-spec-v1.json",1),
 ("P=D/'tests/training_rankn3271_binary96_v2'","P=D/'tests/training_joint3368_binary96_v1'",1),
 ("heptatorch.training-rankn3271.binary96.complete-controller-resource.v2","heptatorch.training-joint3368.binary96.complete-controller-resource.v1",1),
 ("heptatorch.training-rankn3271.binary96.complete-H-gate-attempt.v2","heptatorch.training-joint3368.binary96.complete-H-gate-attempt.v1",1),
 ("len(gate_restore)==261 and len(build_restore)==309","len(gate_restore)==277 and len(build_restore)==5",1),
 ("len(binding_restore)==16","len(binding_restore)==39",1),
 ("pair['functions']==3271 and pair['math_profile']=='avx2_ha'","pair['functions']==3368 and pair['schema']=='heptatorch.training-joint3368.paired-cold.v1' and pair['complete_frozen_builder_copies'] is True and pair['complete_products_and_reports_reread_after_both_builds'] is True and pair['parent_producers_regenerated_here'] is False",1),
 ("complete original actual3271 paired execution; the shared root reader independently rereads all original parents and every process","complete actual3368 dense pair; the shared reader rereads the entire separate source proof, three full parents, original builder and every process; their producers were not rerun here",1),
 ("heptatorch.training-rankn3271.observed-pair.v1","heptatorch.training-joint3368.observed-pair.v1",1),
 ("original complete3271 root admission schema","original complete3368 root admission schema",1),
 ("observed['functions']==3271","observed['functions']==3368",1),
 ("PASS_COMPLETE_TRAINING_RANKN3271_BINARY96_NATIVE_AND_FULL_RAW_REPLAY","PASS_COMPLETE_TRAINING_JOINT3368_BINARY96_NATIVE_AND_FULL_RAW_REPLAY",1),
 ("FAIL_COMPLETE_TRAINING_RANKN3271_BINARY96_ATTEMPT_RETAINED","FAIL_COMPLETE_TRAINING_JOINT3368_BINARY96_ATTEMPT_RETAINED",1),
 ]
code,inverse=apply(old,edits);compile(code,'whole-current3368-controller','exec',dont_inherit=True,optimize=0)
def funcs(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(old),funcs(code)
unchanged=tuple(n for n in a if n!='profile');need(all(a[n]==b[n] for n in unchanged),'every original process, restore, complete input and execution function unchanged')
need(b['profile'].replace('heptatorch.training-joint3368.binary96.complete-controller-resource.v1','heptatorch.training-rankn3271.binary96.complete-controller-resource.v2')==a['profile'],'every original startup/reserve/cap/timeout literal unchanged')
spec=dict(schema='heptatorch.training-joint3368.binary96.full-H-attempt-inputs.v1',group='/tmp/HeptaTorch-training-joint3368-binary96-native-and-replay-v1',gate_root='/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch',build_root='/tmp/HeptaTorch-training-joint3368-paired-H-v1',source_ref='33387f2b343cb25b87e4de36763b837abc3ae29f',source_prefix='',binding_source_ref='33387f2b343cb25b87e4de36763b837abc3ae29f',build_source_ref='4a515477c9326b9a9fe6c57d26d21d54bfc4625b',gate_inputs=gate,binding_inputs=binding,reader_build_inputs=reader,reference='/tmp/HeptaTorch-f64-binary-ad-reference-v1/reference',execution_lock_path='/tmp/HeptaTorch-training-joint3368-observed-pair-v1/readback/execution-lock.json',execution_lock=pin((S/'execution-lock.json').read_bytes()),source=profile['source'],native=profile['native'],paired_report=profile['paired_report'],new_cold_or_Torch_executed=False)
put(OUT/'H-joint-binary-controller-v1.py',code);put(OUT/'H-joint-binary-spec-v1.json',raw(spec));put(OUT/'basis-controller3271-v2.py',old);put(OUT/'controller-inverse.json',raw(inverse))
summary=dict(status='PASS_WHOLE_CURRENT3368_CONTROLLER_PREPARATION_ONLY',whole_inverse_edits=len(edits),whole_original_functions_unchanged=list(unchanged),original_resource_profile_all_numbers_unchanged=True,gate_inputs=len(gate),binding_inputs=len(binding),actual_cold_producer_inputs=len(reader),original_observed_profile_math_predicate_unchanged=True,paired_schema_has_no_math_profile_field=True,source_reference_native_pure_not_executed=True)
put(OUT/'preparation.json',raw(summary));print(json.dumps(summary,sort_keys=True))
