from pathlib import Path
import base64,hashlib,json,sys
root=Path('/run/heptatorch-compatibility776-resume-v1/direct-reports')
request=json.loads(sys.argv[1]);sdk=json.loads(sys.argv[2]);out=root/request['name'];out.mkdir(parents=True,exist_ok=True)
offset=request['offset'];attempt=request['attempt'];raw=(json.dumps(sdk,indent=2,ensure_ascii=False)+'\n').encode()
record=out/('%08d-attempt-%02d-sdk.json'%(offset,attempt))
with record.open('xb')as f:f.write(raw)
if sdk.get('isError'):print(json.dumps({'status':'READ_ERROR_RETAINED','name':request['name'],'offset':offset,'attempt':attempt}));sys.exit(2)
d=sdk.get('structuredContent')or json.loads(''.join(c['text']for c in sdk['content']if c['type']=='text'))
b=base64.b64decode(d['data_base64'],validate=True)
assert d['version']==request['version'] and d['path']==request['path'] and d['size']==request['size']
assert d['offset']==offset and d['next_offset']==offset+len(b) and d['eof']==(offset+len(b)==d['size'])
assert len(b)==min(65536,request['size']-offset) and hashlib.sha256(b).hexdigest()==d['chunk_sha256']
p=out/('%08d.bin'%offset)
with p.open('xb')as f:f.write(b)
assert p.read_bytes()==b
print(json.dumps({'status':'VERIFIED_EXACT_CHUNK','name':request['name'],'offset':offset,'bytes':len(b),'sha256':d['chunk_sha256']}))
