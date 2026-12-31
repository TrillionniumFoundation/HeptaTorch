from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parent
raw=(R/'INPUTS.json').read_bytes();x=json.loads(raw)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def functions(s):
 return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
results=[]
m=x['model'];before=m['before']['whole_utf8'];after=m['after']['whole_utf8'];e=m['whole_inverse']
assert before==e['before_utf8'] and after==e['after_utf8'] and e['offset']==0
for key,s in [('before',before),('after',after)]:assert pin(s.encode())=={k:m[key][k] for k in ('bytes','sha256')} and git(s.encode())==m[key]['git_blob_sha']
bd,ad=functions(before),functions(after);assert set(bd)<=set(ad) and all(bd[n]==ad[n] for n in bd if n!='main')
added_helpers=set(ad)-set(bd);assert added_helpers=={'pack_events','unpack'}
old_tree,new_tree=ast.parse(before),ast.parse(after)
old_helpers={n.name:n for n in ast.walk(old_tree) if isinstance(n,ast.FunctionDef) and n.name in added_helpers}
new_helpers={n.name:n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name in added_helpers}
assert set(old_helpers)==set(new_helpers)==added_helpers
assert ast.dump(old_helpers['pack_events'],include_attributes=False)==ast.dump(new_helpers['pack_events'],include_attributes=False)
import base64,zlib
helper_results=[]
def need(c,msg):
 if not c:raise AssertionError(msg)
helper_functions=[]
for helper in (old_helpers['unpack'],new_helpers['unpack']):
 namespace=dict(base64=base64,zlib=zlib,pin=pin,need=need)
 exec(compile(ast.Module(body=[helper],type_ignores=[]),'<complete-original-helper>','exec'),namespace)
 helper_functions.append(namespace['unpack'])
for body in (b'',b'\0',bytes(range(256))*257):
 packed=zlib.compress(body,6);row=dict(data_base64=base64.b64encode(packed).decode(),zlib=pin(packed),raw=pin(body))
 assert all(fn(row)==body for fn in helper_functions)
 helper_results.append(dict(case='complete_valid_payload',raw=pin(body),both_equal=True))
 for name,changed in [('truncated',packed[:-1]),('trailing_byte',packed+b'x'),('second_stream',packed+zlib.compress(b'other'))]:
  altered=dict(row,zlib=pin(changed),data_base64=base64.b64encode(changed).decode())
  for fn in helper_functions:
   try:fn(altered)
   except (AssertionError,zlib.error):pass
   else:raise AssertionError('whole original helper accepted '+name)
  helper_results.append(dict(case=name,raw=pin(body),both_rejected=True))
helper_relation=dict(relocated_names=sorted(added_helpers),pack_events_entire_AST_equal=True,original_unpack_utf8=ast.get_source_segment(before,old_helpers['unpack']),new_unpack_utf8=ast.get_source_segment(after,new_helpers['unpack']),unpack_change='Adds the pinned decoded-byte bound before the existing full EOF and hash checks.',actual_controls=helper_results)
assert {'parse','VM','compare'}<=set(bd)
for s in (before,after):
 assert 'resource.setrlimit(resource.RLIMIT_CPU,(60,60))' in s and 'resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))' in s and 'signal.alarm(90)' in s
assert '12000000' in bd['VM']
results.append(dict(label='model',complete_forward_reverse=True,whole_replacement_preserved=True,all_non_main_definitions_byte_identical=sorted(n for n in bd if n!='main'),before=pin(before.encode()),after=pin(after.encode()),original_60CPU_90wall_1GiB_12000000_steps_retained=True,relocated_helper_review=helper_relation))
f=x['fixed'];s=f['before_utf8'];original=s
for e in f['exact_edits']:
 assert s.count(e['before_utf8'])==e['occurrences'];s=s.replace(e['before_utf8'],e['after_utf8'])
assert s==f['after_utf8']
for e in reversed(f['exact_edits']):
 assert s.count(e['after_utf8'])==e['occurrences'];s=s.replace(e['after_utf8'],e['before_utf8'])
assert s==original and git(original.encode())==f['original_git_blob']
results.append(dict(label='fixed',complete_forward_reverse=True,edits=len(f['exact_edits']),before=pin(original.encode()),after=pin(f['after_utf8'].encode()),original_resources=f['original_resources']))
p=x['paired'];s=p['original_utf8'];original=s
for e in p['edits']:
 assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'])
assert s==p['derived_utf8']
for e in reversed(p['edits']):
 assert s.count(e['after'])==1;s=s.replace(e['after'],e['before'])
assert s==original and git(original.encode())==p['original_git_blob_sha']
results.append(dict(label='paired',complete_forward_reverse=True,edits=len(p['edits']),before=pin(original.encode()),after=pin(p['derived_utf8'].encode())))
r=x['runner'];old=r['before_utf8'];new=r['after_utf8'];pairs=[('CHECK_PHYSICAL_CACHE_V3.py','CHECK_U8_INCREMENTS_V1.py'),('PHYSICAL_CACHE_MODEL_V3','U8_INCREMENTS_MODEL_V1')]
s=old
for a,b in pairs:s=s.replace(a,b)
assert s==new
for a,b in reversed(pairs):s=s.replace(b,a)
assert s==old and git(old.encode())==r['original_git_blob']
results.append(dict(label='runner',complete_forward_reverse=True,only_controller_and_output_prefix_changed=True,before=pin(old.encode()),after=pin(new.encode()),original_limits=r['original_limits']))
f=x['source_failure'];s=f['before']['whole_utf8'];old=s
for e in f['edits']:
 assert pin(s.encode())==e['whole_before'] and s[e['offset']:e['offset']+len(e['before'])]==e['before'];s=s[:e['offset']]+e['after']+s[e['offset']+len(e['before']):];assert pin(s.encode())==e['whole_after']
assert s==f['after']['whole_utf8']
for e in reversed(f['edits']):
 assert s[e['offset']:e['offset']+len(e['after'])]==e['after'];s=s[:e['offset']]+e['before']+s[e['offset']+len(e['after']):]
assert s==old
results.append(dict(label='source_failure',complete_forward_reverse=True,edits=len(f['edits']),before=pin(old.encode()),after=pin(f['after']['whole_utf8'].encode())))
for k in ('fixed','runner'):ast.parse(x[k]['before_utf8']);ast.parse(x[k]['after_utf8'])
ast.parse(p['original_utf8']);ast.parse(p['derived_utf8']);ast.parse(f['before']['whole_utf8']);ast.parse(f['after']['whole_utf8'])
report=dict(schema='heptatorch.root-complete-u8-controller-and-source-failure-derivation-review.v1',status='PASS_ALL_COMPLETE_DERIVATIONS_AND_UNCHANGED_MODEL_FUNCTIONS',input_packet=pin(raw),chains=results,native_executed=False,model_population_reexecuted=False,SOURCE_executed=False)
encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(R/'ROOT_REVIEW.json').write_bytes(encoded)
print(json.dumps(dict(status=report['status'],review=pin(encoded),chains=len(results),unchanged_model_definitions=len(bd)-1)))
