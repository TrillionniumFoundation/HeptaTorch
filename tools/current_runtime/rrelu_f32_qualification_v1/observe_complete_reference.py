#!/usr/bin/env python3
"""Freeze complete RReLU physical, RNG, SavedTensor and resource references."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main(args):
 assert sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert 'torch'not in sys.modules and Path.cwd()==ROOT and sha(Path(__file__).read_bytes())==args.expected_checker_sha256
 raw=(HERE/'reference-input-contract.json').read_bytes();assert sha(raw)==args.expected_contract_sha256;contract=json.loads(raw)
 for name,digest in contract['local_inputs'].items():assert sha((HERE/name).read_bytes())==digest,name
 p=HERE/'common.py';spec=importlib.util.spec_from_file_location('rrelu_complete_reference_common',p);common=importlib.util.module_from_spec(spec);exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),common.__dict__)
 common.runtime_guard();assert contract['shared_sources']==common.FIXED
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/'NO_BYTECODE_CACHE';sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output)
 for name,digest in contract['local_inputs'].items():bind(HERE/name,digest)
 bind(HERE/'reference-input-contract.json',args.expected_contract_sha256)
 local={n:common.load(HERE/(n+'.py'),'rrelu_complete_reference_'+n,contract['local_inputs'][n+'.py'])for n in('cases','reference_gate','reference_controls','reference_study','tensor_reference_helpers')}
 cases,gate,controls,study,helper=[local[n]for n in('cases','reference_gate','reference_controls','reference_study','tensor_reference_helpers')]
 frozen={n:json.loads(bind(args.reference_directory/n,d))for n,d in contract['original_reference'].items()}
 assert frozen['cases.json']==cases.original_specifications()and len(frozen['observations.json'])==frozen['report.json']['cases']==1826
 rows,rejections=cases.cases(),cases.rejection_cases();assert cases.summary()==contract['matrix']and cases.digest(rows)==contract['cases_sha256']and cases.digest(rejections)==contract['rejections_sha256']and cases.digest(controls.specifications())==contract['lifecycle_specifications_sha256']
 observations=frozen['observations.json'];used=set()
 for row in rows:
  i=row['original_index'];assert i not in used and observations[i]['status']=='OBSERVED_SUCCESS';used.add(i)
 for row in rejections:
  if not row['reference_parity_claimed']:continue
  i=row['original_index'];assert i not in used and observations[i]['status']=='OBSERVED_REFERENCE_REFUSAL';used.add(i)
 assert used==set(range(1826))
 strict=common.load(ROOT/'tools/current_runtime/parameterized_elu_layout_f32/qualify.py','rrelu_complete_reference_strict',common.STRICT)
 custody=common.load(ROOT/'tests/pinned_reference_custody.py','rrelu_complete_reference_custody',common.CUSTODY)
 q=common.load(ROOT/'tools/current_runtime/empty_saved_view_lifetime/qualify.py','rrelu_complete_reference_inventory',common.HELPERS)
 bind(ROOT/'tests/pytorch_oracle.py',strict.ORACLE);bind(ROOT/'compatibility/pytorch-oracle-lock.json',strict.LOCK)
 for path,data in q.witness.source_inventory([common,strict,custody,q,*local.values(),*list(sys.modules.values())]).items():assert bind(path,sha(data))==data
 common.dump(args.output/'source-input-manifest.json',sources);common.dump(args.output/'cases-input.json',rows);common.dump(args.output/'rejections-input.json',rejections);common.dump(args.output/'lifecycle-input.json',controls.specifications())
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);completed=0
 try:
  with args.oracle_lock.open('a+b')as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output);assert torch.backends.mkldnn.enabled is False
   with(args.output/'expected-main.jsonl').open('x')as output:
    for row in rows:
     observed=gate.observe(torch,strict,row,study,helper,observations[row['original_index']]);gate.verify_frozen_reference(observed,row,observations[row['original_index']]);output.write(json.dumps(observed,sort_keys=True,allow_nan=False)+'\n');completed+=1
     if completed%128==0:output.flush();strict.progress(args.output,'complete-rrelu-reference',completed=completed,total=1754)
   refusal=gate.observe_rejections(torch,strict,rejections,study,helper,observations);common.dump(args.output/'rejection-reference.json',refusal)
   lifecycle=controls.observe_lifecycle(torch,strict,gate);common.dump(args.output/'lifecycle-reference.json',lifecycle)
   pressure={}
   for training in(False,True):pressure['training'if training else'inference']={direction:controls.resource_reference(torch,strict,gate,training,direction)for direction in('forward','backward')}
   common.dump(args.output/'resource-references.json',pressure);receipt=strict.finish_oracle(state,args.output)
  assert completed==1754 and len(refusal)==100 and len(lifecycle)==116
  for name,digest in contract['local_inputs'].items():assert bind(HERE/name,digest)==(HERE/name).read_bytes()
  for name,digest in contract['original_reference'].items():bind(args.reference_directory/name,digest)
  outputs={name:sha((args.output/name).read_bytes())for name in('expected-main.jsonl','rejection-reference.json','lifecycle-reference.json','resource-references.json')}
  result=dict(schema='heptatorch.rrelu-complete-reference.v1',status='PASS_REFERENCE_ONLY_COMPLETE_RNG_WORDS_PHYSICAL_LEAF_REPEAT_LIFETIME_AND_RESOURCE',original_frozen_reference_cases=1826,original_success_cases=1754,original_refusals=72,explicit_non_F32_boundaries=22,explicit_invalid_mode_boundaries=6,rejection_cases=100,successful_matrix_first_backwards=1754,successful_matrix_repeat_backwards=1754,lifecycle_cases=116,resource_reference_cases=4,complete_5056_byte_rng_states=True,exact_saved_training_noise_words=True,inference_uninitialized_noise_words_not_compared=True,all_original_observations_unchanged=True,exact_raw_F32_words=True,all_inputs_unchanged=True,mkldnn_enabled=False,native_executed=False,compiler_executed=False,native_numerical_qualification=False,reference_custody=receipt,reference_contract_sha256=args.expected_contract_sha256,checker_sha256=args.expected_checker_sha256,output_sha256=outputs)
  common.dump(args.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=None
  if'wheel'in state:
   try:cleanup=strict.finish_oracle(state,args.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(args.output/'failure.json',dict(status='FAIL_COMPLETE_RRELU_REFERENCE_ONLY',traceback=error,completed_cases=completed,final_custody=cleanup,native_executed=False));raise
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 for name in('reference-directory','oracle-lock','output'):parser.add_argument('--'+name,type=lambda v:Path(v).resolve(),required=True)
 for name in('expected-checker-sha256','expected-contract-sha256'):parser.add_argument('--'+name,required=True)
 main(parser.parse_args())
