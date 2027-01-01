#!/usr/bin/env python3
"""Re-run the unchanged inspector and full original HIA startup model on the fused image."""
import argparse,ast,hashlib,json,os,resource,runpy,signal,struct,sys,time,types,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(row):
 p=Path(row['path']);need(p.is_file()and not p.is_symlink(),'ordinary input');a=p.stat();b=p.read_bytes();c=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole stable pinned input');return b
def file(p):
 b=p.read_bytes();row=dict(path=str(p),**pin(b));need(read(row)==b,'whole observed input');return row,b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete machine output');return dict(path=str(p),**pin(b))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--controls',type=Path,required=True);ap.add_argument('--prepared',type=Path,required=True);ap.add_argument('--component',type=Path,required=True);ap.add_argument('--linked',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled original computation')
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19);signal.alarm(150);start=time.monotonic()
 O=a.output.resolve();need(not O.exists(),'fresh complete machine proof');O.mkdir(parents=True)
 R=a.controls.resolve();P=a.prepared.resolve();C=a.component.resolve();L=a.linked.resolve();package=P/'package';official=P/'official';inputs=[]
 def watched(p,w=None):
  row,b=file(p)
  if w is not None:need(pin(b)==w,'whole fixed machine source')
  inputs.append((row,b));return b
 prep=json.loads(watched(P/'PREPARATION_REPORT.json'));need(prep['status']=='PASS_FIXED_OWNER_FUSION_PREPARATION','complete prepared source')
 cp=json.loads(watched(C/'REPORT.json'));lr=json.loads(watched(L/'REPORT.json'))
 need(cp['status']=='PASS_ONE_UNIT_AND_ALL254_MACHINE_RECORDS'and lr['status']=='PASS_COMPLETE64_STACK_AND_ONE_ACTUAL_LINK'and cp['source_after']==prep['fused_unit'],'actual source-bound compile/link admission')
 need(cp['native_compiler_invocations']==1 and lr['linker_processes_this_controller']==1 and lr['objects_from_parent_build']==63 and not lr['fresh65_qualification'],'exact actual1+reuse63+link provenance')
 for report in(cp,lr):
  p=report['process'];need(p['returncode']==0 and not p['timed_out']and p['stdout_EOF']and p['stderr_EOF']and p['waited_and_reaped']and p['stderr']['bytes']==0,'both actual native tools completed with EOFs')
 braw=watched(package/'tools/current_runtime/build.py',dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'));M=runpy.run_path(str(package/'tools/current_runtime/build.py'),run_name='_fixed_original_source_checker')
 iraw=watched(P/'unit-inputs/inspect_stack.py',dict(bytes=4962,sha256=M['INSPECTOR']));I={};exec(compile(iraw,'<unchanged-original-stack-inspector>','exec'),I)
 profile=json.loads(watched(package/'PROFILE.json',prep['successor_profile']));need(profile['original14_limits']==M['LIMITS']==lr['original14_limits']==cp['original14_limits']and len(M['LIMITS'])==14,'all14 exact original limits')
 for path,p in profile['files'].items():watched(package/path,p)
 manifest=json.loads(watched(package/profile['source_manifest']));runtime,checked,summary=M['check_sources'](manifest,(package/profile['source_manifest']).parent,M['read_file']);need(summary==prep['source_summary']==lr['source_summary'],'full independent source/ABI/DAG replay')
 views=[];objects=[];records=[];counts=dict(functions=0,blocks=0,instructions=0);imported=0
 for entry,source,parsed in checked:
  name=entry['name'];path=C/'OBJECT.after.o'if name=='scan3920v1_27'else official/'native/result/cold'/(name+'.o');obj=watched(path)
  need(len(obj)<=M['LIMITS']['object_bytes'],'each original object cap');view=I['inspect'](source,obj);need(view['source_sha256']==pin(source)['sha256']and view['object_sha256']==pin(obj)['sha256'],'every source/object pair')
  views.append(view);objects.append(obj);calls=sum(x.decode()in parsed['imports']for x in M['CALL'].findall(source));imported+=calls
  for k in counts:counts[k]+=parsed[k]
  records.append(dict(name=name,source=pin(source),object=dict(path=str(path),**pin(obj)),decoded=view,imported_call_occurrences=calls))
 need(len(views)==len(records)==64 and views==json.loads(watched(L/'FULL64_MACHINE.after.json')),'all64 complete machine matrices independently reproduced')
 stack=I['longest'](views);need(stack==json.loads(watched(L/'FULL_STACK.after.json'))and {k:v for k,v in stack.items()if k!='per_function_path_bytes'}==lr['after_stack'],'entire machine stack longest-path computation')
 need(stack['maximum_path_bytes']<=M['LIMITS']['stack_path_bytes']and stack['required_stack_bytes']<=M['LIMITS']['stack_bytes'],'original stack caps')
 payload=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects);need(payload==watched(L/'link.request.bin')and len(payload)<=M['LIMITS']['link_bytes'],'complete exact64 object link request')
 image=watched(L/'link.stdout',lr['native']);need(pin(image)==lr['process']['stdout']and image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)and len(image)<=M['LIMITS']['image_bytes'],'exact new bounded native image')
 machine_raw=watched(R/'inputs/MACHINE64.original.py',dict(bytes=42216,sha256='e9a64099c2e37d790046763a09cec0bf0087fc3c9cc64b19cc743d89dd239f45'));tree=ast.parse(machine_raw);selected=[]
 for name in('need','pin','original_header_helper'):
  matches=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,'one unchanged original header adapter');selected.append(matches[0])
 N=dict(ast=ast,types=types,hashlib=hashlib,json=json,struct=struct);exec(compile(ast.Module(body=selected,type_ignores=[]),'<unchanged-original-machine-header-adapter>','exec',dont_inherit=True,optimize=0),N)
 supervisor_path=official/'native/result/CONTROLLER.py';supervisor=watched(supervisor_path,dict(bytes=21976,sha256='71fc879188f00fe4d264267285930b425a03f1dd03f7dd2cf9f29fe35ffe30d1'));H=N['original_header_helper'](supervisor,supervisor_path)
 tool=official/'toolchain/build'
 fixed={
 'header_parent_source':dict(path=str(tool/'sources/parent-linker.hepta'),bytes=307129,sha256='cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),
 'header_candidate_source':dict(path=str(tool/'sources/candidate-linker.hepta'),bytes=309879,sha256='0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
 'header_source_derivation':dict(path=str(tool/'sources/page_stack_source.py'),bytes=7824,sha256='d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'),
 'header_model':dict(path=str(R/'inputs/COMPLETE_ORIGINAL_HEADER.py'),bytes=24974,sha256='039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
 H.FRESH_STARTUP_FROZEN=fixed;H.EXPECTED_FILES={name:{k:fixed[key][k]for k in('bytes','sha256')}for name,key in[('PARENT_SOURCE.hepta','header_parent_source'),('CANDIDATE_SOURCE.hepta','header_candidate_source'),('page_stack_source.py','header_source_derivation')]}
 for row in fixed.values():watched(Path(row['path']),{k:row[k]for k in('bytes','sha256')})
 startup=H.fresh_image_stack(read,fixed,image,stack['maximum_path_bytes'],stack['required_stack_bytes']);need(startup['whole_actual_HIA_header_executed']and len(bytes.fromhex(startup['complete_header_hex']))==4096,'entire original HIA startup emitter executed')
 put(O/'COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json',enc(startup))
 proof=dict(schema='heptatorch.owner-fusion.complete64-machine-stack-proof.v1',units=records,complete_stack=stack,complete_startup=startup,whole_source_summary=summary,whole_machine_counts=counts,imported_call_occurrences=imported,complete_link_payload=pin(payload),native=pin(image),original14_limits=M['LIMITS'],actual_compilers=1,reused_original_objects=63,actual_linkers=1,fresh65_qualified=False,native_application_executed=False,runtime_qualified=False)
 raw=enc(proof);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,'entire lossless machine proof');put(O/'COMPLETE64_MACHINE_STACK_PROOF.json.zlib',packed)
 for row,b in inputs:need(read(row)==b,'all complete machine inputs unchanged')
 report=dict(schema='heptatorch.owner-fusion.actual-machine-stack.v1',status='PASS_ALL64_MACHINE_STACK_AND_ORIGINAL_STARTUP',native=pin(image),source_summary=summary,whole_machine_counts=counts,all64_machine_frames_and_calls_checked=True,whole_longest_stack_path_recomputed=True,stack={k:v for k,v in stack.items()if k!='per_function_path_bytes'},complete_startup=pin(enc(startup)),proof=dict(decoded=pin(raw),compressed=pin(packed)),original14_limits=M['LIMITS'],inputs=[r for r,b in inputs],all_inputs_unchanged=True,elapsed_seconds=time.monotonic()-start,application_executed=False,fresh65_qualification=False,runtime_qualified=False,full_PyTorch_rewrite_complete=False)
 put(O/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in('inputs','source_summary')},sort_keys=True))
if __name__=='__main__':main()
