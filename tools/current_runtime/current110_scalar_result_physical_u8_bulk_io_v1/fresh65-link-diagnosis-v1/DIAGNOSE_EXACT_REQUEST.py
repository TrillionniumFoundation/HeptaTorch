#!/usr/bin/env python3
"""Read the exact failed link input and execute only the unchanged bounded HIA source model.
No compiler, linker, candidate application, CI job, or source mutation is executed.
"""
import argparse,gzip,hashlib,json,os,resource,signal,struct,time,traceback,types
from pathlib import Path
PINS={
 'request':(20766708,'5a9f1d03e634f5db70d34151084a85a2009ca775d6225d4e4f3a36555d30bf46'),
 'build':(87115,'8685f1e11614176ee0e20b38d63b565a8cbc612d668c24df3a2f159c078879ba'),
 'source':(309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
 'source_parser':(4069,'399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598'),
 'model':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.lstat();return{k:getattr(s,k)for k in F}
def loadmodule(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def read_sections(raw):
 need(len(raw)>=64,'whole ELF header')
 h=struct.unpack_from('<16sHHIQQQIHHHHHH',raw)
 need(h[0][:7]==b'\x7fELF\x02\x01\x01'and h[1:4]==(1,62,1)and h[11:]==(64,9,4),'original nine-section x86_64 object')
 need(h[6]+9*64<=len(raw),'whole ELF section table')
 ss=[struct.unpack_from('<IIQQQQIIQQ',raw,h[6]+i*64)for i in range(9)]
 need(ss[4][4]+ss[4][5]<=len(raw),'whole section-name table')
 names=raw[ss[4][4]:ss[4][4]+ss[4][5]];out=[]
 for i,s in enumerate(ss):
  need(s[4]+s[5]<=len(raw),'whole original section extent')
  need(s[0]<len(names)and b'\0'in names[s[0]:],'complete null-terminated section name')
  out.append(dict(index=i,name=names[s[0]:names.index(0,s[0])].decode(),type=s[1],flags=s[2],address=s[3],offset=s[4],bytes=s[5],link=s[6],info=s[7],alignment=s[8],entry_bytes=s[9]))
 return out
def alarm(_a,_b):raise TimeoutError('120second source-only diagnostic wall bound')
def main():
 parser=argparse.ArgumentParser()
 for name in PINS:parser.add_argument('--'+name.replace('_','-'),type=Path,required=True)
 parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();watched={};raws={}
 report=dict(schema='heptatorch.scalar-bulk.failed-link.complete-input-original-source-model.v1',status='FAIL_SOURCE_MODEL_DIAGNOSIS',native_executed=False,original_native_link_exit=2,original_native_branch_trace_observed=False,original14_caps_changed=False,original_model_step_limit=2000000,resources=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1<<30),qualification=None)
 def read(name):
  p=getattr(a,name);before=version(p);raw=p.read_bytes();after=version(p);need(before==after,'stable complete diagnostic input '+name);need((len(raw),pin(raw)['sha256'])==PINS[name],'entire frozen diagnostic input '+name);watched[name]=dict(path=str(p),before=before,content=pin(raw));raws[name]=raw;return raw
 failure=None
 try:
  data={name:read(name)for name in PINS}
  original=json.loads(data['build'])
  need(original['status']=='FAIL'and len(original['processes'])==65 and len(original['units'])==64,'actual original failed fresh65 report')
  last=original['processes'][-1];need(last['name']=='link'and last['exit_code']==2 and last['stdout_bytes']==last['stderr_bytes']==0 and last['stdout_EOF']and last['stderr_EOF'],'original unique link terminal')
  need((last['input_bytes'],last['input_sha256'])==PINS['request'],'same original failed native request')
  request=data['request'];need(request[:36]==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step','entire original fixed envelope')
  rows=[];allocations=[];cursor=4096;data_cursor=0;at=36;first_bad=None;text_bytes=0;text_padding=0
  for i,u in enumerate(original['units']):
   need(at+8<=len(request),'whole object length field');size=struct.unpack_from('<Q',request,at)[0];at+=8;need(64<=size<=1048576 and at+size<=len(request),'original per-object request bounds')
   obj=request[at:at+size];need(size==u['object_bytes']and pin(obj)['sha256']==u['object_sha256'],'whole actual original object '+u['name'])
   process=original['processes'][i];need(process['name']==u['name']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and process['stderr_bytes']==0 and process['stdout_bytes']==size and process['stdout_sha256']==u['object_sha256'],'same original compilation output')
   ss=read_sections(obj);need(ss[1]['name']=='.text'and ss[1]['alignment']==16,'original text section alignment')
   for s in ss:
    if s['flags']&2 and s['type']!=7:
     alignment=s['alignment']or 1;need(alignment<=4096 and not(alignment&(alignment-1)),'original section alignment precondition')
     writable=bool(s['flags']&1);before=data_cursor if writable else cursor;aligned=(before+alignment-1)&-alignment
     bad=aligned>16777216 or s['bytes']>16777216-aligned
     row=dict(unit=i,name=u['name'],section_index=s['index'],section=s['name'],global_section_index=i*9+s['index'],request_object_start=at,request_section_start=at+s['offset'],flags=s['flags'],type=s['type'],bytes=s['bytes'],alignment=alignment,cursor_field=48 if writable else 40,cursor_before=before,aligned_start=aligned,end=aligned+s['bytes'],alignment_bytes=aligned-before,section_guard_refuses=bad)
     if bad and first_bad is None:first_bad=dict(row)
     allocations.append(row)
     if writable:data_cursor=row['end']
     else:cursor=row['end']
     if s['name']=='.text':text_bytes+=s['bytes'];text_padding+=aligned-before
   rows.append(dict(index=i,name=u['name'],request_start=at,object=pin(obj),all9_sections=ss,source_sha256=u['source_sha256']));at+=size
  need(at==len(request),'all64 object payloads plus exact request EOF')
  layout=dict(text_bytes=text_bytes,alignment_bytes=text_padding,code_end=cursor,data_bytes=data_cursor,page_rounded_code_extent=(cursor+4095)//4096*4096,original_image_cap=16777216,unrounded_code_excess=cursor-16777216,first_failing_allocation=first_bad)
  need((text_bytes,text_padding,cursor,layout['page_rounded_code_extent'])==(16778261,435,16782792,16785408),'repeat exact initial whole64 content layout without native rerun')
  need(data_cursor==0 and first_bad is not None,'original code allocation exceeds fixed cap with no writable data extent')
  source=loadmodule('fixed_original_source_parser',data['source_parser'],a.source_parser);model=loadmodule('fixed_original_whole_source_model',data['model'],a.model)
  fs={n:model.parse(body)for n,body in source.functions(data['source']).items()};need(len(fs)==44,'all original44 functions')
  typed=model.validate(fs);output=bytearray(16777216);work=bytearray(33554432);vm=model.VM(fs,cuts={('f1','b68')});cut_record=None
  try:
   result=vm.run('f0',[request,output,work]);raise AssertionError('original source did not reach expected section-cap refusal; returned '+str(result))
  except model.Cut as cut:
   need((cut.function,cut.block)==('f1','b68'),'original complete source reaches image-bound rejection')
   need(len(cut.values)==2 and cut.values[0]is request and cut.values[1]is work,'original rejection receives unchanged request and exact working buffer')
   bad=first_bad;meta=16384+48*bad['global_section_index'];values=struct.unpack_from('<6Q',work,meta);need(values==(bad['request_section_start'],bad['bytes'],bad['flags'],0,bad['type'],bad['alignment']),'entire pending original section metadata at source refusal')
   need(struct.unpack_from('<Q',work,8)[0]==bad['unit']*9,'all preceding original modules completed')
   need(struct.unpack_from('<Q',work,bad['cursor_field'])[0]==bad['cursor_before'],'actual source-model cursor matches complete object layout')
   need(not any(output),'original model refuses before any executable image output')
   cut_record=dict(function=cut.function,block=cut.block,all_pending_section_words=list(values),work_section_count=struct.unpack_from('<Q',work,8)[0],work_code_cursor=struct.unpack_from('<Q',work,40)[0],work_data_cursor=struct.unpack_from('<Q',work,48)[0],original_f1_refusal_return=0,original_f0_caller_refusal_return=4294967295)
  trace=dict(steps=vm.steps,ordered_calls=vm.calls,complete_loads=vm.loads,complete_stores=vm.stores)
  trace_path=a.output/'COMPLETE_SOURCE_MODEL_TRACE.json.gz'
  with trace_path.open('wb')as out:
   with gzip.GzipFile(fileobj=out,filename='',mode='wb',mtime=0)as gz:
    for piece in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(trace):gz.write(piece.encode())
    gz.write(b'\n')
  trace_raw=trace_path.read_bytes()
  report.update(status='PASS_EXACT_REQUEST_AND_BOUNDED_ORIGINAL_SOURCE_REACH_SECTION_CAP_REFUSAL',complete64_objects=rows,all_allocated_sections=allocations,layout=layout,all44_typed_source=typed,source_model_cut=cut_record,source_model_steps=vm.steps,source_model_trace=pin(trace_raw),source_model_output=pin(output),source_model_work=pin(work),source_model_is_native_branch_trace=False,full_link_request=pin(request),original_actual_processes=65,original_actual_object_compilations=64)
 except BaseException as e:
  failure=e;report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 finally:
  try:
   for name,row in watched.items():
    p=Path(row['path']);need(version(p)==row['before']and p.read_bytes()==raws[name],'whole diagnostic input unchanged after source model '+name)
   report['all_diagnostic_input_bytes_and_current_versions_unchanged']=True
  except BaseException as e:
   failure=failure or e;report['input_stability_error']=traceback.format_exc();report['status']='FAIL_SOURCE_MODEL_DIAGNOSIS'
  report['inputs']=watched;report['elapsed_seconds']=time.monotonic()-start
  raw=enc(report);(a.output/'REPORT.json').write_bytes(raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),layout=report.get('layout'),cut=report.get('source_model_cut'),steps=report.get('source_model_steps'),elapsed_seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
