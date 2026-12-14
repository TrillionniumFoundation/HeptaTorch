#!/usr/bin/env python3
"""Bundle the exact new source and local actuals, preserving old history."""
from pathlib import Path
import ast,base64,hashlib,json,zlib
HERE=Path(__file__).resolve().parent
OLD=Path('/dev/shm/scope_typed_vjp166_v175')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
 p=HERE/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return p
def main():
 original=(OLD/'protocol.json').read_bytes();before=json.loads(original);after=json.loads(original)
 after['schema']='heptatorch.typed-view-vjp166.inactive-protocol.v2'
 after['candidate']=pin((HERE/'source-v3/aggregate.hepta').read_bytes())
 after['previous_candidate']=before['candidate']
 after['readonly_lookup']=dict(helper='rankn_typed_view_vjp_lookup',valid_success_preserves_all_input_descriptor_fields=True,view_cache_byte_offset=656,original1542_refresh_unchanged=True,invalid_public_state_status=9,earlier_lookup_error_preserved=True,return_map='source-v3/lookup-return-map.json')
 encoded=js(after);back=json.loads(encoded);back.pop('previous_candidate');back.pop('readonly_lookup');back['candidate']=before['candidate'];back['schema']=before['schema'];assert js(back)==original
 put('protocol1555.json',encoded)
 put('protocol1555-derivation.json',js(dict(before=dict(pin(original),text=original.decode()),after=dict(pin(encoded),text=encoded.decode()),only_changed_keys=['candidate','schema'],only_added_keys=['previous_candidate','readonly_lookup'],complete_inverse=True)))
 for name in ('reference_observer.py','reference-contract-UNBOUND.json','reference-source-origin.json'):
  put(name,(OLD/name).read_bytes())
 case=(OLD/'local-model-smoke-v2/case-00.json').read_bytes();put('history1554/case-00.json',case)
 rows=[];root=HERE/'local-readonly-lookup-model-v1';model=json.loads((root/'report.json').read_bytes())
 for entry in model['full_Owner_originals']:
  raw=(root/entry['path']).read_bytes();assert pin(raw)=={k:entry[k]for k in ('bytes','sha256','git_blob_sha1')}
  compressed=zlib.compress(raw,9);assert zlib.decompress(compressed)==raw
  rows.append(dict(path=entry['path'],raw=pin(raw),compressed=pin(compressed),compressed_base64=base64.b64encode(compressed).decode()))
 carrier=js(dict(schema='heptatorch.vjp166.complete-model-owner-transport.v1',encoding='independent complete zlib streams with raw whole pins',files=rows,original_record_directory_unmodified=True))
 put('owner-originals-compressed.json',carrier)
 manual=['README1555.md','compose_readonly_lookup.py','prepare_local_validation.py','model_readonly_lookup_increment.py','verify_readonly_lookup_records.py','receive_owner_originals.py','build_complete_delta.py','local-validation-tool-derivation.json','verify_ssa.py','verify_parser_vjp.py','local-ssa1555-v1.json','local-original-parser1555-v1.json','local-readonly-record-verification-v1.json','local-original-sdk.json','protocol1555.json','protocol1555-derivation.json','reference_observer.py','reference-contract-UNBOUND.json','reference-source-origin.json','recipes.py','recipes24.jsonl','model_harness_v2.py','hia_owner_model.py','owners.hepta','history1554/case-00.json','owner-originals-compressed.json']
 names=manual+[str(p.relative_to(HERE))for p in sorted((HERE/'source-v3').glob('*'))if p.name!='aggregate.hepta']+[str(p.relative_to(HERE))for p in sorted((HERE/'original-parser-basis').rglob('*'))if p.is_file()and '__pycache__'not in p.parts]+['local-readonly-lookup-model-v1/'+x for x in ('1554-record.json','1555-record.json','report.json')]
 assert len(names)==len(set(names))
 files=[]
 for name in names:
  b=(HERE/name).read_bytes()
  if name.endswith('.py'):ast.parse(b,filename=name)
  files.append(dict(path=name,**pin(b),text=b.decode()))
 delta=dict(schema='heptatorch.vjp166.successor1555-complete-source-and-local-actual-delta.v1',status='INACTIVE_HIA_WITH_NARROW_LOCAL_INCREMENT_ACTUAL',complete_files=files,complete_inline_file_count=len(files),candidate=dict(actual_git_blob='2266f170119869ce4e92df3c1c64c57b06e6a74f',**pin((HERE/'source-v3/aggregate.hepta').read_bytes())),original49_complete_source_review=dict(actual_git_blob='4f8d34507f94f6c3cd123b67d54b67a0915eb148',bytes=1928653,sha256='2dedbac27b9aaba0ddf3e9af57635d47c55546e787b926544f62d0c4e9d88363'),original24_complete_actual=dict(actual_git_blob='62e305480422d9710bb6e998534ddb59033ff6c7',bytes=1053693,sha256='a90f95becebd9e89d49b1a884522b087a16f3a540e30a0a55cf15c95287b8e85'),original24_readonly_checker=dict(actual_git_blob='c6015bf4f04e727f4e8bdd693f90eff76e059766',bytes=28155,sha256='81070c19592564add4b9b7e79c42471a997d3955b3a053c03523a185c219500c'),whole1554_preserved=True,whole1542_preserved=True,all_original24_results_retained_without_rerun_or_transfer=True,local_increment_scenario='Original case0 plus one real wire163 no_grad base fill; whole1554 and1555 comparison',full_original_Owner_files=8,full_original_Owner_bytes=sum(x['raw']['bytes']for x in rows),new_reference_executed=False,remote_SOURCE_executed=False,compiler_executed=False,native_executed=False,exact_remote_request=None,root_review=None,peer_credit=None)
 b=js(delta);path=put('complete1555-delta-review.json',b)
 print(json.dumps(dict(path=str(path),files=len(files),complete_inline_bytes=sum(x['bytes']for x in files),**pin(b)),sort_keys=True))
if __name__=='__main__':main()
