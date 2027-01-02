#!/usr/bin/env python3
"""Preserve one completed clone44 run and compare original observations; no tensor execution."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path
LIMITS=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19)
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
CPU=time.process_time();WALL=time.monotonic()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only write')
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular original')
 return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
class Number(str):pass
def tokens(b):return json.loads(b,parse_int=Number,parse_float=Number,parse_constant=lambda s:(_ for _ in()).throw(ValueError('nonstandard JSON number '+s)))
def diff(a,b,p='$'):
 if type(a)is not type(b):return[dict(path=p,kind='type',actual=type(a).__name__,expected=type(b).__name__)]
 if isinstance(a,dict):
  out=[]
  for k in sorted(a.keys()|b.keys()):
   if k not in a or k not in b:out.append(dict(path=p+'.'+k,kind='missing',actual=k in a,expected=k in b))
   else:out.extend(diff(a[k],b[k],p+'.'+k))
  return out
 if isinstance(a,list):
  out=[]if len(a)==len(b)else[dict(path=p,kind='length',actual=len(a),expected=len(b))]
  for i,(x,y)in enumerate(zip(a,b)):out.extend(diff(x,y,p+'['+str(i)+']'))
  return out
 return[]if a==b else[dict(path=p,kind='exact_numeric_token'if isinstance(a,Number)else'value',actual=a,expected=b)]
def frames(b,magic):
 at=0
 while at<len(b):
  need(at+16<=len(b),'full frame header');m,n=struct.unpack_from('<8sQ',b,at);end=at+16+n
  need(m==magic and end<=len(b),'full frame extent');yield b[at+16:end],b[at:end];at=end
 need(at==len(b),'full stream EOF')
def wire(path,row):
 qraw=(path/'requests.frames.bin').read_bytes();rraw=(path/'responses.frames.bin').read_bytes()
 qs=list(frames(qraw,b'HTOWNR01'));rs=list(frames(rraw,b'HTOWNS01'));ev=[json.loads(x)for x in(path/'frames.jsonl').read_bytes().splitlines()]
 need(len(qs)==len(rs)==len(ev),'every original frame/event')
 out=dict(frames=len(qs),requests=pin(qraw),responses=pin(rraw),opcodes={},public53=[],expected_rank_refusals=[],unexpected_replies=[],clone143=0,clone18=0,clone_commands=[],query_commands=[],query144=0,backwards=0)
 for i,((q,qw),(r,rw),e)in enumerate(zip(qs,rs,ev),1):
  need(e['frame']==i and e['request']=={k:pin(qw)[k]for k in('bytes','sha256')}and e['response']=={k:pin(rw)[k]for k in('bytes','sha256')},'whole original event join')
  need(len(q)>=32 and len(r)>=32 and q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067'),'full lawful envelopes')
  n,extent=struct.unpack_from('<2Q',q,8);m,v,nr,status=struct.unpack_from('<8s3Q',r)
  need(extent==len(q)and len(q)>=32+n*64 and m==b'HTORSP03'and v==3 and status==e['status'],'complete protocol identity')
  words=[list(struct.unpack_from('<8Q',q,32+64*j))for j in range(n)]
  for w in words:out['opcodes'][str(w[0])]=out['opcodes'].get(str(w[0]),0)+1
  if status:
   expected=False
   if status==1 and n==1 and nr==0 and len(r)==32:
    w=words[0];matches=[x for x in row.get('layout_intervals',[])if x['before']<i<=x['after']]
    expected=len(matches)==1 and matches[0]['kind']=='clone'and(matches[0].get('exception')or{}).get('type')=='RuntimeError'and w==[143,matches[0]['input_handle'],matches[0]['format_code'],0,0,0,0,0]and((w[2]==2 and len(row['spec']['shape'])!=4)or w[2]==3)
   out['expected_rank_refusals'if expected else'unexpected_replies'].append(dict(frame=i,status=status,words=words))
   if expected:out['clone_commands'].append(dict(frame=i,words=words[0],status=status,value=None,payload=None))
   continue
  need(nr==n,'whole successful reply population');at=32
  for w in words:
   need(at+32<=len(r),'full reply header');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
   need(op==w[0]and at+size<=len(r),'whole response association');payload=r[at:at+size];at+=size
   if error or op==145:out['unexpected_replies'].append(dict(frame=i,words=w,error=error,value=value,payload=pin(payload)))
   if op==53:need(error==0 and value==1 and payload==b'','successful public53');out['public53'].append(i)
   if op==143:out['clone143']+=1
   if op==18:out['clone18']+=1
   if op in(18,143):out['clone_commands'].append(dict(frame=i,words=w,status=0,error=error,value=value,payload=pin(payload)))
   if op==144:out['query144']+=1;out['query_commands'].append(dict(frame=i,words=w,value=value,payload=pin(payload)))
   if op in(57,58):out['backwards']+=1
  need(at==len(r),'full response EOF')
 expected_noarg=row['spec']['expected_noarg_opcode']
 need(expected_noarg==(18 if row['spec']['dtype']==4 and row['spec']['requires_grad']else 143),'frozen exact legacy noarg domain')
 copies=[];queries=[]
 for interval in row['layout_intervals']:
  selected=[x for x in out['clone_commands']if interval['before']<x['frame']<=interval['after']]
  selected_queries=[x for x in out['query_commands']if interval['before']<x['frame']<=interval['after']]
  if interval['kind']=='query':
   need(not selected and len(selected_queries)==1,'exact query command census');z=selected_queries[0]
   need(z['words']==[144,interval['input_handle'],interval['format_code'],0,0,0,0,0]and z['payload']==pin(b'')and z['value']in(0,1)and interval['boolean']==bool(z['value']),'full query identity and result')
   queries.extend(selected_queries)
  else:
   expected=expected_noarg if interval['format_name']=='omitted'else 143
   need(interval['expected_opcode']==expected and not selected_queries and len(selected)==1,'one prescribed clone command')
   z=selected[0];need(z['words']==[expected,interval['input_handle'],0 if expected==18 else interval['format_code'],0,0,0,0,0],'exact clone opcode/handle/format/all reserved words')
   if z['status']==0:need(z['value']==interval['output_handle']and z['value']!=interval['input_handle']and z['payload']==pin(b'')and interval['exception']is None and interval['identity']is False,'distinct complete ordinary clone')
   else:need((interval.get('exception')or{}).get('type')=='RuntimeError'and interval['output_handle']is None and expected==143,'exact recorded ordinary rank refusal')
   copies.extend(selected)
 need(len(copies)==len(out['clone_commands'])==7 and len(queries)==len(out['query_commands'])==4,'all7 clones and4 queries uniquely accounted')
 out['all_prescribed_noarg_and_explicit_commands_exact']=True
 tb=(path/'transport.json').read_bytes();t=json.loads(tb);out['transport']=pin(tb)
 out['transport_complete']=bool(t.get('process_stopped')and t.get('clean_eof')and t.get('exit_code')==0 and not t.get('cleanup_errors')and t.get('attempted_frames')==t.get('completed_frames')==len(qs)and t.get('stderr',{}).get('bytes')==t.get('stdout_after_responses',{}).get('bytes')==0 and t.get('automatic_request_retry')is False)
 out['three_audits_at_original_intervals']=len(out['public53'])==len(row.get('public53',[]))==3 and all(x['before']<i<=x['after']for x,i in zip(row['public53'],out['public53']))
 return out
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);ap.add_argument('--application-job',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 qb=a.request.read_bytes();need(pin(qb)['sha256']==a.request_sha256=='4ba0a2e0d492c408c3abfa4d8a8e6b4eab3185cb7b2d8a7a8a4dc8be6162da43','frozen request')
 q=json.loads(qb);need(q['kind']=='candidate-native'and q['cohort']==dict(cases=44,stages=132)and q['cohort_name']=='lowprecision-clone-noarg-and-preserve44'and q['schema']=='heptatorch.lowprecision-clone-noarg-and-preserve.once-request.v1','fixed original cohort')
 base=a.request.parent;run=Path(q['output']).parent;rp=Path(q['worker_report_path']);tp=run/'process'/'TERMINAL.json'
 need(rp.is_file()and tp.is_file(),'completed original report and terminal exist')
 rb=rp.read_bytes();tb=tp.read_bytes();r=json.loads(rb);t=json.loads(tb);need(t.get('request')==pin(qb),'terminal exact request')
 refb=Path(q['reference']['path']).read_bytes();need(pin(refb)==q['reference']['content'],'whole original reference')
 pb=Path(q['plan']['path']).read_bytes();need(pin(pb)==q['plan']['content'],'whole original plan')
 plan=json.loads(pb);ref=json.loads(refb);need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT'and len(ref['cases'])==44 and sum(len(x['stages'])for x in ref['cases'])==132,'full fixed reference')
 need(not a.output.is_relative_to(base),'custody output outside all immutable original inputs');a.output.mkdir(parents=True,exist_ok=False)
 paths=set(p for p in base.rglob('*')if p.is_file())
 for n in('REQUEST.json','REPORT.json','COMPLETE_REQUEST_INVERSE.json','COMPLETE_ADMITTED_INPUTS.json','ACTUAL_NATIVE44_REPORT.v1.json'):
  p=base/n
  if p.is_file():paths.add(p)
 original={};members=[]
 for p in sorted(paths):
  ph=physical(p);b=p.read_bytes();need(ph==physical(p),'stable original');rel=p.relative_to(base).as_posix();s=p.stat()
  need('..'not in Path(rel).parts,'safe member');original[rel]=(p,ph,pin(b));members.append(dict(path=rel,content=pin(b),mode=str(stat.S_IMODE(s.st_mode)),mtime_ns=str(s.st_mtime_ns),physical_decimal_strings=ph))
 ar=tokens(rb);er=tokens(refb);pr=tokens(pb);planned={int(x['case']):x for x in pr['cases']};actual={int(x['case']):x for x in ar['cases']};expected={int(x['case']):x for x in er['cases']}
 need(len(actual)==len(ar['cases'])and len(expected)==44,'unique original cases')
 stage_rows=[];wire_rows=[];errors=[]
 for spec in plan['cases']:
  i=spec['case'];row=dict(case=i,attempted=i in actual,stages=[],differences=[],missing_reference_stages=3)
  if i in actual:
   x=actual[i];want=expected[i];row['differences']=diff(x['spec'],want['spec'],'$.spec')+diff(x['spec'],planned[i],'$.PLAN.spec')
   cp=Path(q['output'])/('case-%03d.RESULT.json'%i);need(cp.is_file()and tokens(cp.read_bytes())==x,'complete individual case matches aggregate')
   for j,v in enumerate(x['stages']):
    differences=diff(v,want['stages'][j])if j<3 else[dict(path='$',kind='extra_stage')]
    row['stages'].append(dict(index=j,label=v.get('stage',v.get('label')),differences=differences,all_fields_equal=not differences))
   row['missing_reference_stages']=3-min(3,len(x['stages']))
   try:wire_rows.append(dict(case=i,result=wire(Path(q['output'])/('case-%03d'%i),json.loads(cp.read_bytes()))))
   except BaseException as e:errors.append(dict(case=i,type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
  stage_rows.append(row)
 count=sum(len(x['stages'])for x in stage_rows);different=sum(len(x['differences'])+sum(len(v['differences'])for v in x['stages'])for x in stage_rows);complete=count==132 and different==0 and all(x['attempted']and x['missing_reference_stages']==0 for x in stage_rows)
 review=dict(schema='heptatorch.clone44.independent-original-132stage-review.v1',status='PASS_EXACT132'if complete else'FAIL_OR_PARTIAL_EXACT132',application_job=a.application_job,original_report=pin(rb),original_terminal=pin(tb),fixed_reference=pin(refb),observed_stages=count,differences=different,stages=stage_rows,wire=wire_rows,wire_errors=errors,all_numeric_tokens_preserved=True,new_tensor_or_reference_execution=False)
 vp=put(a.output/'INDEPENDENT_STAGE_AND_WIRE_REVIEW.json',enc(review))
 Z=a.output/'COMPLETE_NATIVE44_ORIGINALS.zip'
 with zipfile.ZipFile(Z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False)as z:
  for m in members:
   p,ph,w=original[m['path']];b=p.read_bytes();need(physical(p)==ph and pin(b)==w,'stable complete original')
   i=zipfile.ZipInfo(m['path'],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|int(m['mode']))<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 zb=Z.read_bytes()
 with zipfile.ZipFile(Z)as z:
  need(z.namelist()==[m['path']for m in members],'complete member census')
  for m,i in zip(members,z.infolist()):
   b=z.read(i);need(pin(b)==m['content'],'complete restored original')
   h=struct.unpack_from('<4s5H3I2H',zb,i.header_offset);need(h[0]==b'PK\x03\x04'and h[3]==8 and h[2]==i.flag_bits and not(h[2]&8),'whole ZIP local header')
   at=i.header_offset+30+h[-2]+h[-1];d=zlib.decompressobj(-15);plain=d.decompress(zb[at:at+i.compress_size])+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and plain==b and(zlib.crc32(b)&0xffffffff)==i.CRC,'DEFLATE EOF CRC and full bytes')
   p,ph,w=original[m['path']];need(physical(p)==ph and pin(p.read_bytes())==w,'original bytes and physical unchanged')
 need(zb[-22:-18]==b'PK\x05\x06'and struct.unpack_from('<H',zb,len(zb)-2)[0]==0,'complete ZIP EOF')
 ix=dict(schema='heptatorch.clone44.complete-native-custody.v1',status='PASS_ALL_EXISTING_ORIGINALS_AND_COMPLETE_ZIP_INVERSE',application_job=a.application_job,source_root=str(base),archive=pin(zb),members=members,member_count=len(members),decoded_bytes=sum(m['content']['bytes']for m in members),original_report=pin(rb),original_terminal=pin(tb),independent_review=vp,originals_unchanged=True,new_tensor_or_reference_execution=False)
 ip=put(a.output/'INDEX.json',enc(ix));small=[]
 for name,b in [('REPORT.json',rb),('TERMINAL.json',tb),('REQUEST.json',qb),('INDEPENDENT_STAGE_AND_WIRE_REVIEW.json',enc(review))]:
  packed=zlib.compress(b,9);small.append(dict(name=name,content=pin(b),compressed=pin(packed),zlib_base64=base64.b64encode(packed).decode()))
 cap=put(a.output/'CORE_ORIGINALS_CAPSULE.json',enc(dict(schema='heptatorch.exact-original-zlib-capsule.v1',files=small)))
 final=dict(schema='heptatorch.clone44.actual-custody-review.v1',status=ix['status'],application_job=a.application_job,original_application_status=r.get('status'),original_terminal_status=t.get('status'),original_exit_code=t.get('exit_code'),all132_exact=complete,observed_stages=count,differences=different,wire_errors=len(errors),all44_wire_clean=len(wire_rows)==44 and not errors and all(not x['result']['unexpected_replies']and x['result']['transport_complete']and x['result']['three_audits_at_original_intervals']for x in wire_rows),archive=ix['archive'],index=ip,core_capsule=cap,review=vp,members=len(members),decoded_bytes=ix['decoded_bytes'],CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-WALL,limits=LIMITS,new_tensor_or_reference_execution=False)
 fp=put(a.output/'REPORT.json',enc(final));print(json.dumps(final|dict(report=fp)),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
