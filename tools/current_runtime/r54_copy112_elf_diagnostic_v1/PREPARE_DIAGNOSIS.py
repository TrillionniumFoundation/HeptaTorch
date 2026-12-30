#!/usr/bin/env python3
"""Freeze a new read-only diagnosis from the complete, previously run 128-object controller."""
import ast, hashlib, json, shutil
from pathlib import Path

D=Path(__file__).resolve().parent
W=Path('/workspace/scratch/d5c0a953b5f8')
N=W/'precision-copy112-supervised65-v1'
L=W/'numeric-recovery-v2/logical-not-machine-next-v2'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-copy112-autograd-complete128-link-diagnostic-controls-v1'
O=H+'/r54-copy112-autograd-complete128-link-diagnostic-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=str(path),**pin(b))
def save(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 assert not p.exists() or p.read_bytes()==b
 p.write_bytes(b);return row(p,b)
def exact(path,size,sha):
 b=Path(path).read_bytes();assert pin(b)==dict(bytes=size,sha256=sha);return b

original=exact(D/'original/DIAGNOSE_COMPLETE128.py',15645,'238c27e59d1bb0c93bc98609397bdd7c304b75857b0d606d368cbae39dccf596')
old_raw=exact(L/'actual-original65/build.json',108775,'ead63188bd6bd7c46ab889e512c9fc4f3e7402663de803efcf970c1e1a5b5fa9')
new_raw=exact(N/'actual-failure-v1/build.json',87178,'5bcc9cad446e80aca96cee7e754b88ccab216e7466c819d3f28057b0c012f469')
old_index=exact(L/'original/SOURCE_INDEX.actual.json',41254,'f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e')
new_index=exact(N/'ready/SOURCE_INDEX.actual.json',41792,'6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad')
inspector=exact(N/'original/tools/stack_budget/inspect_stack.py',4962,'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
header=exact(N/'original/CHECK_COMPLETE_ORIGINAL_HEADER.py',24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')
linker=exact(D/'original/CURRENT_LINKER_SOURCE.hepta',309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0')
for name,b in [('ORIGINAL_BUILD.json',old_raw),('FAILED_BUILD.json',new_raw),('ORIGINAL_SOURCE_INDEX.json',old_index),('CURRENT_SOURCE_INDEX.json',new_index),('inspect_stack.py',inspector),('CHECK_COMPLETE_ORIGINAL_HEADER.py',header)]:save('original/'+name,b)

builds={'original':json.loads(old_raw),'candidate':json.loads(new_raw)}
indexes={'original':json.loads(old_index),'candidate':json.loads(new_index)}
roots={'original':H+'/r54-logical-not-supervised65-actual-v1/cold','candidate':H+'/r54-copy112-autograd-supervised65-actual-v1/cold'}
source_indexes={'original':row(H+'/r54-logical-not-source110-v1/SOURCE_INDEX.json',old_index),'candidate':row(H+'/r54-copy112-autograd-source110-v1/SOURCE_INDEX.json',new_index)}
q={'schema':'r54.copy112.autograd.complete128-readonly-link-diagnosis.request.v1','output':O,
   'inspector':row(H+'/r54-logical-not-supervised65-controls-v1/tools/stack_budget/inspect_stack.py',inspector),
   'header_model':row(H+'/r54-logical-not-supervised65-controls-v1/CHECK_COMPLETE_ORIGINAL_HEADER.py',header),
   'linker_source':row(H+'/r54-page-stack-linker-controls-v1/CANDIDATE_SOURCE.hepta',linker),
   'actual_failed_job':'1a2c8909203-49c7-27121','resource':{'cpu_seconds':15,'alarm_seconds':30,'outer_seconds':35,'memory_bytes':536870912},
   'source_rows':{},'object_rows':{},'limits':builds['candidate']['limits']}
for role,raw in [('original',old_raw),('candidate',new_raw)]:
 b=builds[role];idx=indexes[role];r=roots[role]
 assert len(b['units'])==64 and len(b['processes'])==65 and b['limits']==q['limits']==idx['limits']
 q[role]={'root':r,'build':row(r+'/build.json',raw),'source_index':source_indexes[role],
          'link_request':dict(path=r+'/link.request.bin',bytes=b['processes'][-1]['input_bytes'],sha256=b['processes'][-1]['input_sha256'])}
 q['source_rows'][role]={};q['object_rows'][role]={}
 for u in b['units']:
  name=u['name'];ir=idx['source82']['tools/current_runtime/source/units/'+name+'.hepta']
  assert u['source_sha256']==ir['sha256']
  q['source_rows'][role][name]={k:ir[k] for k in ('bytes','sha256')}
  q['object_rows'][role][name]=dict(path=r+'/'+name+'.o',bytes=u['object_bytes'],sha256=u['object_sha256'])
 assert set(q['source_rows'][role])==set(q['object_rows'][role]) and len(q['object_rows'][role])==64
q['original']['native']=dict(path=roots['original']+'/heptatorch',bytes=builds['original']['native_bytes'],sha256=builds['original']['native_sha256'])
assert q['original']['native']['bytes']==16773120 and q['original']['native']['sha256']=='58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4'
request=enc(q);save('prepared/REQUEST.json',request)

source=original.decode();changes=[]
def edit(before,after,label):
 global source
 assert source.count(before)==1,(label,source.count(before))
 old=source.encode();at=source.index(before);source=source[:at]+after+source[at+len(before):]
 changes.append({'label':label,'offset':len(old[:at]),'before_utf8':before,'after_utf8':after,'before':pin(old),'after':pin(source.encode())})
edit('import gc,gzip,hashlib,io,json,os,resource,stat,struct,sys,tarfile,time,traceback,types',
     'import gc,gzip,hashlib,io,json,os,resource,signal,stat,struct,sys,tarfile,time,traceback,types','add explicit existing30-second alarm')
edit('resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))','resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))\nsignal.alarm(30)\nREQUEST_PIN='+repr(pin(request)),'retain15CPU/512MiB, bind whole request and30alarm')
edit(" stable=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\n need(stable(before)==stable(a)==stable(z)and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete stable input '+str(p))",
     " stable=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\n after=p.lstat()\n need(stable(before)==stable(a)==stable(z)==stable(after)and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete stable input '+str(p))",
     'retain original reader and add complete nine-field path reread')
edit(" start=time.monotonic();cpu=time.process_time();q=json.loads(sys.stdin.buffer.read());out=Path(q['output'])",
     " start=time.monotonic();cpu=time.process_time();request_raw=sys.stdin.buffer.read(1048577)\n need(pin(request_raw)==REQUEST_PIN,'entire exact fixed diagnosis request before output creation')\n q=json.loads(request_raw);out=Path(q['output'])",
     'exact fixed whole request before output mkdir')
archive="  restored=restore_original_archive(q['original_archive'],out/'original-cold')\n  need(q['original']['root']==str(out/'original-cold/native')and q['original']['build']['path']==str(out/'original-cold/native/build.json'),'explicit restored original paths')\n  report['original_archive_restoration']=put(out/'COMPLETE_ORIGINAL_COLD_RESTORATION.json',enc(restored))"
direct="""  need(q['schema']=='r54.copy112.autograd.complete128-readonly-link-diagnosis.request.v1','explicit current read-only request schema')
  need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=536870912),'original frozen diagnostic limits')
  expected_keys={'schema','output','inspector','header_model','linker_source','actual_failed_job','resource','source_rows','object_rows','limits','original','candidate'}
  need(set(q)==expected_keys and q['actual_failed_job']=='1a2c8909203-49c7-27121','closed fixed current attempt request')
  indexes={}
  for role in('original','candidate'):
   item=q[role];root=Path(item['root']);indexes[role]=json.loads(read(item['source_index']))
   need(item['build']['path']==str(root/'build.json')and item['link_request']['path']==str(root/'link.request.bin'),'explicit existing actual cold endpoint paths')
   need(set(q['source_rows'][role])==set(q['object_rows'][role])and len(q['object_rows'][role])==64,'closed exact64 sources and objects per role')
   need({p.name for p in root.iterdir()if p.suffix=='.o'}=={name+'.o'for name in q['object_rows'][role]},'actual object directory membership exact64')
   need(indexes[role]['limits']==q['limits'],'all original14 source limits unchanged')
   for name,ob in q['object_rows'][role].items():
    need(ob['path']==str(root/(name+'.o')),'one exact physical object per selected role')
    actual=indexes[role]['source82']['tools/current_runtime/source/units/'+name+'.hepta']
    need(q['source_rows'][role][name]=={k:actual[k]for k in('bytes','sha256')},'whole current source row equals actual complete110 index')
  report['existing_cold_input_relation']=dict(original=q['original'],candidate=q['candidate'],object_rows=q['object_rows'],source_rows=q['source_rows'],archives_restored=False)
  model_raw=read(q['header_model']);source_raw=read(q['linker_source'])
  M=types.ModuleType('whole_original_header_source_model');exec(compile(model_raw,q['header_model']['path'],'exec'),M.__dict__)
  bodies={m[1].decode():m[0]for m in M.re.finditer(rb'^fn ([^\\s(]+).*?^end\\n',source_raw,M.re.M|M.re.S)}
  functions={name:M.parse(body)for name,body in bodies.items()};typed=M.validate(functions)
  need(len(bodies)==len(typed)==44,'complete current actual linker44 typed SSA/CFG functions')"""
edit(archive,direct,'existing genuine logical_not parent and exact current64 closure; no historical archive reconstruction')
edit("   need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64,'original image/object bounds')",
     "   need(build['limits']==q['limits']and len(build['limits'])==14 and build['limits']['image_bytes']==16777216 and build['limits']['objects']==64,'all original14 image/object bounds')\n   need(build['source_sha256']==indexes[role]['source82']['tools/current_runtime/source/runtime.hepta']['sha256'],'actual compiled aggregate matches complete source index')\n   need({u['name']for u in build['units']}==set(q['object_rows'][role])and len(build['units'])==len(set(q['object_rows'][role])),'exact actual64 object population')",
     'whole actual source and14limits/64names exact')
edit("    source=read(source_row);raw=read(object_row);need(pin(source)['sha256']==unit['source_sha256'],'whole selected physical source')",
     "    need(object_row==q['object_rows'][role][unit['name']],'every complete object fixed to actual build row')\n    source=read(source_row);raw=read(object_row);need(pin(source)['sha256']==unit['source_sha256'],'whole selected physical source')",
     'complete actual object pin equality')
edit("   request=read(link_row);need(request[:36]==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step','whole unchanged link header')",
     "   need(link_row==item['link_request'],'entire actual original link request fixed before read')\n   request=read(link_row);need(request[:36]==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step','whole unchanged link header')",
     'fixed complete actual link request')
edit("  need(old['status']=='PASS_NATIVE_BUILD_ONLY'and old['native_bytes']==16777216\n       and old['native_sha256']=='61272971de830762f424adc92c2577bbdff4dd46ee1946c980ba29eab15b5744','fixed whole accepted original endpoint')",
     "  need(old['status']=='PASS_NATIVE_BUILD_ONLY'and old['native_bytes']==16773120\n       and old['native_sha256']=='58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4','fixed whole accepted original endpoint')\n  need(old['compiler_sha256']==new['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'and old['linker_sha256']==new['linker_sha256']=='9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322','same actual native compiler/linker across both64 attempts')",
     'bind actual prior58adc native and identical actual tools')
edit("  native=read(native_row);need(native[:6]==b'\\x7fELF\\x02\\x01'and struct.unpack_from('<H',native,16)[0]==2,'entire actual original ELF')",
     "  need(native_row==q['original']['native'],'exact fixed successful prior native row')\n  native=read(native_row);need(native[:6]==b'\\x7fELF\\x02\\x01'and struct.unpack_from('<H',native,16)[0]==2,'entire actual original ELF')",
     'fixed whole actual parent native before read')
addition="""  candidate_relocated=relocated(objects_by_role['candidate'],new_bases)
  candidate_relocated_pins=[pin(b)for b in candidate_relocated]
  del candidate_relocated
  def size_guard(last_text_end):
   work=bytearray(256);struct.pack_into('<Q',work,40,last_text_end);struct.pack_into('<Q',work,48,0)
   vm=M.VM(functions,cuts={('f0','b30')})
   try:result=vm.run('f0',[b'',bytearray(),work,4],entry='b26')
   except M.Cut as cut:
    need((cut.function,cut.block)==('f0','b30'),'only explicit original size-guard exit cut')
    need(cut.values[-1]==align(last_text_end,4096),'complete HIA guard derives same image length')
    return dict(admitted=True,entry='f0.b26',exit='f0.b30',steps=vm.steps,image_bytes=cut.values[-1],external_calls_cut=False)
   need(result==4294967294,'exact original HIA size refusal result')
   return dict(admitted=False,entry='f0.b26',result=result,steps=vm.steps,image_bytes=align(last_text_end,4096),external_calls_cut=False)
  original_guard=size_guard(placement(objects_by_role['original'],a)[2]);candidate_guard=size_guard(new_end)
  need(original_guard['admitted']is True and candidate_guard['admitted']==(new_length<=16777216),'actual current HIA size gate agrees with complete ELF layout')
  guard_proof=dict(current_linker_source=q['linker_source'],complete_model=q['header_model'],all44_typed_SSA_CFG=typed,
    original=original_guard,candidate=candidate_guard,scope='Original f0.b26 through size refusal or explicit b30 cut; ELF placement separately verified against every original native byte',
    object_scan_executed_in_source_VM=False,compiler_executed=False,linker_executed=False,native_executed=False)
"""
edit("  function_deltas=[];unit_deltas=[]",addition+"  function_deltas=[];unit_deltas=[]",'resolve every candidate relocation and execute exact original size predicate without native execution')
edit("     full_original_native=native_row,full_layout_attempts=attempts,inputs=watched)",
     "     full_original_native=native_row,full_layout_attempts=attempts,inputs=watched,complete_candidate_relocated_text=candidate_relocated_pins,current_linker_size_guard=guard_proof)",
     'full candidate relocation and original guard evidence')
edit("    projection_is_not_an_executed_native_image=True,all128_complete_objects_and_sources_read=True,",
     "    projection_is_not_an_executed_native_image=True,all128_complete_objects_and_sources_read=True,\n    every_candidate_relocation_resolved=True,current_linker_size_guard=guard_proof,",
     'explicit current-only diagnosis scope')
edit("schema='r54.module80.complete128-object-readonly-link-diagnosis.v1'","schema='r54.copy112.autograd.complete128-object-readonly-link-diagnosis.v1'",'fresh report schema')
edit("schema='r54.module80.complete128-object-size-checkpoint.v1'","schema='r54.copy112.autograd.complete128-object-size-checkpoint.v1'",'fresh checkpoint schema')
result=source.encode();ast.parse(result)
reversed_=result
for x in reversed(changes):
 at=x['offset'];b=x['before_utf8'].encode();a=x['after_utf8'].encode()
 assert pin(reversed_)==x['after'] and reversed_[at:at+len(a)]==a
 reversed_=reversed_[:at]+b+reversed_[at+len(a):];assert pin(reversed_)==x['before']
assert reversed_==original
def functions(b):
 s=b.decode();return {x.name:ast.get_source_segment(s,x).encode()for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
oldfs,newfs=functions(original),functions(result)
preserved={n:pin(b)for n,b in oldfs.items()if n not in ('read','main')}
assert all(newfs[n]==oldfs[n]for n in preserved)
save('prepared/DIAGNOSE_COMPLETE128.py',result)
inverse={'schema':'r54.copy112.complete128-entire-controller-inverse.v1','before':dict(**pin(original),whole_utf8=original.decode()),'after':dict(**pin(result),whole_utf8=result.decode()),'changes':changes,'whole_forward_equal':True,'whole_inverse_equal':True,'unchanged_complete_functions':preserved}
save('prepared/COMPLETE_CONTROLLER_INVERSE.json',enc(inverse))
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',C+'/DIAGNOSE_COMPLETE128.py'],cwd=H,env={},stdin=request.decode(),timeout_seconds=35,memory_max_bytes=536870912,nice=19,idempotency_key='r54-copy112-autograd-complete128-readonly-link-diagnosis-v1')
save('prepared/LAUNCH.json',enc(launch))
summary=dict(schema='r54.copy112.complete128-preparation.v1',controller=pin(result),request=pin(request),launch=pin(enc(launch)),whole_controller_edits=len(changes),original=pin(original),unchanged_complete_functions=preserved,objects_each=64,sources_each=64,source_unit_order_equal=[u['name']for u in builds['original']['units']]==[u['name']for u in builds['candidate']['units']],actual_objects_read=False,H_executed=False,native_qualification=None,current_copy112_qualification=None,resource=q['resource'])
save('prepared/PREPARATION.json',enc(summary));print(json.dumps(summary,sort_keys=True))
