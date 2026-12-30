"""Exact local source/input audit; no SOURCE, Owner model, compiler, or native run."""
import hashlib,json,resource,signal,time,types,zlib
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8')
HERE=Path(__file__).resolve().parent
EXPECTED_CURRENT={'bytes':15711275,'sha256':'1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
EXPECTED_PREVIOUS={'bytes':15713879,'sha256':'ecd27caeb78ff2d87198bbc2a28cb4e9c0cb7e0a2e8953ca56624b4b7d3cebb3'}
CHANGED=['hardswish_inplace_phase64_r46_v1','rankn_to_copy_command']
ROOTS=['native_f32_graph_external_owner_r46_v1','native_f32_owned_graph_query_r46_v1','gradient_get_public']
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in ('bytes','sha256')}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
 p=HERE/name
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole output readback');return dict(name=name,**pin(b))
def main():
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 files={}
 def read(label,p,wanted=None):
  b=Path(p).read_bytes()
  if wanted is not None:need(pin(b)==wanted,'whole original input '+label)
  files[label]=dict(path=str(p),**pin(b));return b
 index_raw=read('actual_index',W/'numeric-recovery-v2/materialization-v2-actual/SOURCE_INDEX.json',dict(bytes=42021,sha256='7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f'))
 report_raw=read('actual_report',W/'numeric-recovery-v2/materialization-v2-actual/REPORT.json',dict(bytes=439825,sha256='1c79f3489c58dc971e42189412782ccb08ae9319ca682a714f1d63df71dd8ea5'))
 I=json.loads(index_raw);A=json.loads(report_raw);need(A['source_index']==dict(path='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json',**pin(index_raw)),'actual complete index binding')
 candidate=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate');members={};groups={}
 for g,d,n in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
  need(len(I[g])==n,'all original member populations');groups[g]={}
  for name,row in I[g].items():
   b=read(g+'/'+name,candidate/d/name,ident(row));groups[g][name]=b;members[g+'/'+name]=dict(actual=row,local_path=str(candidate/d/name),whole=pin(b))
 current=groups['source82']['tools/current_runtime/source/runtime.hepta'];parser=groups['source82']['tools/current_runtime/build.py']
 need(pin(current)==EXPECTED_CURRENT and pin(parser)==dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),'full current runtime and original parser')
 phase=json.loads(read('phase_runtime_inverse',W/'root-copy-phase64-reuse-v1/RUNTIME_WHOLE_EDIT.json'));command=json.loads(read('copy_command_inverse',W/'numeric-recovery-v2/COMMAND_WHOLE_INVERSE.json'))
 need(pin(current)==phase['after'] and len(phase['edits'])==1,'exact current phase64 endpoint')
 copy_runtime=current
 for e in reversed(phase['edits']):
  a=e['before_utf8'].encode();b=e['after_utf8'].encode();at=e['offset'];need(pin(copy_runtime)==e['output'] and copy_runtime[at:at+len(b)]==b and copy_runtime.count(b)==1,'whole phase64 inverse preimage')
  old=copy_runtime[:at]+a+copy_runtime[at+len(b):];need(pin(old)==e['input'] and old[:at]+b+old[at+len(a):]==copy_runtime,'whole phase64 inverse and forward');copy_runtime=old
 need(pin(copy_runtime)==phase['before'],'full intermediate copy runtime')
 a=command['before_utf8'].encode();b=command['after_utf8'].encode();need(copy_runtime.count(b)==1,'one complete copy-command after body')
 previous=copy_runtime.replace(b,a,1);need(pin(previous)==EXPECTED_PREVIOUS and previous.count(a)==1 and previous.replace(a,b,1)==copy_runtime,'whole previous smallint runtime inverse and forward')
 check=a
 for e in command['steps']:
  x=e['before_utf8'].encode();y=e['after_utf8'].encode();at=e['offset'];need(pin(check)==e['whole_before'] and check[at:at+len(x)]==x,'complete command step preimage');check=check[:at]+y+check[at+len(x):];need(pin(check)==e['whole_after'],'complete command step output')
 need(check==b,'entire original two command steps')
 M=types.ModuleType('_original18797_dependency_parser');M.__file__=files['source82/tools/current_runtime/build.py']['path'];exec(compile(parser,M.__file__,'exec'),M.__dict__)
 P=M.parse_source(previous);C=M.parse_source(current);need(set(P['definitions'])==set(C['definitions']) and P['signatures']==C['signatures'],'all4470 names and full signatures')
 changed=sorted(n for n in P['definitions']if P['definitions'][n]!=C['definitions'][n]);need(changed==CHANGED,'exact two changed whole bodies')
 need((P['functions'],P['blocks'],P['instructions'])==(4470,44363,211358) and (C['functions'],C['blocks'],C['instructions'])==(I['functions'],I['blocks'],I['instructions']),'whole original and current actual parser counts')
 need(all(P['calls'][n]==C['calls'][n]for n in P['definitions']if n not in changed),'all other4468 direct callsets identical')
 original_owner=read('actual_previous_owner_return',W/'precision-semantic-recovery-v1/owner-actual-v1/COMPLETE_OWNER_RETURNED_RESULT.json',dict(bytes=3032945,sha256='88fc0d30cf4f8139a9b7534c7e5f39d9485000445fd64bed7a4d0df25df1ef32'))
 U=json.loads(original_owner);need(U['status']=='PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT' and len(U['full_function_inverses'])==132 and len(U['new_helpers'])==14,'actual132 original result identity')
 prior_names=set(U['full_function_inverses']);helpers=set(U['new_helpers'])
 def closure(parsed,root):
  todo=[root];seen=set();missing=set()
  while todo:
   n=todo.pop()
   if n in seen or n in missing:continue
   if n not in parsed['definitions']:missing.add(n);continue
   seen.add(n);todo.extend(parsed['calls'][n]-seen)
  return dict(functions=sorted(seen),count=len(seen),undefined_calls=sorted(missing),changed_function_intersection=sorted(seen&set(CHANGED)))
 closures={n:dict(previous=closure(P,n),current=closure(C,n))for n in ROOTS+CHANGED}
 rows={n:dict(previous=pin(P['definitions'][n]),current=pin(C['definitions'][n]),calls_previous=sorted(P['calls'][n]),calls_current=sorted(C['calls'][n]))for n in sorted(C['definitions'])}
 root_comparisons={}
 for n in ROOTS:
  old=set(closures[n]['previous']['functions']);new=set(closures[n]['current']['functions'])
  root_comparisons[n]=dict(previous_count=len(old),current_count=len(new),added=sorted(new-old),removed=sorted(old-new),changed_bodies=sorted(k for k in old&new if P['definitions'][k]!=C['definitions'][k]),changed_calls=sorted(k for k in old&new if P['calls'][k]!=C['calls'][k]),previous_undefined=closures[n]['previous']['undefined_calls'],current_undefined=closures[n]['current']['undefined_calls'])
 proof=dict(schema='r54.copy-phase64.entire4470-dependency-relation.v1',actual_current_index=pin(index_raw),previous_runtime=EXPECTED_PREVIOUS,current_runtime=EXPECTED_CURRENT,complete_runtime_inverse=phase,complete_command_inverse=command,all4470_rows=rows,closures=closures,all110_actual_members=members,original132_union_names=sorted(prior_names),original14_helper_names=sorted(helpers),changed_in132=sorted(prior_names&set(CHANGED)),changed_in14=sorted(helpers&set(CHANGED)),whole_changed_functions={n:dict(previous=P['definitions'][n].decode(),current=C['definitions'][n].decode())for n in CHANGED})
 raw=enc(proof);packed=zlib.compress(raw,1);z=zlib.decompressobj();back=z.decompress(packed,len(raw)+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,'whole bounded local dependency proof inverse')
 proof_row=dict(compressed=put('COMPLETE_DEPENDENCY_RELATION.json.zlib',packed),decoded=pin(raw))
 need(all(pin(Path(r['path']).read_bytes())==ident(r)for r in files.values()),'all complete local input final reads')
 result=dict(schema='r54.copy-phase64.entire4470-dependency-scope-report.v1',status='PASS_COMPLETE110_BYTES_AND4470_DEPENDENCY_AUDIT_ONLY',inputs=files,previous_runtime=EXPECTED_PREVIOUS,current_runtime=EXPECTED_CURRENT,previous_counts={k:P[k]for k in('functions','blocks','instructions')},current_counts={k:C[k]for k in('functions','blocks','instructions')},all110_members=True,all4470_ABI_equal=True,changed_functions=CHANGED,other4468_bodies_and_calls_identical=True,previous132_union_intersection=sorted(prior_names&set(CHANGED)),previous14_helper_intersection=sorted(helpers&set(CHANGED)),three_complete_closures=root_comparisons,matching_client_whole=pin(groups['client14']['heptatorch/_tensor.py']),canonical_client_whole=pin(groups['canonical_client14']['heptatorch/_tensor.py']),proof=proof_row,resource=dict(cpu_seconds=30,wall_seconds=60,memory_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,original64_gate_executed_by_this_checker=False,semantic_models_executed=False,H_process_executed=False,full_SOURCE_admission=None,Owner_current_qualification=None,native_numerical_qualification=None)
 out=put('REPORT.json',enc(result));signal.alarm(0);print(json.dumps(dict(report=out,three_complete_closures=root_comparisons,previous132_union_intersection=result['previous132_union_intersection'],previous14_helper_intersection=result['previous14_helper_intersection']),sort_keys=True))
if __name__=='__main__':main()
