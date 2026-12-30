#!/usr/bin/env python3
"""Local complete inverses, all110 source validation, and real-record cut checks.

No H or native process runs. The whole53 physical tool outputs are intentionally
left for the production installer on their actual host; missing local bytes do
not become a synthetic positive.
"""
import ast,copy,hashlib,json,struct,time,types
from pathlib import Path
P=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
SOURCE=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate')
TOOL=Path('/tmp/heptatorch-page-stack-tool-prepared-v1')
ACT=W/'page-stack-tool-actual-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 lines=raw.splitlines(keepends=True);return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def replay(inv):
 v=inv['before']['whole_utf8'].encode();a=v;z=inv['after']['whole_utf8'].encode()
 need(pin(a)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(z)=={k:inv['after'][k]for k in('bytes','sha256')},'full inverse endpoints')
 for e in inv['steps']:
  at,x,y=e['offset'],e['removed'].encode(),e['inserted'].encode();need(pin(v)==e['before']and v[at:at+len(x)]==x,'forward complete range');v=v[:at]+y+v[at+len(x):];need(pin(v)==e['after'],'forward whole intermediate')
 need(v==z,'whole forward endpoint')
 for e in reversed(inv['steps']):
  at,x,y=e['offset'],e['removed'].encode(),e['inserted'].encode();need(pin(v)==e['after']and v[at:at+len(y)]==y,'reverse complete range');v=v[:at]+x+v[at+len(y):];need(pin(v)==e['before'],'reverse whole intermediate')
 need(v==a,'entire original source restored');return dict(before=pin(a),after=pin(z),steps=len(inv['steps']))
def main():
 started=time.monotonic();q=json.loads((P/'REQUEST.ready.json').read_bytes());r={};neg=[]
 TB=module('_tested_actual_tool_authority',(P/'TOOL_AUTHORITY.py').read_bytes(),P/'TOOL_AUTHORITY.py')
 original=(P/'ORIGINAL_RUNTIME_BUILD.py').read_bytes();current=(P/'tools/current_runtime/build.py').read_bytes();inv=json.loads((P/'BUILDER_WHOLE_INVERSE.json').read_bytes())
 ri=dict(inv,steps=inv['edits']);ri.pop('edits');r['builder_inverse']=replay(ri)
 before_functions,after_functions=functions(original),functions(current)
 need(before_functions==after_functions and len(before_functions)>10,'every complete original builder function unchanged')
 need(b'ROOT = Path(__file__).resolve().parents[2]\n'in current,'original physical ROOT expression unchanged')
 r['unchanged_builder_functions']={n:pin(b)for n,b in before_functions.items()}
 r['controller_current_inverse']=replay(json.loads((P/'CONTROLLER_CURRENT_WHOLE_INVERSE.json').read_bytes()))
 r['installer_inverse']=replay(json.loads((P/'INSTALL_WHOLE_INVERSE.json').read_bytes()))
 ci=json.loads((P/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes());v=(P/'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes();original65=v
 for e in ci['edits']:
  x,y=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(v)==e['input']and v[at:at+len(x)]==x,'all cumulative controller edits');v=v[:at]+y+v[at+len(x):];need(pin(v)==e['output'],'whole cumulative intermediate')
 need(v==(P/'SUPERVISED_ORIGINAL65.py').read_bytes(),'whole final26 controller')
 for e in reversed(ci['edits']):
  x,y=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(v[at:at+len(y)]==y,'whole cumulative reverse range');v=v[:at]+x+v[at+len(y):]
 need(v==original65,'original19396 complete recovery')
 for block in ci['preserved_blocks']:
  b=block['whole_utf8'].encode();need(original65.count(b)==(P/'SUPERVISED_ORIGINAL65.py').read_bytes().count(b)==1 and pin(b)==block['identity'],'all original65 core blocks')
 r['complete_controller']=dict(edits=len(ci['edits']),original=pin(original65),after=ci['after'],complete_preserved_blocks=ci['preserved_blocks'])
 # All current application inputs are genuine local byte copies of the already
 # fixed H source index. Neither old tool qualification nor native is inferred.
 index_raw=(W/'materialization-v2-actual/SOURCE_INDEX.json').read_bytes();need(pin(index_raw)=={k:q['source_index'][k]for k in('bytes','sha256')},'actual full source-index identity')
 index=json.loads(index_raw);input_rows=[];groups={}
 for group in('source82','client14','canonical_client14'):
  groups[group]={}
  for name,row in sorted(index[group].items()):
   path=SOURCE/('canonical-client14'if group=='canonical_client14'else group)/name;b=path.read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'each of110 genuine indexed local bytes')
   groups[group][name]=b;input_rows.append(dict(group=group,name=name,actual_H_row=row,local=str(path),**pin(b)))
 need(len(input_rows)==110,'all110 original members')
 M=module('_actual_single_constant_builder',current,P/'tools/current_runtime/build.py')
 root=SOURCE/'source82/tools/current_runtime/source';seen=[]
 def bind(path,expected):
  b=Path(path).read_bytes();need(pin(b)['sha256']==expected,'whole original source checker input');seen.append(dict(path=str(path),**pin(b)));return b
 manifest=json.loads(groups['source82']['tools/current_runtime/source/manifest.json'])
 runtime,units,summary=M.check_sources(manifest,root,bind)
 need(M.LIMITS==q['limits']and len(M.LIMITS)==14 and len(units)==64 and summary['complete_core_bodies_matched']==4470,'original64/4470/all14 full source checks')
 calls=sum(sum(t.decode()in u['imports']for t in M.CALL.findall(body))for e,raw,u in units for body in u['definitions'].values())
 need(calls==26477 and {k:summary[k]for k in('functions','blocks','instructions')}==dict(functions=4470,blocks=44359,instructions=211317),'complete unchanged application population')
 r['complete110']=dict(inputs=input_rows,source_reads=seen,summary=summary,imported_calls=calls,limits=M.LIMITS,all_original_builder_functions_identical=True)
 # Execute precisely the MCP verification portion of the production function
 # against the six real root-archived records, without pretending the 53 binary
 # output members have been transported to this local host.
 authority=(P/'TOOL_AUTHORITY.py').read_bytes();begin=authority.index(b" start=tool_json(take(q['h_start']))");end=authority.index(b' for row in list(watched.values()):take(row)',begin)
 cut=b'\n'.join(line[1:]for line in authority[begin:end].splitlines())+b'\n'
 metadata={q['tool_authority'][k]['path']:(ACT/name).read_bytes()for k,name in(('h_start','START.raw.json'),('h_status','STATUS.raw.json'),('h_streams','STREAMS.raw.json'))}
 report=json.loads((ACT/'build.json').read_bytes());launch=json.loads((TOOL/'BUILD_LAUNCH.ready.json').read_bytes())
 def check_cut(mm):
  local=TB.__dict__.copy();local.update(q=q['tool_authority'],report=report,launch=launch,take=lambda row:mm[row['path']]);exec(compile(cut,'<whole actual MCP authority block>','exec'),local);return local['job_id']
 job=check_cut(metadata);need(job=='1a2c75a7d68-49c7-235eb','actual new linker H job')
 r['actual_MCP_cut']=dict(job_id=job,source=pin(cut),whole_source_utf8=cut.decode(),receipts={k:pin(v)for k,v in metadata.items()},scope='complete actual MCP portion only; full physical53-member validation remains on H')
 for name,role,mutate in(
  ('replayed_start','h_start',lambda v:v.update(reused=True)),
  ('wrong_actual_argv','h_start',lambda v:v['job']['args'].append('--wrong')),
  ('wrong_actual_executable','h_start',lambda v:v['job'].update(executable='/bin/false')),
  ('wrong_actual_cwd','h_start',lambda v:v['job'].update(cwd='/tmp')),
  ('wrong_idempotency','h_start',lambda v:v['job'].update(idempotency_key='other')),
  ('failed_terminal','h_status',lambda v:v.update(exit_code=1)),
  ('timeout','h_status',lambda v:v.update(timed_out=True)),
  ('not_durable','h_status',lambda v:v.update(output_durable=False)),
  ('truncated_stdout','h_status',lambda v:v['log_truncated'].update(stdout=True)),
  ('incomplete_EOF','h_streams',lambda v:v['stdout'].update(eof=False)),
  ('wrong_stream_job','h_streams',lambda v:v.update(job_id='old-job')),
  ('wrong_stdout_bytes','h_streams',lambda v:v['stdout'].update(bytes_hex='00'))):
  mm=dict(metadata);path=q['tool_authority'][role]['path'];v=json.loads(mm[path]);mutate(v);mm[path]=enc(v)
  error=None
  try:check_cut(mm)
  except(AssertionError,KeyError,ValueError,TypeError)as ex:error=dict(type=type(ex).__name__,message=str(ex))
  need(error is not None,'actual record mutant rejected '+name);neg.append(dict(name=name,scope='same production MCP cut',changed=pin(mm[path]),rejection=error))
 # Mechanical complete-prefix model, using a genuine original 64KiB read.
 # This is not an actual new image nor a native execution.
 prefix=(W/'failure-resource-v2/native.page0.bin').read_bytes();need(pin(prefix)==dict(bytes=65536,sha256='f8f0552f913b559cd863098cf9e4073ef5594aaa0337c3da481fd8779e2c8ec4'),'actual original fixed-version ELF prefix')
 expected=bytearray(prefix)
 for offset,value in {248:479232,305:479232,317:471040,353:475136}.items():struct.pack_into('<I',expected,offset,value)
 expected=bytes(expected);image=TB.image_transition(prefix,expected,464224,468320)
 r['image_prefix_mechanical']=dict(original=pin(prefix),constructed_after=pin(expected),relation=image,actual_new_native=False)
 for name,offset in(('changed_guard_instruction',281),('wrong_mapping_size',248),('wrong_cleanup_length',305),('wrong_mprotect_length',317),('wrong_stack_pointer',353),('changed_proof_word',372),('changed_unrelated_text',65535)):
  b=bytearray(expected);b[offset]^=1;error=None
  try:TB.image_transition(prefix,bytes(b),464224,468320)
  except AssertionError as ex:error=str(ex)
  need(error is not None,'image mutation refuses '+name);neg.append(dict(name=name,scope='mechanical prefix relation only',offset=offset,rejection=error))
 for name,path,required in(('over_maximum',8384513,8388609),('bad_reserve',464224,464224),('negative_path',-1,4095),('u64_overflow',(1<<64)-1,(1<<64)+4095)):
  error=None
  try:TB.image_transition(prefix,expected,path,required)
  except AssertionError as ex:error=str(ex)
  need(error is not None,'stack metadata refuses '+name);neg.append(dict(name=name,scope='mechanical image relation only',maximum_path=path,required=required,rejection=error))
 # The actual physical gate is intentionally not mocked into passing.
 raw_index={q['tool_authority'][k]['path']:(ACT/name).read_bytes()for k,name in(('report','build.json'),('custody','custody.json'),('h_start','START.raw.json'),('h_status','STATUS.raw.json'),('h_streams','STREAMS.raw.json'))}
 raw_index.update({TB.CONTROL+'/'+name:(TOOL/name).read_bytes()for name in TB.EXPECTED_FILES})
 failure=None
 try:TB.verify(lambda row:raw_index[row['path']],q['tool_authority'])
 except(FileNotFoundError,KeyError)as ex:failure=dict(type=type(ex).__name__,message=str(ex))
 need(failure is not None,'unavailable local physical gate cannot be claimed passed')
 r['full_actual_tool_validation_locally']=dict(executed=False,qualification=None,missing_local_physical_input=failure,production_gate_preserved=True,will_execute_on_actual_H_files_before_any65_child=True)
 r.update(schema='r54.page-stack.original65-local-checks.v1',status='PASS_LOCAL_SOURCE_INVERSES_REAL_MCP_CUT_AND_IMAGE_MODEL_ONLY',negative_controls=neg,negative_count=len(neg),H_process_executed=False,native_process_executed=False,new_application_image=None,numerical_qualification=None,elapsed_seconds=time.monotonic()-started)
 raw=enc(r);(P/'LOCAL_CHECKS.json').write_bytes(raw);print(json.dumps(dict(status=r['status'],negatives=len(neg),all110=110,all64=64,all14=14,report=pin(raw),elapsed_seconds=r['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
