#!/usr/bin/env python3
"""Whole64 source call census and exact immutable source-result transport."""
import base64,hashlib,io,json,os,re,resource,signal,time,zipfile
from pathlib import Path
S=Path('/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1')
OLD=Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/package')
NEW=S/'complete113-v1/package'
ROOT='source82/tools/current_runtime/source/'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'exclusive write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole readback')
def census(package,expected):
 profile_raw=(package/'PROFILE.json').read_bytes();need({k:pin(profile_raw)[k]for k in ('bytes','sha256')}==expected,'whole profile')
 profile=json.loads(profile_raw);rows=[];allrefs=[]
 for rel,identity in sorted(profile['files'].items()):
  if not rel.startswith(ROOT+'units/') or not rel.endswith('.hepta'):continue
  p=package/rel;b=p.read_bytes();need({k:pin(b)[k]for k in ('bytes','sha256')}==identity,'whole bound unit')
  external={x.decode()for x in re.findall(rb'^fn (\w+)\([^\n]* external\(\)$',b,re.M)}
  entries=[]
  for line_no,line in enumerate(b.splitlines(),1):
   m=re.search(rb'"function":"([^"]+)"',line)
   if m and m[1].decode()in external:entries.append({'line':line_no,'callee':m[1].decode()})
  rows.append({'path':rel,'content':pin(b),'external_declarations':sorted(external),'imported_calls':entries,'count':len(entries)})
  allrefs.append((p,b))
 need(len(rows)==64,'whole64 units')
 for p,b in allrefs:need(p.read_bytes()==b,'whole original unit final unchanged')
 need((package/'PROFILE.json').read_bytes()==profile_raw,'whole profile final unchanged')
 return {'profile':pin(profile_raw),'units':rows,'total_imported_call_occurrences':sum(x['count']for x in rows)}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 t=time.monotonic();cpu=time.process_time();out=S/'source-custody-v1';need(not out.exists(),'new custody');out.mkdir()
 old=census(OLD,{'bytes':25160,'sha256':'367c5e72f88925a79afb05f649e9d01830ccda57eea2266a7177b0e12cbf905d'})
 new=census(NEW,{'bytes':29120,'sha256':'f393e96853e4e8cd8a6cdec1d9ba2214193290e1a353c2011130c6d3480f994a'})
 need(old['total_imported_call_occurrences']==27806,'original27806 whole-source census')
 full={'schema':'heptatorch.f64-seed.whole64-imported-call-occurrences.v1','before':old,'after':new,'native_executed':False}
 fullraw=enc(full);put(out/'COMPLETE_IMPORT_OCCURRENCES.json',fullraw)
 def compact(side):
  result={k:v for k,v in side.items()if k!='units'};result['units']=[]
  for row in side['units']:
   reduced={k:v for k,v in row.items()if k!='imported_calls'};counts={}
   for occurrence in row['imported_calls']:counts[occurrence['callee']]=counts.get(occurrence['callee'],0)+1
   need(sum(counts.values())==row['count'],'full occurrence count grouping')
   reduced['call_counts_by_callee']=counts;result['units'].append(reduced)
  return result
 cr={'schema':'heptatorch.f64-seed.whole64-imported-call-census.v2','before':compact(old),'after':compact(new),'full_occurrences':pin(fullraw),'native_executed':False}
 censusraw=enc(cr);put(out/'IMPORT_CENSUS.json',censusraw)
 payloads=[('PATCH.json',S/'generated-source-v2/PATCH.json'),('SOURCE_REPORT.json',S/'complete113-v1/REPORT.json'),('IMPORT_CENSUS.json',out/'IMPORT_CENSUS.json')]
 rawrows=[]
 for name,path in payloads:
  b=path.read_bytes();need(len(b)<1048576,'bounded exact text')
  parts=[]
  for i in range(0,len(b),32000):
   q=out/'raw'/name/('part-%03d.txt'%(i//32000));part=b[i:i+32000];put(q,part);parts.append({'path':str(q),'offset':i,'content':pin(part)})
  need(b''.join(Path(x['path']).read_bytes()for x in parts)==b,'exact text inverse')
  rawrows.append({'name':name,'original_path':str(path),'content':pin(b),'parts':parts})
 proofs=[('COMPLETE_ASSEMBLY_RELATION.json',S/'static-source-v2/COMPLETE_ASSEMBLY_RELATION.json'),('COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',S/'complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json'),('COMPLETE_IMPORT_OCCURRENCES.json',out/'COMPLETE_IMPORT_OCCURRENCES.json')]
 proofrows=[];bio=io.BytesIO()
 with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,path in proofs:
   b=path.read_bytes();proofrows.append({'member':name,'original_path':str(path),'content':pin(b)});z.writestr(name,b)
 zb=bio.getvalue();put(out/'complete-source-inverses.zip',zb)
 with zipfile.ZipFile(io.BytesIO(zb))as z:
  need(z.testzip()is None and z.namelist()==[x['member']for x in proofrows],'whole ZIP population/CRC')
  for row in proofrows:need(z.read(row['member'])==Path(row['original_path']).read_bytes(),'whole ZIP member byte inverse')
 carriers=[]
 for i in range(0,len(zb),24576):
  b=zb[i:i+24576];j={'schema':'heptatorch.exact-binary-original-transport.v1','offset':i,'content':pin(b),'encoding':'base64','data':base64.b64encode(b).decode()};q=out/'proof-carriers'/('part-%03d.json'%(i//24576));put(q,enc(j));carriers.append({'path':str(q),'content':pin(enc(j)),'binary':pin(b),'offset':i})
 need(b''.join(base64.b64decode(json.loads(Path(x['path']).read_bytes())['data'],validate=True)for x in carriers)==zb,'whole ZIP carrier inverse')
 source_report=json.loads((S/'complete113-v1/REPORT.json').read_bytes())
 index={'schema':'heptatorch.f64-seed-complete-source-custody.v1','status':'PASS_WHOLE_SOURCE_ORIGINALS_CUSTODY_ONLY','raw_payloads':rawrows,'proof_archive':{'content':pin(zb),'path':str(out/'complete-source-inverses.zip'),'members':proofrows,'carriers':carriers},'source_result':{'status':source_report['status'],'CPU_seconds':source_report['CPU_seconds'],'wall_seconds':source_report['wall_seconds']},'imported_calls':new['total_imported_call_occurrences'],'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-t,'physical_ns_copied_to_derived_metadata':False}
 need(index['CPU_seconds']<=10 and index['wall_seconds']<=15,'original source custody bounds')
 put(out/'INDEX.json',enc(index));signal.alarm(0);print(json.dumps({'status':index['status'],'index':pin(enc(index)),'raw_rows':len(rawrows),'proof_parts':len(carriers),'imported_calls':index['imported_calls'],'source_result':index['source_result']}),flush=True)
if __name__=='__main__':main()
