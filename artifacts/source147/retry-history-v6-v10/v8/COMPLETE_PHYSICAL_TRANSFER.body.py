"""Lossless canonical JSON transport; every decoded mutable occurrence is fresh."""

def ci147_transfer_pin_valid(row):
 need(type(row)is dict and set(row)=={'bytes','sha256'}and type(row['bytes'])is int and row['bytes']>0
  and type(row['sha256'])is str and len(row['sha256'])==64 and all(c in '0123456789abcdef'for c in row['sha256']),
  'exact complete canonical JSON identity')

def ci147_transfer_scalar(kind,value):
 types_={'str':str,'int':int,'float':float,'bool':bool,'NoneType':type(None)}
 need(kind in types_ and type(value)is types_[kind],'exact JSON scalar type without integer or boolean coercion')
 if kind=='float':need(-float('inf')<value<float('inf'),'finite JSON float')
 return(kind,value.hex()if kind=='float'else value)

def ci147_transfer_graph(value,whole):
 ci147_transfer_pin_valid(whole);table={};nodes=[];active=set()
 def visit(v):
  t=type(v)
  if t in(dict,list):
   need(id(v)not in active,'source JSON containers are acyclic');active.add(id(v))
   if t is dict:
    need(all(type(k)is str for k in v),'JSON object keys are strings')
    payload=[[k,visit(v[k])]for k in sorted(v)];key=('dict',tuple((k,i)for k,i in payload))
   else:payload=[visit(x)for x in v];key=('list',tuple(payload))
   active.remove(id(v));kind=key[0]
  else:
   kind=t.__name__;key=ci147_transfer_scalar(kind,v);payload=v
  if key in table:return table[key]
  i=len(nodes);table[key]=i;nodes.append([kind,payload]);return i
 root=visit(value)
 return dict(schema='heptatorch.complete-json-value-dag.v1',nodes=nodes,root=root,whole=dict(whole))

def ci147_transfer_validate(graph,whole):
 ci147_transfer_pin_valid(whole)
 need(type(graph)is dict and set(graph)=={'schema','nodes','root','whole'}
  and graph['schema']=='heptatorch.complete-json-value-dag.v1'and graph['whole']==whole,
  'exact lossless transfer schema and original whole JSON identity')
 nodes=graph['nodes'];root=graph['root']
 need(type(nodes)is list and nodes and type(root)is int and root==len(nodes)-1,'canonical final root and nonempty node table')
 signatures=set();sizes=[];lines=[];containers=[];references=[];depths=[]
 def quoted(v):return json.dumps(v,ensure_ascii=True,allow_nan=False).encode()
 for i,node in enumerate(nodes):
  need(type(node)is list and len(node)==2 and type(node[0])is str,'exact node pair')
  kind,payload=node
  if kind=='dict':
   need(type(payload)is list and all(type(p)is list and len(p)==2 and type(p[0])is str for p in payload),'exact object node pairs')
   keys=[p[0]for p in payload]
   need(keys==sorted(keys)and len(set(keys))==len(keys),'unique canonically ordered object keys')
   refs=[p[1]for p in payload];signature=(kind,tuple((k,j)for k,j in payload))
  elif kind=='list':
   need(type(payload)is list,'ordered array node payload');refs=payload;signature=(kind,tuple(payload))
  else:
   signature=ci147_transfer_scalar(kind,payload);refs=[]
  need(all(type(j)is int and 0<=j<i for j in refs),'strict backward references reject cycles, boolean, forward, negative and out-of-range nodes')
  need(signature not in signatures,'every equal structural node is interned exactly once');signatures.add(signature)
  if kind in('dict','list'):
   m=len(refs);size=2 if not m else 2+4*m+sum(sizes[j]+2*lines[j]for j in refs)
   if kind=='dict'and m:size+=sum(len(quoted(k))+2 for k in keys)
   line=0 if not m else m+1+sum(lines[j]for j in refs)
   count=1+sum(containers[j]for j in refs);depth=1+max((depths[j]for j in refs),default=0)
  else:size=len(quoted(payload));line=0;count=0;depth=0
  need(size<whole['bytes']and line<whole['bytes']and count<=whole['bytes']//2,'each expanded subtree fits the exact original whole record before allocation')
  sizes.append(size);lines.append(line);containers.append(count);references.append(refs);depths.append(depth)
 need(sizes[root]+1==whole['bytes'],'exact expanded canonical byte count including final newline')
 seen=set();order=[]
 def visit(i):
  if i in seen:return
  seen.add(i)
  for j in references[i]:visit(j)
  order.append(i)
 visit(root)
 need(order==list(range(len(nodes))),'all nodes reachable in canonical first-encounter postorder')
 return dict(node_count=len(nodes),canonical_bytes=sizes[root]+1,independent_mutable_containers=containers[root],maximum_depth=depths[root])

def ci147_transfer_text(graph):
 nodes=graph['nodes']
 def emit(i,depth):
  kind,payload=nodes[i]
  if kind not in('dict','list'):
   yield json.dumps(payload,ensure_ascii=True,allow_nan=False);return
  left,right=('{','}')if kind=='dict'else('[',']')
  if not payload:yield left+right;return
  yield left+'\n'
  for at,p in enumerate(payload):
   yield '  '*(depth+1)
   if kind=='dict':
    key,child=p;yield json.dumps(key,ensure_ascii=True,allow_nan=False)+': '
   else:child=p
   yield from emit(child,depth+1)
   yield ',\n'if at+1<len(payload)else'\n'
  yield '  '*depth+right
 yield from emit(graph['root'],0)
 yield '\n'

def ci147_transfer_canonical_pin(graph,whole):
 h=hashlib.sha256();total=0
 for text in ci147_transfer_text(graph):
  b=text.encode();total+=len(b);need(total<=whole['bytes'],'canonical inverse never exceeds exact original byte count');h.update(b)
 result=dict(bytes=total,sha256=h.hexdigest());need(result==whole,'entire canonical transfer inverse matches original bytes and SHA256');return result

def ci147_transfer_fresh_value(graph):
 nodes=graph['nodes']
 def fresh(i):
  kind,payload=nodes[i]
  if kind=='dict':return {k:fresh(j)for k,j in payload}
  if kind=='list':return [fresh(j)for j in payload]
  return payload
 return fresh(graph['root'])

def ci147_pack_complete_physical_transfer(put,path,value,whole):
 graph=ci147_transfer_graph(value,whole)
 ci147_transfer_validate(graph,whole);ci147_transfer_canonical_pin(graph,whole)
 raw=enc(graph);need(len(raw)<=134217728,'lossless transport remains within original single packed record bound');del raw
 return pack(put,path,graph)

def ci147_read_complete_physical_transfer(read,original,graph):
 need(type(original)is dict and set(original)=={'compressed','decoded'},'original complete physical proof envelope retained')
 whole=original['decoded'];ci147_transfer_validate(graph,whole)
 row=original['compressed'];raw=read(row['path'],row)
 need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'every original compressed proof byte read independently')
 z=zlib.decompressobj();observed=hashlib.sha256();observed_bytes=0
 def decoded_parts():
  nonlocal observed_bytes
  for offset in range(0,len(raw),65536):
   pending=raw[offset:offset+65536]
   while pending:
    b=z.decompress(pending,65536);pending=z.unconsumed_tail
    need(not z.unused_data,'one original zlib stream with no concatenation or trailing bytes')
    if b:
     observed_bytes+=len(b);need(observed_bytes<=whole['bytes'],'original stream within exact declared complete byte count');observed.update(b);yield b
  while True:
   b=z.decompress(b'',65536)
   if not b:break
   observed_bytes+=len(b);need(observed_bytes<=whole['bytes'],'all remaining original stream bytes bounded');observed.update(b);yield b
  need(z.eof and not z.unused_data and not z.unconsumed_tail
   and dict(bytes=observed_bytes,sha256=observed.hexdigest())==whole,'complete original single-stream inverse and whole decoded pin')
 parts=iter(decoded_parts());current=b'';offset=0;canonical=hashlib.sha256();canonical_bytes=0
 for text in ci147_transfer_text(graph):
  b=text.encode();canonical.update(b);canonical_bytes+=len(b);need(canonical_bytes<=whole['bytes'],'complete transfer inverse bounded by exact original')
  at=0
  while at<len(b):
   if offset==len(current):current=next(parts,b'');offset=0
   need(current,'complete original stream does not end before canonical inverse')
   take=min(len(b)-at,len(current)-offset)
   need(b[at:at+take]==current[offset:offset+take],'every original decoded byte equals full canonical transfer inverse')
   at+=take;offset+=take
 need(offset==len(current)and next(parts,None)is None,'both complete original and canonical streams end together')
 need(dict(bytes=canonical_bytes,sha256=canonical.hexdigest())==whole,'whole canonical inverse identity independently verified')
 del raw,parts,current,z
 return ci147_transfer_fresh_value(graph)
