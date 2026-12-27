import base64,hashlib,json,lzma,pathlib,sys
q=json.loads(sys.argv[1]); b=base64.b64decode(q['b64'],validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(b)==q['compressed']
d=lzma.LZMADecompressor();raw=d.decompress(b);assert d.eof and not d.unused_data
assert pin(raw)=={k:q['original'][k] for k in ('bytes','sha256')}
x=json.loads(raw);o=pathlib.Path(q['output']);o.mkdir(parents=True,exist_ok=False);(o/'ORIGINAL.json').write_bytes(raw)
hits=[]
def walk(v,p):
 if isinstance(v,str):
  for h in q['wanted']:
   if h in v:hits.append(dict(path=p,needle=h,length=len(v),at=v.index(h),context=v[max(0,v.index(h)-100):v.index(h)+len(h)+100]))
  if pin(v.encode())['sha256'] in q['wanted']:
   f=o/(pin(v.encode())['sha256']+'.json');f.write_bytes(v.encode());hits.append(dict(recovered=str(f),**pin(v.encode())))
 elif isinstance(v,dict):
  for k,y in v.items():walk(y,p+[k])
 elif isinstance(v,list):
  for i,y in enumerate(v):walk(y,p+[i])
walk(x,[])
r=dict(status='PASS_EXACT_ARCHIVE_READ_ONLY',input=pin(raw),keys=list(x),hits=hits,shape={k:(list(v)[:25] if isinstance(v,dict) else 'list:'+str(len(v)) if isinstance(v,list) else type(v).__name__) for k,v in x.items()})
(o/'REPORT.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r))