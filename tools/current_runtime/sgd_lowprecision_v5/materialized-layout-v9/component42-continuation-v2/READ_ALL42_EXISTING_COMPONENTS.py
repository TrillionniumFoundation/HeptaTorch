#!/usr/bin/env python3
"""Read existing complete ordinary-component records; execute no HIA or Torch."""
import argparse,hashlib,json,resource,signal,time
from pathlib import Path
FIELDS=['dtype','rank','shape','strides','count','logical_bits','storage_words','version','requires_grad']
MAP=[('initial-parameter','parameter_before'),('initial-gradient','gradient_before'),('negative','negative'),('decay','decay'),('final-parameter','parameter_before'),('final-gradient','gradient_before'),('unary-final-parameter','parameter_before'),('unary-final-gradient','gradient_before')]
LABELS=['initial-parameter','initial-gradient','negative','decay','clone-equivalent-fields','input-parameter-unchanged','input-gradient-unchanged','unary-input-parameter-unchanged','unary-input-gradient-unchanged']
REF={'bytes':1216630,'sha256':'d5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503','git_blob_sha':'1b3261ecdabd960fcd0c66e92b995a57d27f026e'}
SOURCE={'bytes':15869839,'sha256':'3625a03be0d08625fca7ada37424ba972606e3f1ed75e9d31353c97510823547','git_blob_sha':'9e79041d9cd1ed498e3179595a1304d3a55246bd'}
PROFILE={'bytes':94435,'sha256':'e34eeb63596169a7c49cf62c4980d097485a3e6c7c90415335a63b19f4f2e8f2','git_blob_sha':'cc6a79764e8bef8858b182134721a1da0bf0dca8'}
LIMITS={'AS':2147483648,'CPU':90,'child_wall':120,'nice':19,'outer_wall':150}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def need(v,m):
 if not v:raise ValueError(m)
def eq(a,b,m):need(canon(a)==canon(b),m)
def read(p):
 b=p.read_bytes();return b,json.loads(b)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
 start=time.monotonic();cpu=time.process_time();rows=[];checks=0
 rb,ref=read(a.root/'actual-materialized-reference-v1/result/REPORT.json');eq(pin(rb),REF,'fixed reference bytes');need(len(ref['cases'])==42 and ref['Torch_executed'] is True,'original42')
 for i in range(42):
  d=a.root/('actual-materialized-components-v1' if i<2 else 'actual-materialized-components-v2')/('case-%02d'%i)
  raw,j=read(d/'result/REPORT.json');tb,t=read(d/'TERMINAL.json');qb,q=read(d/'REQUEST.json')
  need(j['status']=='PASS_ORDINARY_MATERIALIZED_COMPONENT_AND_FIXED_TORCH_BITS_ONLY' and j['reference_index']==i,'successful exact index')
  eq(j['source'],SOURCE,'fixed runtime');eq(j['profile'],PROFILE,'fixed profile');eq(j['original42_reference'],REF,'fixed oracle');eq(t['limits'],LIMITS,'unchanged limits')
  need(t['exit_code']==0 and t['original_resource_gate_pass'] is True and t['outer_timeout'] is False and t['stdout_EOF'] is True and t['stderr_EOF'] is True and t['reaped'] is True and t['retry_count']==0 and t['controls_after_equal'] is True,'real terminal')
  need(t['child_total_CPU_seconds']<=90 and t['elapsed_seconds']<=150,'observed resource limit');need(type(j['steps'])is int and 0<j['steps']<=20000000,'one cumulative VM budget')
  need(j['Torch_reexecuted'] is False and j['native_HIA_executed'] is False and j['whole_Owner_qualification'] is False and j['aggregate_cgroup_qualification'] is False and j['atomic_constructor_resource_PASS'] is False,'scope')
  eq(j['whole_package_before'],j['whole_package_after'],'complete package physical/content binding');eq(j['reference_fields'],FIELDS,'exact fields');eq([x['label'] for x in j['comparisons']],LABELS,'all9 comparisons')
  need(all(x['differences']==[] and x['fields']==FIELDS for x in j['comparisons']),'reported zero differences')
  snapshots=j['snapshots'];eq([x['label'] for x in snapshots],[x[0] for x in MAP],'all8 snapshots')
  stages=ref['cases'][i]['stages'];need(j['name']==ref['cases'][i]['name'],'case name')
  observed={x['label']:x['value'] for x in snapshots}
  for sl,rl in MAP:
   for f in FIELDS:eq(observed[sl][f],stages[rl][f],'%s/%s/%s'%(i,sl,f));checks+=1
  for f in FIELDS:eq(observed['decay'][f],stages['cloned'][f],'%s/clone/%s'%(i,f));checks+=1
  streams={}
  for n in ('stdout','stderr'):
   b=(d/(n+'.bin')).read_bytes();eq(pin(b),t[n],'%s stream'%n);streams[n]=pin(b)
  eq(q['argv'],t['argv'],'request argv');eq(q['limits'],t['limits'],'request limits')
  rows.append(dict(index=i,name=j['name'],report=pin(raw),request=pin(qb),terminal=pin(tb),CPU=t['child_total_CPU_seconds'],wall=t['elapsed_seconds'],steps=j['steps'],geometry=j['geometry_inner_observations'],streams=streams,all81_field_comparisons_equal=True,whole_package_before_after_equal=True))
 need(checks==42*81,'full81 per case');cpu_used=time.process_time()-cpu;wall=time.monotonic()-start;need(cpu_used<=10 and wall<=15,'reader original budget')
 result=dict(schema='heptatorch.lowprecision.materialized42.complete-existing-record-readback.v1',status='PASS_ALL42_EXISTING_COMPONENT_RECORDS_AND_FIXED_REFERENCE_FIELDS',controller=pin(Path(__file__).read_bytes()),reference=REF,source=SOURCE,profile=PROFILE,rows=rows,cases=42,field_comparisons=checks,maximum_CPU=max(x['CPU'] for x in rows),maximum_wall=max(x['wall'] for x in rows),maximum_steps=max(x['steps'] for x in rows),CPU_seconds=cpu_used,wall_seconds=wall,scope=dict(report_fields_recompared=True,actual_streams_whole_hash=True,old40_schema_failures_not_modified=True,HIA_executed=False,Torch_executed=False,native_executed=False,whole_VM_trace_reinterpreted=False,descriptor_or_Owner_validity_proved=False,aggregate_cgroup_qualification=False,atomic_constructor_resource_PASS=False,new_qualification=False))
 (a.output/'REPORT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(status=result['status'],cases=42,field_comparisons=checks,maximum_CPU=result['maximum_CPU'],maximum_wall=result['maximum_wall'],maximum_steps=result['maximum_steps'],CPU_seconds=cpu_used,report=pin((a.output/'REPORT.json').read_bytes())),sort_keys=True))
if __name__=='__main__':main()

