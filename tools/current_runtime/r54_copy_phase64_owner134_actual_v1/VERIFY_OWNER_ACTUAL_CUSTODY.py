"""Strict bounded audit of existing Owner134 records; never executes a model."""
import base64,copy,hashlib,json,resource,signal,stat,sys,zlib
from pathlib import Path
REPORT_PIN={'bytes': 21322, 'sha256': '04fed84fee7bf011d4028859d4e665e79e700620cd5e12d39b462c80d556bb4b'}
EXPECTED={'RETURNED': ('returned_owner', 'COMPLETE_OWNER_RETURNED_RESULT.json.zlib', 454728, 'dfb1b3076d7c36d1837895ceff551e72fdb9ad676732323067f9a50f4c707f33', 3033625, 'c1fd7a73457beba787b04168f19328284cf111f95b7e8c127076d1d1536899d4'), 'DIFFERENCE': ('complete_difference', 'COMPLETE_OWNER_DIFFERENCE.json.zlib', 971, 'e373bce953341d341149d1a5d6d800ccf4b42e9214103a43375af23fb2d09650', 2307, 'ed1b84f3a783383011f21c75fd52184cf2fb0a5182950b651a8b3dc9a1ce8bc6'), 'RELATION': ('current134_to_prior132_relation', 'COMPLETE_CURRENT134_TO_PRIOR132_OWNER_RELATION.json.zlib', 36143, '7a85ddbcdbf5619bda8ca454b9eae942d2d9e468bb68bcff140ae8e50659470c', 132689, '58552697cb447695f07f3b00ff00a24d045cb608072efea4b7265f9988165188')}
READBACK_PIN={'bytes': 473554, 'sha256': '3596987a40ae360737a11c3c8a006286bb83bf26674d58570c73d55306c77c6a'}
PRIOR_PIN={'bytes': 3032945, 'sha256': '88fc0d30cf4f8139a9b7534c7e5f39d9485000445fd64bed7a4d0df25df1ef32'}
CHANGED=['hardswish_inplace_phase64_r46_v1', 'rankn_to_copy_command']
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k] for k in ('bytes','sha256')}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(rows):
 d={}
 for k,v in rows:
  need(k not in d,'no duplicate JSON key');d[k]=v
 return d
def parse(b):return json.loads(b.decode('utf-8','strict'),object_pairs_hook=pairs,parse_constant=lambda x:need(False,'finite JSON'))
def put(d,name,b):
 p=d/name
 if p.exists():need(p.read_bytes()==b,'existing immutable output '+name)
 else:
  with p.open('xb') as f:f.write(b)
 need(p.read_bytes()==b,'whole output readback '+name)
 return dict(name=name,**pin(b))
def inner(d,name):
 v=parse((d/name).read_bytes());need(v.get('isError') is not True,'successful original MCP')
 rows=[r['text'] for r in v['content'] if r['type']=='text'];need(len(rows)==1,'one complete original MCP text')
 return parse(rows[0].encode())
def assemble(d,label,row):
 after=inner(d,label+'_FILE_INFO_AFTER.raw.json');need(after['path']==row['path'] and dict(bytes=after['size'],sha256=after['sha256'])==ident(row),'exact final whole file identity')
 before=d/(label+'_FILE_INFO_BEFORE.raw.json')
 if before.exists():need(inner(d,before.name)==after,'complete before and after file info unchanged')
 paths=sorted(d.glob(label+'_BINARY_READ_*.raw.json'));need(len(paths)==(row['bytes']+65535)//65536,'all bounded pages')
 chunks=[];offset=0;receipts=[]
 for p in paths:
  v=inner(d,p.name);b=base64.b64decode(v['data_base64'],validate=True)
  need(v['path']==row['path'] and v['version']==after['version'] and v['size']==row['bytes'],'fixed original version for every page')
  need(v['offset']==offset and len(b)==min(65536,row['bytes']-offset) and v['next_offset']==offset+len(b),'contiguous complete page lengths')
  need(hashlib.sha256(b).hexdigest()==v['chunk_sha256'],'whole raw chunk SHA256')
  offset+=len(b);need(v['eof'] is (offset==row['bytes']),'EOF exactly at complete length');chunks.append(b)
  receipts.append(dict(name=p.name,**pin(p.read_bytes()),offset=v['offset'],next_offset=offset,version=v['version']))
 raw=b''.join(chunks);need(pin(raw)==ident(row),'all compressed or input bytes match actual report')
 return raw,dict(path=row['path'],whole=pin(raw),version=after['version'],pages=receipts)
def strict(raw,wanted):
 z=zlib.decompressobj();b=z.decompress(raw,wanted['bytes']+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b'','complete zlib with no extra stream or tail')
 need(pin(b)==wanted,'exact full decoded length and SHA256')
 need(zlib.adler32(b)&0xffffffff==int.from_bytes(raw[-4:],'big'),'full Adler32 trailer')
 v=parse(b);need(enc(v)==b,'exact original canonical UTF8 JSON encoding')
 return b,v
def compare(a,b,path=''):
 rows=[]
 if type(a)is dict and type(b)is dict:
  for k in sorted(set(a)|set(b)):
   if k not in a:rows.append(dict(path=path+'/'+k,kind='added',after=b[k]))
   elif k not in b:rows.append(dict(path=path+'/'+k,kind='removed',before=a[k]))
   else:rows.extend(compare(a[k],b[k],path+'/'+k))
 elif type(a)is list and type(b)is list and len(a)==len(b):
  for i,(x,y)in enumerate(zip(a,b)):rows.extend(compare(x,y,path+'/'+str(i)))
 elif type(a)is not type(b)or a!=b:rows.append(dict(path=path,kind='changed',before=a,after=b))
 return rows
def main(directory):
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 d=Path(directory);report_raw=(d/'REPORT.json').read_bytes();need(pin(report_raw)==REPORT_PIN,'actual entire report')
 report=parse(report_raw);need(report['status']=='PASS_ORIGINAL_COMPLETE_OWNER_COPY_PHASE64_UNION_DIAGNOSTIC_ONLY','actual original model completion')
 records={};transports={};outputs=[]
 for label,(key,name,n,h,nd,hd)in EXPECTED.items():
  row=report[key];need(ident(row['compressed'])==dict(bytes=n,sha256=h) and row['decoded']==dict(bytes=nd,sha256=hd),'every fixed complete actual output')
  raw,custody=assemble(d,label,row['compressed']);decoded,value=strict(raw,row['decoded']);records[label]=(decoded,value);transports[label]=custody
  outputs.append(put(d,name,raw));outputs.append(put(d,name.removesuffix('.zlib'),decoded))
  envelope=dict(schema='r54.copy-phase64.owner134.exact-zlib-envelope.v1',compressed=row['compressed'],decoded=row['decoded'],whole_compressed_base64=base64.b64encode(raw).decode(),complete_original_bytes=True)
  outputs.append(put(d,name.removesuffix('.json.zlib')+'.envelope.json',enc(envelope)))
 current_raw,current=records['RETURNED'];difference=records['DIFFERENCE'][1];relation=records['RELATION'][1]
 need(current['status']=='PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT','entire original model return status')
 need(relation['schema']=='r54.copy-phase64.complete-original-owner134-to132-source-metadata-relation.v1','exact current-to-prior source relation')
 need(relation['previous_result']==PRIOR_PIN and relation['current_result']==pin(current_raw),'exact prior and current result pins')
 need(relation['whole_forward_inverse'] is True and relation['exact_fields_changed']==['spec','full_function_inverses'],'only original two metadata fields')
 old_inverse=relation['original132_inverse_rows'];new_inverse=relation['current134_inverse_rows']
 need(len(old_inverse)==132 and len(new_inverse)==134 and sorted(set(new_inverse)-set(old_inverse))==CHANGED,'all original132 and exactly two new rows')
 need(all(new_inverse[n]==r for n,r in old_inverse.items()),'all original132 whole inverse rows unchanged')
 need(current['full_function_inverses']==new_inverse and current['spec']==relation['current_spec'],'entire current source identity tables')
 need(len(current['new_helpers'])==14 and len(current['complete_real_helpers'])==report['actual_executed_helper_count']==328,'all14 new helpers and328 executed helper bodies')
 for n,r in current['complete_real_helpers'].items():need(pin(r['whole_utf8'].encode())==ident(r),'every entire executed helper body identity')
 for n,r in relation['exact_two_additional_source_rows'].items():
  need(n in CHANGED and pin(r['before']['text'].encode())==ident(r['before']) and pin(r['after']['text'].encode())==ident(r['after']),'entire new source row before and after')
  value=r['before']['text'].encode()
  for e in r['exact_edits']:
   a=e['before'].encode();b=e['after'].encode();need(value.count(a)==1,'unique exact forward preimage');value=value.replace(a,b,1)
  need(value==r['after']['text'].encode(),'entire new source row forward')
  for e in reversed(r['exact_edits']):
   a=e['before'].encode();b=e['after'].encode();need(value.count(b)==1,'unique exact reverse preimage');value=value.replace(b,a,1)
  need(value==r['before']['text'].encode(),'entire new source row inverse')
 previous=copy.deepcopy(current);previous['spec']=relation['previous_spec'];previous['full_function_inverses']=old_inverse;previous_raw=enc(previous)
 need(pin(previous_raw)==PRIOR_PIN,'entire prior3032945 result reconstructed exactly')
 forward=copy.deepcopy(previous);forward['spec']=relation['current_spec'];forward['full_function_inverses']=new_inverse;need(enc(forward)==current_raw,'entire current3033625 result forward equality')
 differences=compare(previous,current);need(differences==difference['differences'],'complete recursively recomputed four differences')
 need([x['path']for x in differences]==report['difference_paths'] and len(differences)==report['difference_count']==4,'exact four actual metadata paths')
 need(difference['old']==report['inputs']['old_owner'] and difference['new']==report['current_owner'],'difference binds both actual result endpoints')
 need(report['returned_owner']==report['current_owner'] or (report['returned_owner']['decoded']==report['current_owner']['decoded'] and ident(report['returned_owner']['compressed'])==ident(report['current_owner']['compressed'])),'returned and current exact bytes share identity')
 ci=inner(d,'CURRENT_FILE_INFO.raw.json');need(ci['path']==report['current_owner']['compressed']['path'] and dict(bytes=ci['size'],sha256=ci['sha256'])==ident(report['current_owner']['compressed']),'independent actual current path has the exact reused payload identity')
 rb,rc=assemble(d,'READBACK',report['current_source_input_readback']);need(pin(rb)==READBACK_PIN,'entire actual input readback')
 readback=parse(rb);need(set(readback)=={'all_complete_final_reads','inputs','reads'} and readback['all_complete_final_reads']is True,'complete input reader schema')
 rows={}
 for e in readback['inputs']:
  need(set(e)=={'row','stat'} and set(e['row'])=={'path','bytes','sha256'},'entire actual input row')
  r=e['row'];s=e['stat'];need(r['path'] not in rows and len(s)==9 and all(type(x)is int for x in s),'unique nine-field integer identity')
  need(stat.S_ISREG(s[2]) and s[3]==1 and s[6]==r['bytes'],'regular single-link exact size');rows[r['path']]=e
 wanted=list(rows);seen={False:[],True:[]}
 for e in readback['reads']:
  need(set(e)=={'final','identity','path'} and type(e['final'])is bool and e['path']in rows,'each complete actual read')
  need(e['identity']==ident(rows[e['path']]['row']),'every actual read identity');seen[e['final']].append(e['path'])
 need(seen[False]==wanted and seen[True]==wanted and [e['final']for e in readback['reads']]==[False]*len(rows)+[True]*len(rows),'all initial reads then all final reads, exact order')
 need(all(r['path']in rows and rows[r['path']]['row']=={k:r[k]for k in('path','bytes','sha256')}for r in report['inputs'].values()),'all27 original fixed inputs included in complete actual readback')
 outputs.append(put(d,'COMPLETE_CURRENT_SOURCE_INPUT_READBACK.json',rb))
 results=dict(schema='r54.copy-phase64.owner134.complete-actual-custody-review.v1',status='PASS_COMPLETE_ORIGINAL_OWNER_RESULT_AND134_TO132_RELATION',checker=pin(Path(__file__).read_bytes()),actual_report=REPORT_PIN,transports=transports,input_transport=rc,outputs=outputs,previous_reconstructed=PRIOR_PIN,current_reconstructed=pin(current_raw),difference_paths=[x['path']for x in differences],original_inverse_rows=132,current_inverse_rows=134,new_helpers=14,executed_complete_helper_bodies=328,stable_inputs=len(rows),full_reads=len(readback['reads']),all_nine_field_integer_lexemes_preserved=True,current_path_reuses_exact_returned_payload_with_separate_actual_file_info=True,original_mcp_bytes_preserved=True,model_reexecuted_by_this_checker=False,H_process_executed=False,full_SOURCE_admission=None,native_qualification=None)
 out=put(d,'COMPLETE_ACTUAL_CUSTODY_REVIEW.json',enc(results));signal.alarm(0);print(json.dumps(dict(status=results['status'],report=out,stable_inputs=len(rows),full_reads=len(readback['reads'])),sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
