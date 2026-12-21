"""Verify restored full source inverses and all 66 actual cold products; execute no native code."""
import argparse,copy,hashlib,json,os,stat,struct,sys,types
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(j):return (json.dumps(j,indent=2,sort_keys=True)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restored',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);root=a.restored/'originals';ledger={}
 def read(p):
  p=Path(p);before=physical(p);b=p.read_bytes();assert physical(p)==before
  row={**pin(b),'physical':before};assert str(p) not in ledger or ledger[str(p)]==row;ledger[str(p)]=row;return b
 manifest=json.loads(read(a.restored/'capsule-manifest.json'));originals={r['original_path']:r for r in manifest['files']}
 assert len(originals)==len(manifest['files'])
 def original(path):
  row=originals[str(path)];b=read(root/row['name']);assert pin(b)=={k:row[k] for k in ('bytes','sha256')};return b
 new=root/'native/cold-v3/native';old=root/'basis-cold/native';mat=root/'native/materialized-v3';source=mat/'candidate/tools/current_runtime/source'
 build_raw=read(new/'build.json');build=json.loads(build_raw);prior=json.loads(read(old/'build.json'));summary=json.loads(read(mat/'report.json'))
 assert pin(build_raw)=={'bytes':49220,'sha256':'f7fed8bbd1d98bcaca03261167574d688d87034289f971b8671ddcbd0ebeb5ea'}
 assert build['status']==prior['status']=='PASS_NATIVE_BUILD_ONLY' and not build['objects_reused'] and build['all_inputs_unchanged']
 assert build['functions']==build['complete_core_bodies_matched']==summary['functions']==3806 and prior['functions']==3805
 assert not build['runtime_qualified'] and not build['torch_executed']
 assert build['limits']==prior['limits']==summary['limits'] and len(build['limits'])==14
 before=json.loads(read(root/'native/cold-v3/inputs-before.json'))['inputs'];after=json.loads(read(root/'native/cold-v3/inputs-after.json'))
 assert len(before)==37 and after['all_unchanged'] and after['inputs']==before
 for row in before:
  assert pin(original(row['path']))=={k:row[k] for k in ('bytes','sha256')}
  assert originals[row['path']]['physical']==row['physical']
 for path,expected in build['inputs'].items():assert pin(original(path))==expected
 builder_path=mat/'candidate/tools/current_runtime/build.py';builder=read(builder_path)
 assert pin(builder)['sha256']=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
 B=types.ModuleType('original_complete_builder');B.__file__=str(builder_path);exec(compile(builder,str(builder_path),'exec'),B.__dict__)
 assert B.LIMITS==build['limits']
 def bind(path,expected=None):
  b=read(path)
  if expected is not None:assert pin(b)['sha256']==expected
  return b
 mraw=read(source/'manifest.json');m=json.loads(mraw);runtime,units,checked=B.check_sources(m,source,bind)
 assert runtime==read(new/'runtime.hepta') and mraw==read(new/'manifest.json')
 assert pin(runtime)==summary['runtime']=={'bytes':12236159,'sha256':'d26e86e256d8437305ec8f87e61bc414d869b96c59a001cd8666ac97643f08c4'}
 assert pin(mraw)==summary['manifest']=={'bytes':6298,'sha256':'5c398ba21a2393820136a00b94dc3bf10d3cd3465786fb1bd7e29ac05d7e89f9'}
 old_runtime=read(old/'runtime.hepta');old_mraw=read(old/'manifest.json');old_m=json.loads(old_mraw)
 assert pin(old_runtime)=={'bytes':12231362,'sha256':'88b452663375c0975022e7e7f630ea49cf744b68500fdaab1a0110a09a9d5eda'}
 assert pin(old_mraw)['sha256']=='0a4dc0307a5a4a51aba7473d9cd443a5015697475f5e7a759f5e461a83067aef'
 old_source=root/'basis-materialized/candidate/tools/current_runtime/source'
 checked_old,old_units,_=B.check_sources(old_m,old_source,bind);assert checked_old==old_runtime
 assert summary['moves']==[] and set(summary['modified'])=={'complex_command_refusal_v1','shape_transform'} and summary['added']==['complex_shape_clone_contiguous_v1']
 definitions=B.parse_source(runtime)['definitions'];old_definitions=B.parse_source(old_runtime)['definitions'];inverse=runtime
 delta=mat/'delta'
 for name in reversed(summary['added']):
  body=read(delta/'added'/(name+'.hepta'));assert inverse.endswith(body) and definitions.pop(name)==body;inverse=inverse[:-len(body)]
 for name in reversed(summary['modified']):
  body=read(delta/'after'/(name+'.hepta'));previous=read(delta/'before'/(name+'.hepta'));assert inverse.count(body)==1 and definitions[name]==body
  inverse=inverse.replace(body,previous,1);definitions[name]=previous
 assert inverse==old_runtime and definitions==old_definitions
 inverses={r['unit']:r for r in json.loads(read(delta/'whole-unit-inverse.json'))};changed={'scan3920v1_27','scan3920v1_28'};assert set(inverses)==changed
 imraw=read(mat/'candidate/tools/stack_budget/inspect_stack.py');assert pin(imraw)=={'bytes':4962,'sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}
 I=types.ModuleType('original_stack_inspector');exec(compile(imraw,'<original-stack-inspector>','exec'),I.__dict__)
 assert len(units)==len(old_units)==len(build['units'])==31 and len(build['processes'])==32
 stats={r['unit']:r for r in summary['units']};views=[];objects=[];products={'build.json':pin(build_raw),'manifest.json':pin(mraw),'runtime.hepta':pin(runtime)};calls=0
 for (entry,raw,parsed),(oe,oraw,op),record,process in zip(units,old_units,build['units'],build['processes']):
  name=entry['name'];assert name==oe['name']==record['name']==process['name']
  assert raw==read(new/(name+'.hepta')) and oraw==read(old/(name+'.hepta'))
  assert pin(raw)['sha256']==entry['sha256']==record['source_sha256']==process['input_sha256'] and len(raw)==process['input_bytes']
  obj=read(new/(name+'.o'));old_obj=read(old/(name+'.o'))
  assert pin(obj)['sha256']==record['object_sha256']==process['stdout_sha256'] and len(obj)==record['object_bytes']==process['stdout_bytes']
  assert pin(old_obj)['sha256']==next(r['object_sha256'] for r in prior['units'] if r['name']==name)
  assert (raw!=oraw)==(name in changed)
  if name not in changed:assert obj==old_obj
  else:
   row=inverses[name];assert pin(raw)['sha256']==row['after_sha256'] and pin(oraw)['sha256']==row['before_sha256']
   assert bytes.fromhex(row['old_prefix_hex'])+b''.join(definitions[n] for n in row['old_order'])==oraw
  err=read(new/(name+'.stderr'));assert not err and pin(err)['sha256']==process['stderr_sha256'] and process['stderr_bytes']==0
  assert process['started'] and process['exit_code']==record['compiler_exit']==0 and process['stdout_EOF'] and process['stderr_EOF']
  assert len(raw)<=B.LIMITS['source_bytes'] and len(obj)<=B.LIMITS['object_bytes']
  assert parsed['instructions']<=B.LIMITS['instructions'] and parsed['blocks']<=B.LIMITS['blocks']
  view=I.inspect(raw,obj);assert view['function_count']==stats[name]['signatures']<=256;views.append(view)
  shoff=struct.unpack_from('<Q',obj,40)[0];n=struct.unpack_from('<H',obj,60)[0];sections=[struct.unpack_from('<IIQQQQIIQQ',obj,shoff+64*i) for i in range(n)];rel=[s for s in sections if s[1]==4]
  assert len(rel)==1 and rel[0][9]==24 and rel[0][5]%24==0;external=rel[0][5]//24
  assert external==stats[name]['external_calls'];calls+=external;objects.append(obj)
  products[name+'.hepta']=pin(raw);products[name+'.o']=pin(obj)
 assert calls==summary['external_calls']==32273<=32768
 stack=I.longest(views);assert {k:stack[k] for k in build['stack']}==build['stack']
 assert stack['maximum_path_bytes']<=B.LIMITS['stack_path_bytes'] and stack['required_stack_bytes']<=B.LIMITS['stack_bytes']
 link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(x))+x for x in objects)
 assert link==read(new/'link.request.bin') and len(link)<=B.LIMITS['link_bytes']
 rec=build['processes'][-1];assert rec['name']=='link' and pin(link)=={'bytes':rec['input_bytes'],'sha256':rec['input_sha256']}
 image=read(new/'heptatorch');assert pin(image)=={'bytes':14163968,'sha256':'ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36'}
 assert pin(image)=={'bytes':rec['stdout_bytes'],'sha256':rec['stdout_sha256']} and len(image)<=B.LIMITS['image_bytes'] and stat.S_IMODE((new/'heptatorch').stat().st_mode)==0o500
 assert image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',image,16)==(2,62)
 err=read(new/'link.stderr');assert not err and rec['stderr_bytes']==0 and rec['stderr_sha256']==pin(err)['sha256'] and rec['started'] and rec['exit_code']==0 and rec['stdout_EOF'] and rec['stderr_EOF']
 products['heptatorch']=pin(image);assert len(products)==66
 for name,expected in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:
  assert read(new/'toolchain'/name)==read(mat/'toolchain'/name) and pin(read(new/'toolchain'/name))['sha256']==expected
 rev=copy.deepcopy(m);rev['name']=old_m['name'];rev['runtime']=old_m['runtime']
 for i,entry in enumerate(rev['units']):
  if entry['name'] in changed:rev['units'][i]=old_m['units'][i]
 assert encode(rev)==old_mraw
 for path,row in ledger.items():assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 report={'status':'PASS_RESTORED_SOURCE_PRODUCTS_AND_RESOURCE_INVERSES','products':products,'product_count':66,'tool_count':32,'unchanged_unit_objects':29,'old_function_bodies_unchanged':3803,'functions':3806,'external_calls':calls,'limits':B.LIMITS,'stack':build['stack'],'original37_prelaunch_postlaunch_and_sealing_physical_equal':True,'restored_inputs_physically_unchanged':True,'restored_identities_are_new':True,'inputs':ledger,'native_executed':False,'compiler_executed':False,'Torch_executed':False,'default_promoted':False,'source33_qualified':False,'original35_qualified':False}
 with (a.output/'report.json').open('xb') as f:f.write(encode(report));f.flush();os.fsync(f.fileno())
 print(json.dumps({k:report[k] for k in ('status','product_count','tool_count','unchanged_unit_objects','external_calls')}))
if __name__=='__main__':main()
