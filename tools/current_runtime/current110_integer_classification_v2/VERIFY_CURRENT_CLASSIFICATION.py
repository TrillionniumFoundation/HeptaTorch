#!/usr/bin/env python3
"""Bind every original bounded classification model body to actual current110 source."""
import argparse,base64,hashlib,importlib.util,json,re,resource,signal,sys,time,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--prior',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),'fresh model output');resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 started=time.monotonic();cpu=time.process_time()
 expected={'hia_model.py':{'bytes':11982,'sha256':'2101c877048c468699138602f4811f780fa969a5c99c18f7bcb6bfa417464964'},'check_candidate.py':{'bytes':20547,'sha256':'9d4c1211e8d4e78e7cb66bfebd2138178bd9e65f085dead1bde532dce70509d3'},'MODEL_COMPLETE_INPUTS.json':{'bytes':30188,'sha256':'007fd21a2a5071841b14031233588c54ddc39ec549d0e2299116c28adeedba77'},'PATCH_WITH_WHOLE_INVERSES.json':{'bytes':125895,'sha256':'e6cad416853dfa81e2176d9974164cb44821c0365693974d039d4114f8fa7d65'},'COMPLETE_MODEL_RESULTS.zlib-envelope.json':{'bytes':34129,'sha256':'460d8e433e50c6f3ca88482e3d53cde05c39ca8134b34416c82c852e2463666a'}}
 controls={n:(a.prior/n).read_bytes()for n in expected}
 for n,b in controls.items():need(pin(b)==expected[n],'complete original control '+n)
 profile_raw=(a.source/'PROFILE.json').read_bytes();need(pin(profile_raw)=={'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'},'canonical profile')
 profile=json.loads(profile_raw);need(len(profile['files'])==110,'complete original110')
 files={}
 for n,want in profile['files'].items():
  b=(a.source/n).read_bytes();need(pin(b)==want,'complete current110 member '+n);files[n]=b
 runtime=files['source82/tools/current_runtime/source/runtime.hepta'];need(pin(runtime)=={'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'},'actual current aggregate')
 functions={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn ([^(]+)\([^\n]*\n.*?^end\n',runtime,re.M|re.S)}
 need(len(functions)==4470,'complete current4470')
 original=json.loads(controls['MODEL_COMPLETE_INPUTS.json']);patch=json.loads(controls['PATCH_WITH_WHOLE_INVERSES.json'])
 need(len(original)==22 and set(patch['functions'])=={'rankn_typed_classify_common_tensor','rankn_typed_classify_layout'},'complete original22 and exact2')
 before={n:v['text']for n,v in original.items()};after={}
 for n,v in original.items():
  need(pin(v['text'].encode())=={k:v[k]for k in ('bytes','sha256')},'complete historical body '+n)
  current=functions[n];want=patch['functions'][n]['after_utf8']if n in patch['functions']else v['text']
  need(current==want,'exact already integrated current body '+n);after[n]=current
 for n,row in patch['functions'].items():
  v=after[n].encode();need(row['before_utf8']==before[n],'exact historical selected body')
  for s in reversed(row['edits']):
   old=s['before_utf8'].encode();new=s['after_utf8'].encode();o=s['offset'];need(pin(v)==s['whole_after']and v[o:o+len(new)]==new,'complete prior reverse source step');v=v[:o]+old+v[o+len(new):];need(pin(v)==s['whole_before'],'complete prior reverse source digest')
  need(v.decode()==before[n],'whole historical body restored')
 H=module('hia_model',a.prior/'hia_model.py');C=module('original_classification_models',a.prior/'check_candidate.py')
 signatures={n:H.signature(v)for n,v in functions.items()}
 typed={n:{'before':H.validate(H.parse(before[n]),signatures),'after':H.validate(H.parse(after[n]),signatures)}for n in sorted(before)}
 result={'schema':'heptatorch.r54.smallint-classify.source-model.v1','status':'PASS_BOUNDED_SOURCE_MODEL_ONLY','patch':pin(controls['PATCH_WITH_WHOLE_INVERSES.json']),'complete_hia_bodies':len(before),'typed_cfg':typed,'admission':C.check_admission(before,after),'layout':C.check_layout(before,after),'all_integer_payload_value_independence':C.check_values(after),'full_dtype_read_closure':C.check_dtype_reads(after),'complete_common_suffix':C.check_common_suffix(before,after),'actual_hia_byte_fill':C.check_fill(after),'negative_mutants':C.check_mutants(before,after),'native_execution':False,'reference_execution':False,'full_upstream_contract':False}
 proof=enc(result);env=json.loads(controls['COMPLETE_MODEL_RESULTS.zlib-envelope.json']);packed=base64.b64decode(env['data'],validate=True);need(pin(packed)==env['compressed'],'whole previous packed model')
 d=zlib.decompressobj();prior=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(prior)==env['decoded'],'complete previous proof')
 need(proof==prior,'every complete actual model output equals original proof')
 need(all((a.source/n).read_bytes()==b for n,b in files.items()),'all110 complete final source reads');need(all((a.prior/n).read_bytes()==b for n,b in controls.items()),'all complete final control reads')
 bindings={'schema':'heptatorch.classification.current110.exact-body-bindings.v1','runtime':pin(runtime),'profile':pin(profile_raw),'complete_current_source':{n:pin(b)for n,b in files.items()},'current_model_bodies':{n:{**pin(v.encode()),'whole_utf8':v}for n,v in after.items()},'historical_20_dependencies_identical':True,'current2_equal_exact_prepared_candidate':True,'full_current4470_signature_population':4470,'native_execution':False}
 report={'schema':'heptatorch.classification.current110.original-model-replay.v1','status':'PASS_EXACT_CURRENT_SOURCE_BINDING_AND_ORIGINAL_BOUNDED_MODELS','current_runtime':pin(runtime),'whole_source_files':110,'whole_source_bytes':sum(len(b)for b in files.values()),'bound_current_model_bodies':22,'whole_output_proof_byte_equal_original':True,'complete_model_proof':pin(proof),'admission_cases':result['admission']['cases'],'legacy_admission_cases':result['admission']['unchanged_old_domain_cases'],'layout_cases':result['layout']['cases'],'arbitrary_integer_payload_paths':result['all_integer_payload_value_independence']['cases'],'dtype_reads':result['full_dtype_read_closure']['cases'],'allocation_and_error_cuts':result['complete_common_suffix']['cases'],'full_byte_fill_cases':result['actual_hia_byte_fill']['cases'],'semantic_mutants_rejected':len(result['negative_mutants']),'native_execution':False,'reference_execution':False,'original731_qualification':None,'original1068_qualification':None,'full_contract':False,'elapsed_seconds':time.monotonic()-started,'cpu_seconds':time.process_time()-cpu,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.output.mkdir();(a.output/'CURRENT_COMPLETE_BINDINGS.json').write_bytes(enc(bindings));(a.output/'REPORT.json').write_bytes(enc(report));(a.output/'COMPLETE_MODEL_RESULTS.json.zlib').write_bytes(packed);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
