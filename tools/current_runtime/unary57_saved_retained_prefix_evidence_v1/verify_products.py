"""Verify the complete recorded production build and four explicitly diagnostic images."""
import argparse,gzip,hashlib,json,stat,struct,types
from pathlib import Path
import sys
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
OLD=Path('/var/tmp/HeptaTorch-unary57-retained-error-prefix-v2')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--originals',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();R=a.originals.resolve();a.output.mkdir(parents=True,exist_ok=False)
 C=R/'candidate-v3';S=C/'tools/current_runtime/source';N=R/'cold-candidate-v3-v1/native'
 def read(path,expected=None):
  raw=path.read_bytes();assert expected is None or sha(raw)==expected;return raw
 build=json.loads(read(N/'build.json','8efaa1787023dc6c3475007b7a68d6318562abb1b9c0fb28bb1db94e4c758313'))
 br=read(C/'tools/current_runtime/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46');b=types.ModuleType('fixed_builder');b.__file__=str(C/'tools/current_runtime/build.py');exec(compile(br,b.__file__,'exec'),b.__dict__)
 ir=read(C/'tools/stack_budget/inspect_stack.py',b.INSPECTOR);ins=types.ModuleType('fixed_inspector');exec(compile(ir,'<fixed-inspector>','exec'),ins.__dict__)
 manifest=json.loads(read(S/'manifest.json','3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd'))
 runtime,units,summary=b.check_sources(manifest,S,read);assert sha(runtime)=='e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016'
 assert read(N/'runtime.hepta')==runtime and read(N/'manifest.json')==read(S/'manifest.json')
 assert build['status']=='PASS_NATIVE_BUILD_ONLY'and build['objects_reused']is False and build['all_inputs_unchanged']is True and build['limits']==b.LIMITS and len(b.LIMITS)==14
 assert len(units)==len(build['units'])==31 and len(build['processes'])==32 and build['complete_core_bodies_matched']==3765
 assert [x['name']for x in build['units']]==[x[0]['name']for x in units]
 before=json.loads((R/'cold-candidate-v3-v1/inputs-before.json').read_bytes());after=json.loads((R/'cold-candidate-v3-v1/inputs-after.json').read_bytes());assert before==after
 def elf(raw,kind):
  assert raw[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',raw,16)[0]==kind and struct.unpack_from('<H',raw,18)[0]==62
 def process(row,input_raw,output_raw,stderr):
  assert row['started']and row['exit_code']==0 and row['stdout_EOF']and row['stderr_EOF']
  for name,data in [('input',input_raw),('stdout',output_raw),('stderr',stderr)]:assert row[name+'_bytes']==len(data)and row[name+'_sha256']==sha(data)
  assert not stderr
 def link_request(path,objects):
  expected=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'+b''.join(struct.pack('<Q',len(x))+x for x in objects)
  raw=read(path);assert raw==expected and len(raw)<=b.LIMITS['link_bytes'];return raw
 objects=[];views=[];prod={};cold_products=[]
 for (e,source,parsed),row,tool in zip(units,build['units'],build['processes'][:-1],strict=True):
  name=e['name'];assert tool['name']==name and source==read(N/(name+'.hepta'))and row['source_sha256']==sha(source)
  obj=read(N/(name+'.o'),row['object_sha256']);elf(obj,1);assert len(obj)==row['object_bytes']<=b.LIMITS['object_bytes'];process(tool,source,obj,read(N/(name+'.stderr')))
  objects.append(obj);views.append(ins.inspect(source,obj));prod[name]=(source,obj);cold_products.append(dict(name=name,source_sha256=sha(source),object_sha256=sha(obj),object_bytes=len(obj)))
 budget=ins.longest(views);assert {k:v for k,v in budget.items()if k!='per_function_path_bytes'}==build['stack']and budget['maximum_path_bytes']<=b.LIMITS['stack_path_bytes']
 request=link_request(N/'link.request.bin',objects);image=read(N/'heptatorch','7e6f1b82dd8b773867510b8c077d8d8a63988ff782fc2265c4f8a7335adbc016');elf(image,2);assert len(image)==build['native_bytes']==13897728 and stat.S_IMODE((N/'heptatorch').stat().st_mode)==0o500
 assert build['processes'][-1]['name']=='link';process(build['processes'][-1],request,image,read(N/'link.stderr'))
 assert len(build['inputs'])==37
 for path,pin in build['inputs'].items():
  raw=read(R/Path(path).relative_to(OLD),pin['sha256']);assert len(raw)==pin['bytes']
 assert sha(read(N/'toolchain/stack-module-compiler'))==b.COMPILER and sha(read(N/'toolchain/stack-linker-session'))==b.LINKER
 before_body=read(C/'delta/added/unary57_error_prefix_command_v1.hepta','35aec4fd1886caa9a688461892b96abbc2594c060e023a9267771e88c71e4c90')
 target=[e for e,source,_ in units if before_body in source];assert len(target)==1 and target[0]['name']=='scan3920v1_18';target=target[0]
 edits={
 'seed':(b'v10:bool = compare.ne(v6,v9)',b'v10:bool = compare.ne(v6,v6)'),
 'retain':(b'v18:bool = compare.eq(v14,v17)',b'v18:bool = compare.ne(v14,v14)'),
 'cleanup':(b'v26:bool = compare.eq(v22,v25)',b'v26:bool = compare.ne(v22,v22)'),
 'sticky6':(b'v16:u64 = call(retain_s,v15) {"function":"getw"}',b'fault_code:u64 = const() {"value":6}\n  fault_set:u64 = call(retain_s,fault_code) {"function":"terror"}\n  v16:u64 = call(retain_s,v15) {"function":"getw"}')}
 diagnostics=[]
 for name,(old,new)in edits.items():
  D=R/('failure-prefix-sticky6-diagnostic-v1'if name=='sticky6'else'failure-prefix-diagnostics-v1')/name
  report=json.loads(read(D/'diagnostic-build.json'));changed=read(D/'prefix.after.hepta');assert read(D/'prefix.before.hepta')==before_body and before_body.count(old)==1 and before_body.replace(old,new)==changed and changed.replace(new,old)==before_body
  vr=gzip.decompress(read(D/'runtime.hepta.gz'));assert runtime.count(before_body)==1 and vr==runtime.replace(before_body,changed)
  altered=read(D/(target['name']+'.hepta'));assert altered==prod[target['name']][0].replace(before_body,changed)
  dm=json.loads(read(D/'manifest.json'));virtual={str(S/manifest['runtime']['path']):vr}
  for e,source,_ in units:virtual[str(S/e['path'])]=altered if e['name']==target['name']else source
  def bound(path,expected=None):
   raw=virtual[str(path)];assert expected is None or sha(raw)==expected;return raw
  checked,du,ds=b.check_sources(dm,S,bound);assert checked==vr and len(du)==31 and ds['functions']==3765
  assert report['status']=='PASS_DIAGNOSTIC_REUSED_OBJECT_BUILD_ONLY'and report['objects_reused']==30 and report['fresh_objects']==1 and len(report['processes'])==2 and report['limits']==b.LIMITS and report['production_qualification']is False and report['real_physical_allocator_exhaustion']is False
  out=[];views=[]
  for (e,source,_),row in zip(du,report['products'],strict=True):
   assert row['name']==e['name']and row['source_sha256']==sha(source)
   obj=read(D/(target['name']+'.o'))if e['name']==target['name']else prod[e['name']][1]
   elf(obj,1);assert sha(obj)==row['object_sha256']and len(obj)==row['object_bytes']and row['object_reused']==(e['name']!=target['name'])
   out.append(obj);views.append(ins.inspect(source,obj))
  dbudget=ins.longest(views);assert {k:v for k,v in dbudget.items()if k!='per_function_path_bytes'}==report['stack']and dbudget['maximum_path_bytes']<=b.LIMITS['stack_path_bytes']
  req=link_request(D/'link.request.bin',out);im=read(D/'heptatorch',report['image']['sha256']);elf(im,2);assert len(im)==report['image']['bytes']<=b.LIMITS['image_bytes']and stat.S_IMODE((D/'heptatorch').stat().st_mode)==0o500
  process(report['processes'][0],altered,read(D/(target['name']+'.o')),read(D/(target['name']+'.stderr')));process(report['processes'][1],req,im,read(D/'link.stderr'))
  diagnostics.append(dict(fault=name,source_sha256=sha(vr),image_sha256=sha(im),all_31_sources_checked=True,all_objects_and_link_request_verified=True,unchanged_14_limits=True,whole_single_body_inverse=True,reused_objects=30,fresh_objects=1,tool_processes=2,real_oom_claimed=False))
 result=dict(status='PASS_COMPLETE_PRODUCT_AND_DIAGNOSTIC_READBACK',production_tools=32,production_units=31,production_objects_reused=False,production_source_sha256=sha(runtime),production_native_sha256=sha(image),original_input_contents_verified=37,products=cold_products,diagnostics=diagnostics,native_executed=False,compiler_executed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 (a.output/'report.json').write_bytes(enc(result));print(json.dumps({k:v for k,v in result.items()if k not in('products','diagnostics')},sort_keys=True))
if __name__=='__main__':main()
