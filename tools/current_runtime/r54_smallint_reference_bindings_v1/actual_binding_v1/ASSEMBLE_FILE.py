import base64,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent
NAMES={'REPORT.json','ADDITIONAL1068_LAUNCH.json','COMPLETE_ENVIRONMENT_BINDING_PROOF.json','COMPLETE_INPUT_READBACK.json','HANDOFF.json','NATIVE_REQUEST.awaiting_references.json','ORIGINAL731_LAUNCH.json','REFERENCE_REQUESTS.ready.json','REQUEST_BINDING_WHOLE_INVERSE.json'}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
name=sys.argv[1];assert name in NAMES
info_raw=(ROOT/'raw'/(name+'.info.before.MCP.json')).read_bytes();info=json.loads(info_raw)
assert info['path']=='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-binding-actual-v1/'+name
count=(info['size']+65535)//65536;pieces=[];rows=[];offset=0
for index in range(count):
 raw=(ROOT/'raw'/(name+f'.page{index:03d}.MCP.json')).read_bytes();r=json.loads(raw)
 assert r['path']==info['path'] and r['size']==info['size'] and r['version']==info['version'] and r['offset']==offset
 b=base64.b64decode(r['data_base64'],validate=True);assert base64.b64encode(b).decode()==r['data_base64']
 assert len(b)<=65536 and hashlib.sha256(b).hexdigest()==r['chunk_sha256'];offset+=len(b)
 assert r['next_offset']==offset and r['eof'] is (index==count-1)
 pieces.append(b);rows.append(dict(index=index,raw_receipt=pin(raw),chunk=pin(b),offset=r['offset'],next_offset=offset,eof=r['eof']))
full=b''.join(pieces);assert pin(full)==dict(bytes=info['size'],sha256=info['sha256'])
assert full.decode('utf-8').encode()==full;json.loads(full)
path=ROOT/name
if path.exists():assert path.read_bytes()==full
else:
 with path.open('xb') as f:f.write(full)
assert path.read_bytes()==full
record=dict(name=name,actual_path=info['path'],version=info['version'],whole=pin(full),full_UTF8=True,lossless_Python_JSON_parse=True,raw_bytes_preserved=True,pages=rows,info_before=pin(info_raw))
raw=(json.dumps(record,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();target=ROOT/(name+'.READBACK.json')
if target.exists():assert target.read_bytes()==raw
else:
 with target.open('xb') as f:f.write(raw)
print(json.dumps(dict(name=name,whole=pin(full),pages=count),sort_keys=True))
