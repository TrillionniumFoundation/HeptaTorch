"""Strict custody of the actual readonly128 proof; never rerun machine tools."""
from pathlib import Path
import base64,hashlib,json,zlib
D=Path('/tmp/heptatorch-copy112-elf-diagnostic-actual-v1')
O=Path('/dev/shm/heptatorch-copy112-complete128-custody-v1')
PATH='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-complete128-link-diagnostic-v1/COMPLETE_OBJECT_LINK_DIAGNOSIS.json.gz'
VERSION='66306:94407009:1421014:1798663323254760255:1798663323254760255'
COMPRESSED=dict(bytes=1421014,sha256='803b6fbfded165db4e6dc951d598cb5d051f84c294ace44b9e7e7842b24effe1')
DECODED=dict(bytes=10596562,sha256='23e3186862bfdad86e6d43d75410688ff6808f321f9e6d68d8110bea6fb60496')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,'unique complete JSON keys');d[k]=v
 return d
def parse(b):
 def reject(v):raise ValueError('nonfinite JSON token '+v)
 return json.loads(b,object_pairs_hook=unique,parse_constant=reject)
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 O.mkdir(exist_ok=True);p=O/n
 if p.exists():need(p.read_bytes()==b,'existing custody output differs')
 else:
  with p.open('xb')as f:f.write(b)
raws=parse((D/'RAW_READBACK_LEDGER.json').read_bytes());pages={};receipts=[];errors=[];infos=[]
for row in raws:
 raw=Path(row['path']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'whole original raw MCP identity')
 need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],'whole original raw Git identity')
 m=parse(raw);text=[c['text']for c in m.get('content',[])if c.get('type')=='text']
 need(len(text)==1,'one original MCP text record')
 try:payload=parse(text[0])
 except (ValueError,TypeError):
  errors.append(dict(name=row['name'],identity=pin(raw),git=row['git_blob_sha1'],original_error_text=text[0]));continue
 if 'data_base64'not in payload:
  need(payload['path']==PATH and payload['size']==COMPRESSED['bytes']and payload['sha256']==COMPRESSED['sha256']and payload['version']==VERSION,'complete initial/final immutable file info')
  infos.append(dict(name=row['name'],identity=pin(raw),git=row['git_blob_sha1'],info=payload));continue
 need(m.get('isError')is False and payload['path']==PATH and payload['version']==VERSION and payload['size']==COMPRESSED['bytes'],'whole version-pinned binary page')
 at=payload['offset'];need(type(at)is int and at%65536==0 and 0<=at<COMPRESSED['bytes']and at not in pages,'exact one page per offset')
 b=base64.b64decode(payload['data_base64'],validate=True);end=at+len(b)
 need(len(b)==min(65536,COMPRESSED['bytes']-at)and payload['next_offset']==end and payload['eof']is(end==COMPRESSED['bytes'])and pin(b)['sha256']==payload['chunk_sha256'],'entire page extent chunk SHA and EOF')
 pages[at]=b;receipts.append(dict(offset=at,bytes=len(b),chunk_sha256=payload['chunk_sha256'],raw_mcp=row['name'],raw_identity=pin(raw),git=row['git_blob_sha1'],next_offset=end,eof=payload['eof']))
need(len(infos)==2 and infos[0]['info']==infos[1]['info'],'stable whole file info before and after')
need(sorted(pages)==list(range(0,COMPRESSED['bytes'],65536))and len(pages)==22,'complete22 page coverage')
packed=b''.join(pages[o]for o in sorted(pages));need(pin(packed)==COMPRESSED,'whole original compressed identity')
decoder=zlib.decompressobj(31);decoded=decoder.decompress(packed,DECODED['bytes']+1)
need(len(decoded)==DECODED['bytes']and decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data,'one bounded complete gzip stream, CRC and ISIZE, no trailing bytes')
need(decoder.flush()==b''and pin(decoded)==DECODED,'complete decoded identity without recompression')
text=decoded.decode('utf-8',errors='strict');need(text.encode('utf-8')==decoded,'strict whole UTF8 round trip')
proof=parse(text);need(type(proof)is dict,'whole decoded proof object')
report_raw=(D/'REPORT.json').read_bytes();need(pin(report_raw)==dict(bytes=126896,sha256='676e9eeec1712184c9b3c1f13e7c1e0eac471f30ea58bdc9df625f5f72a056ad'),'root whole original actual report')
report=parse(report_raw)
put('COMPLETE_OBJECT_LINK_DIAGNOSIS.json.gz',packed);put('COMPLETE_OBJECT_LINK_DIAGNOSIS.json',decoded)
put('COMPLETE_OBJECT_LINK_DIAGNOSIS.gzip-base64.json',enc(dict(schema='r54.original-complete-gzip-base64.v1',compressed=COMPRESSED,decoded=DECODED,data_base64=base64.b64encode(packed).decode())))
result=dict(schema='r54.copy112.complete128-actual-custody.v1',status='PASS_COMPLETE_ORIGINAL22_PAGE_SINGLE_GZIP_CUSTODY',path=PATH,version=VERSION,compressed=COMPRESSED,decoded=DECODED,complete_pages=sorted(receipts,key=lambda x:x['offset']),initial_final_info=infos,preserved_read_errors=errors,report=pin(report_raw),report_git='77c9002780fef08317ab40ff744b2798404c0d8b',decoded_top_level_keys=sorted(proof),original_MCP_text_preserved=True,JSON_integers_parsed_as_arbitrary_precision=True,whole_proof_JSON_reencoded=False,compiler_linker_native_executed=False,original_readonly_job='1a2c8b029fe-49c7-27585',actual_semantic_or_native_qualification_granted=False)
put('COMPLETE_CUSTODY_CHECK.json',enc(result));put('RAW_READBACK_LEDGER.json',(D/'RAW_READBACK_LEDGER.json').read_bytes());put('REPORT.json',report_raw)
print(json.dumps(dict(status=result['status'],pages=len(pages),errors_preserved=len(errors),compressed=COMPRESSED,decoded=DECODED,proof_keys=sorted(proof),report_keys=sorted(report)),sort_keys=True))
