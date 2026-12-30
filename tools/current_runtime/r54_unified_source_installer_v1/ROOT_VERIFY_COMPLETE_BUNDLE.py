import ast,base64,copy,hashlib,json,pathlib,zlib
root=pathlib.Path('/tmp/heptatorch-root-source27-review-v1')
data=json.loads((root/'INPUTS.json').read_bytes());bundle=json.loads((root/'BUNDLE.json').read_bytes())
packet=json.loads(data['request']);q=packet['request'];source=data['controller'].encode()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rawside(v):
 raw=v.get('whole_utf8',v.get('text')).encode();assert pin(raw)=={k:v[k]for k in ('bytes','sha256')};return raw
def source_inverse(v,chosen_steps=None):
 a,b=rawside(v['before']),rawside(v['after']);cur=a;steps=v.get('edits',v.get('steps')) if chosen_steps is None else chosen_steps;resolved=[]
 for e in steps:
  old=e.get('before',e.get('before_utf8',e.get('removed')));new=e.get('after',e.get('after_utf8',e.get('inserted')))
  assert isinstance(old,str)and isinstance(new,str);old,new=old.encode(),new.encode()
  at=e.get('offset')
  if at is None:assert old and cur.count(old)==1;at=cur.index(old)
  assert isinstance(at,int)and at>=0 and cur[at:at+len(old)]==old
  pre=e.get('input',e.get('whole_before'));post=e.get('output',e.get('whole_after'))
  if pre is not None:assert pin(cur)==pre
  cur=cur[:at]+new+cur[at+len(old):]
  if post is not None:assert pin(cur)==post
  resolved.append((at,old,new))
 assert cur==b
 for at,old,new in reversed(resolved):
  assert cur[at:at+len(new)]==new;cur=cur[:at]+old+cur[at+len(new):]
 assert cur==a
 return dict(before=pin(a),after=pin(b),steps=len(steps))
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def metadata_inverse(v):
 a,b=rawside(v['before']),rawside(v['after']);old,new=json.loads(a),json.loads(b);assert encode(old)==a and encode(new)==b
 def apply(x,steps,reverse=False):
  x=copy.deepcopy(x)
  for e in steps:
   path=e['path'];before=e.get('after'if reverse else'before');after=e.get('before'if reverse else'after')
   bp=e.get('after_exists'if reverse else'before_exists',e.get('after_present'if reverse else'before_present',True))
   ap=e.get('before_exists'if reverse else'after_exists',e.get('before_present'if reverse else'after_present',True))
   if not path:assert bp and ap and x==before;x=copy.deepcopy(after);continue
   parent=x
   for k in path[:-1]:parent=parent[k]
   k=path[-1];exists=k in parent if isinstance(parent,dict)else isinstance(k,int)and 0<=k<len(parent)
   assert exists==bp and(not exists or parent[k]==before)
   if ap:parent[k]=copy.deepcopy(after)
   else:del parent[k]
  return x
 assert encode(apply(old,v['edits']))==b and encode(apply(new,list(reversed(v['edits'])),True))==a
 return dict(before=pin(a),after=pin(b),steps=len(v['edits']))
assert len(bundle['stage'])==27 and len(bundle['proofs'])==18 and len(bundle['producer_proofs'])==8
assert set(bundle['stage'])==set(data['stage'])==set(q['output_pins'])
for n,text in bundle['stage'].items():assert pin(text.encode())==data['stage'][n]==q['output_pins'][n]
direct=[]
for n,text in bundle['proofs'].items():
 v=json.loads(text);assert rawside(v['after'])==bundle['stage'][n].encode()
 assert pin(rawside(v['before']))=={k:q['original_stage'][n][k]for k in('bytes','sha256')}
 result=metadata_inverse(v)if n.endswith('.json')else source_inverse(v)
 direct.append(dict(name=n,**result))
producer=[]
for n,text in bundle['producer_proofs'].items():
 v=json.loads(text);assert pin(text.encode())==q['producer_proofs_pins'][n]
 if n=='Manifest':result=metadata_inverse(v);producer.append(dict(name=n,**result))
 elif n in('Physical','Shared'):
  key='whole_prefix_append'if n=='Physical'else'whole_append';result=source_inverse(v,[v[key]]);producer.append(dict(name=n+'/prefix',**result))
  work=[('physical_gate','current_gate_function_before','current_gate_function_after','current_gate_function_edits')]if n=='Physical'else [('verify_semantic_construction','semantic_function_before','semantic_function_after','semantic_function_edits'),('finalize_static_endpoint','finalizer_before','finalizer_after','finalizer_edit')]
  for fn,bk,ak,ek in work:
   steps=v[ek]if isinstance(v[ek],list)else[v[ek]];iv=dict(before=v[bk],after=v[ak],edits=steps)
   result=source_inverse(iv)
   for side,keyside in [('before',bk),('after',ak)]:
    full=rawside(v[side]).decode();nodes=[x for x in ast.parse(full).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name==fn];node=nodes[-1]
    body=''.join(full.splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode()
    assert body.rstrip(b'\n')==rawside(v[keyside]).rstrip(b'\n')
   producer.append(dict(name=n+'/'+fn,**result))
 else:producer.append(dict(name=n,**source_inverse(v)))
assert len(producer)==11
iv=json.loads((root/'INSTALLER_INVERSE.json').read_bytes());assert rawside(iv['after'])==source;installer=source_inverse(iv)
old=rawside(iv['before']).decode();new=source.decode();oldtree=ast.parse(old);newtree=ast.parse(new);definitions=[]
for n in oldtree.body:
 if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
  match=[x for x in newtree.body if type(x)is type(n)and x.name==n.name][0]
  a=ast.get_source_segment(old,n);b=ast.get_source_segment(new,match);assert a==b;definitions.append(n.name)
assert len(definitions)==32 and 'install_main'in definitions and'Reader'in definitions
launch=json.loads(data['launch']);wrapper=launch['args'][4];wt=ast.parse(wrapper);compressed=ast.literal_eval(wt.body[1].value.args[0]);packed=base64.b64decode(compressed,validate=True)
z=zlib.decompressobj();decoded=z.decompress(packed,len(source)+1);assert z.eof and not z.unused_data and not z.unconsumed_tail and decoded==source
assert launch['stdin']==data['request']and len(wrapper.encode())==47832 and launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and launch['cpu_quota_percent']is None
assert q['fixed_input_count']==len(q['fixed_inputs'])==1833 and sum(r['bytes']for r in q['fixed_inputs'])==503882159 and len(q['closed_directories'])==26
assert q['resource']==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
assert q['SOURCE_resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q['outer_resource']==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19)
out=dict(schema='heptatorch.root.complete-source27-prelaunch-review.v1',status='PASS_ALL27_STAGE_18_DIRECT_AND8_PRODUCER_WHOLE_RELATIONS',direct=direct,producer=producer,installer=installer,unchanged_original_definitions=definitions,whole_bundle=pin((root/'BUNDLE.json').read_bytes()),controller=pin(source),wrapper=pin(wrapper.encode()),request=pin(data['request'].encode()),fixed_inputs=1833,fixed_bytes=503882159,closed_scopes=26,H_executed=False,full_SOURCE_admission=None)
(root/'ROOT_REVIEW.json').write_bytes(encode(out))
print(json.dumps({k:v for k,v in out.items()if k not in ('direct','producer','unchanged_original_definitions')},sort_keys=True))
