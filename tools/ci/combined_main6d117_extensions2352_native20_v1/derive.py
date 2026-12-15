#!/usr/bin/env python3
"""Derive original20 capture/readers from this run's completely admitted SOURCE and two cold builds."""
from pathlib import Path
import argparse,ast,hashlib,json,os,stat,sys,traceback,types
HERE=Path(__file__).resolve().parent
CONFIG={'bytes': 2325, 'sha256': 'e7937baa5902b324b678b872a08a4fb3d11c4938051773b0edaf325c68a54fde', 'git_blob_sha1': 'af0e4e9488516229aa90a60e68cc6f903beae42d'}
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,'complete ordinary single-link input')
 raw=path.read_bytes();need(sig(a)==sig(path.lstat())and len(raw)==a.st_size,'whole input unchanged')
 if expected is not None:need(pin(raw)==expected,('whole immutable source',str(path)))
 return raw,dict(path=str(path),**pin(raw),physical=sig(a),mode=stat.S_IMODE(a.st_mode))
def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def new(path,raw):
 if isinstance(raw,str):raw=raw.encode()
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 with os.fdopen(fd,'wb')as stream:os.fchmod(stream.fileno(),0o644);stream.write(raw)
 actual,record=read(path);need(actual==raw,'entire fresh generated body');return record
def module(path,expected,name):
 raw,_=read(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def inputs():
 raw,cfgmeta=read(HERE/'derivation-config.json',CONFIG);cfg=json.loads(raw)
 records={'derivation-config.json':cfgmeta};bodies={}
 for name,key in (('original-record-sources.json','original_records'),('formal_rebind.py','rebind'),('admission.py','admission')):
  body,meta=read(HERE/name,cfg[key]);bodies[name]=body.decode();records[name]=meta
 return cfg,json.loads(bodies['original-record-sources.json']),bodies,records
def transform(parents,bodies,binding):
 native=dict(parents['native_files']);edits=[]
 def change(label,parent,changes):
  s=parent
  for old,new,count in changes:
   need(s.count(old)==count,(label,'forward block',old[:70]));s=s.replace(old,new)
  recovered=s
  for old,new,count in reversed(changes):
   need(recovered.count(new)==count,(label,'inverse block',new[:70]));recovered=recovered.replace(new,old)
  need(recovered==parent,(label,'entire module inverse'))
  edits.append(dict(path=label,before=parent,after=s,before_pin=pin(parent),after_pin=pin(s),
                    edits=[dict(before=a,after=b,count=n)for a,b,n in changes],whole_inverse=True))
  return s
 old=native['native/qualify.py']
 a=old.index('def bind(build):\n');b=old.index('def module(path,name):\n',a)
 replaced="""def bind(build):
 bridge=module(HERE/'admission.py','saved_adleaf60001_main2352_actual_formal_admission')
 binary,current=bridge.bind(build,HERE.parent/'execution-binding.json')
 need((current['actual_context']['elf']['bytes'],current['actual_context']['elf']['sha256'])==ELF,
      'the exact actual derived executable constant')
 need((current['actual_context']['complete_receipts']['first']['bytes'],
       current['actual_context']['complete_receipts']['first']['sha256'])==COLD,
      'the exact actual own formal cold report constant')
 return binary,current
"""
 elf=binding.get('actual_elf');cold=binding.get('complete_receipts',{}).get('first')
 elf_value=(elf['bytes'],elf['sha256'])if elf is not None else(None,None)
 cold_value=(cold['bytes'],cold['sha256'])if cold is not None else(None,None)
 native['native/qualify.py']=change('native/native/qualify.py',old,[
  ("SOURCE=(7169339, '39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb')", "SOURCE=(7321478, 'e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4')",1),
  ("ELF=(8765440, 'fa18db015fe4d86abc330b6493ca85adb4b203d5cfa23f688ef3afa373cc8c62')",
   'ELF='+repr(elf_value),1),
  ("COLD=(36554, '011ecbb563feb7f5801ae04e7722c71531fdfe148a062306ee3f40660a9f037f')",
   'COLD='+repr(cold_value),1),(old[a:b],replaced,1)])
 native['native/admission.py']=bodies['admission.py']
 native['native/formal_rebind.py']=bodies['formal_rebind.py']
 native['execution-binding.json']=jt(binding)
 manifest=json.loads(native.pop('source-manifest.json'))
 manifest['files']={k:pin(v)for k,v in sorted(native.items())}
 manifest['actual_native']=elf
 native['source-manifest.json']=jt(manifest)
 pure=change('pure/replay.py',parents['pure_replay'],[
  ("source_sha256='39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb'", "source_sha256='e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4'",1),
  ("MANIFEST_SHA='3a92f4754071dfc393583e36b775070b98b2ab456997db08077626b3b7e4842f'",
   'MANIFEST_SHA='+repr(pin(native['source-manifest.json'])['sha256']),1),
  ("ELF_SHA='fa18db015fe4d86abc330b6493ca85adb4b203d5cfa23f688ef3afa373cc8c62'",
   'ELF_SHA='+repr(None if elf is None else elf['sha256']),1)])
 compare=change('comparison/compare_saved_adleaf20.py',parents['comparison'],[
  ("SOURCE_SHA='39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb'", "SOURCE_SHA='e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4'",1),
  ("NATIVE_READER=(11859,'8875d778a33b75476c310ef86e299ea1fd19fc20470fcb0e3e2c8765bc5b33e9')",
   'NATIVE_READER='+repr((pin(pure)['bytes'],pin(pure)['sha256'])),1),
  ("ELF_SHA=None",'ELF_SHA='+repr(None if elf is None else elf['sha256']),1)])
 files={'native/'+k:v for k,v in native.items()}
 files.update({'pure/replay.py':pure,'pure/reader_support.py':parents['reader_support'],
               'comparison/compare_saved_adleaf20.py':compare,'comparison/reader_support.py':parents['reader_support']})
 need(len(files)==34 and native['fixed-inputs.json']==parents['native_files']['fixed-inputs.json'],
      'complete34 derived sources and original20 byte-identical14316 input plan')
 need(native['native/original_core.py']==parents['native_files']['native/original_core.py']
      and native['native/original_saved_core.py']==parents['native_files']['native/original_saved_core.py']
      and native['native/adleaf_core.py']==parents['native_files']['native/adleaf_core.py'],
      'entire original AD leaf/gradient/node/UID/Owner decoder and620 controls retained')
 for name,text in files.items():
  if name.endswith('.py'):compile(text,name,'exec',dont_inherit=True,optimize=0)
 return files,edits
def verify_existing(root):
 root=Path(root).resolve(strict=True);cfg,parents,bodies,records=inputs()
 binding_raw,_=read(root/'native/execution-binding.json');binding=json.loads(binding_raw)
 need(binding['state']=='BOUND_FROM_COMPLETE_SAME_RUN_SOURCE_AND_DUAL_COLD','only actual-bound execution stage')
 expected,edits=transform(parents,bodies,binding)
 meta={}
 for name,text in expected.items():
  raw,record=read(root/name,pin(text));need(raw==text.encode(),('exact entire stage body',name));meta[name]=record
 actual={p.relative_to(root).as_posix()for p in root.rglob('*')if not p.is_dir()or p.is_symlink()}
 need(actual==set(expected)|{'derivation.json'},'entire finite execution stage census')
 proof=json.loads(read(root/'derivation.json')[0])
 need(proof['schema']=='heptatorch.saved_adleaf60001_main2352.original20.actual-stage-derivation.v1'
      and proof['actual_binding']==binding and proof['whole_module_inverses']==edits
      and proof['generated_sources']==meta and proof['generation_inputs']==records,
      'entire original stage manifest and byte-for-byte transforms')
 bridge=module(HERE/'admission.py',cfg['admission'],'saved_adleaf60001_main2352_formal_stage_admission')
 binary,current=bridge.bind(binding['first'],root/'native/execution-binding.json')
 return proof,current
def main():
 ap=argparse.ArgumentParser()
 for name in ('repository','formal-source','first','second','pair','output'):
  ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
      'isolated actual binding generator')
 out=Path(os.path.abspath(a.output));need(not out.exists()and not out.is_symlink()
      and out.parent.resolve(strict=True)==out.parent,'fresh independent derived execution source')
 cfg,parents,bodies,records=inputs()
 bridge=module(HERE/'admission.py',cfg['admission'],'saved_adleaf60001_main2352_stage_admission')
 actual=bridge.context(a.repository,a.formal_source,a.first,a.second,a.pair,HERE/'formal_rebind.py')
 binding=bridge.binding_from_context(actual)
 sources,edits=transform(parents,bodies,binding)
 out.mkdir()
 generated={name:new(out/name,text)for name,text in sorted(sources.items())}
 proof=dict(schema='heptatorch.saved_adleaf60001_main2352.original20.actual-stage-derivation.v1',
  actual_binding=binding,generation_inputs=records,generated_sources=generated,
  whole_module_inverses=edits,original_source_capsule=cfg['original_records'],
  original20_plan_unchanged=True,source_and_cold_predicates_not_relaxed=True,
  native_executed=False,Torch_executed=False,full20_numerical_result=None)
 new(out/'derivation.json',jt(proof))
 verify_existing(out)
 print(json.dumps(dict(status='PASS_ACTUAL_SAME_RUN_DERIVED_ORIGINAL20_SOURCES',
  actual_elf=binding['actual_elf'],generated_sources={k:pin(v)for k,v in sources.items()},
  original_cases=20,predicted_numerical_result=None,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
