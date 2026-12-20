"""Lossless deterministic JSON evidence streaming and complete expanded replay."""
import gzip,hashlib,json
from pathlib import Path
from ssa_paths import need
SCHEMA='heptatorch.complete-json-gzip-artifact.v1'
def file_pin(path):
 h=hashlib.sha256();n=0
 with Path(path).open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def gzip_json(output,label,value):
 output=Path(output);path=output/'evidence'/(label+'.json.gz');path.parent.mkdir(parents=True,exist_ok=True)
 h=hashlib.sha256();n=0;pieces=[];chars=0
 def flush(f):
  nonlocal pieces,chars,n
  if not pieces:return
  b=''.join(pieces).encode();h.update(b);n+=len(b);f.write(b);pieces=[];chars=0
 with path.open('xb')as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=6)as out:
  for part in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(value):
   pieces.append(part);chars+=len(part)
   if chars>=65536:flush(out)
  pieces.append('\n');flush(out)
 expected=dict(bytes=n,sha256=h.hexdigest());verify=hashlib.sha256();amount=0
 with gzip.open(path,'rb')as f:
  for b in iter(lambda:f.read(1048576),b''):verify.update(b);amount+=len(b)
 need((amount,verify.hexdigest())==(n,h.hexdigest()),'whole compressed evidence immediately read back byte-exactly')
 return dict(schema=SCHEMA,path=path.relative_to(output).as_posix(),json=expected,gzip=file_pin(path),
   complete_unabridged=True,whole_stream_readback=True)
def expanded_parts(value,base,level=0):
 if isinstance(value,dict)and value.get('schema')==SCHEMA:
  path=Path(base)/value['path'];need(file_pin(path)==value['gzip'],'complete gzip evidence identity before expanded replay')
  count=0;h=hashlib.sha256()
  with gzip.open(path,'rb')as f:
   for i,line in enumerate(f):
    h.update(line);count+=len(line)
    need(line.endswith(b'\n'),'canonical complete JSON evidence lines')
    if i:yield '\n'+'  '*level
    yield line[:-1].decode()
  need(dict(bytes=count,sha256=h.hexdigest())==value['json'],'complete expanded artifact bytes equal pinned JSON')
 elif isinstance(value,dict):
  if not value:yield '{}';return
  yield '{\n'
  for i,key in enumerate(sorted(value)):
   if i:yield ',\n'
   if isinstance(key,str):encoded_key=key
   elif key is None:encoded_key='null'
   elif key is True:encoded_key='true'
   elif key is False:encoded_key='false'
   elif isinstance(key,(int,float)):encoded_key=json.dumps(key,allow_nan=False)
   else:raise TypeError('unsupported JSON object key')
   yield '  '*(level+1)+json.dumps(encoded_key,allow_nan=False)+': '
   yield from expanded_parts(value[key],base,level+1)
  yield '\n'+'  '*level+'}'
 elif isinstance(value,(tuple,list)):
  if not value:yield '[]';return
  yield '[\n'
  for i,item in enumerate(value):
   if i:yield ',\n'
   yield '  '*(level+1)
   yield from expanded_parts(item,base,level+1)
  yield '\n'+'  '*level+']'
 else:yield json.dumps(value,allow_nan=False)
def expanded_pin(value,base):
 h=hashlib.sha256();n=0;pieces=[];chars=0
 for part in expanded_parts(value,base):
  pieces.append(part);chars+=len(part)
  if chars>=65536:
   b=''.join(pieces).encode();h.update(b);n+=len(b);pieces=[];chars=0
 pieces.append('\n');b=''.join(pieces).encode();h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())

