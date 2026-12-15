#!/usr/bin/env python3
"""Derive original36 capture/readers from this run's completely admitted SOURCE and two cold builds."""
from pathlib import Path
import argparse,ast,hashlib,json,os,stat,sys,traceback,types
HERE=Path(__file__).resolve().parent
CONFIG={'bytes': 1828, 'sha256': 'b322ee3dbb52aacdb45e8a05bf0c66d02a045526f065cd8a75fb1a767ffa2087', 'git_blob_sha1': '47946463def5eed6bfd31a0e78049de48264f6e4'}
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
 bridge=module(HERE/'admission.py','saved2090_actual_formal_admission')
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
  ("ELF=(8056832,'f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962')",
   'ELF='+repr(elf_value),1),
  ("COLD=(108768,'aaaa2bd86e3f4d871871119e8cf55b00f524d182385fd8b951596273fcc32942')",
   'COLD='+repr(cold_value),1),(old[a:b],replaced,1)])
 native['native/admission.py']=bodies['admission.py']
 native['native/formal_rebind.py']=bodies['formal_rebind.py']
 native['execution-binding.json']=jt(binding)
 native.pop('source-manifest.json')
 manifest=dict(schema='heptatorch.typed-saved219.native-source-manifest.v1',
               files={k:pin(v)for k,v in sorted(native.items())})
 native['source-manifest.json']=jt(manifest)
 pure=change('pure/replay.py',parents['pure_replay'],[
  ("MANIFEST_SHA='d8e9d7eefb4a1f0339d41de218484b09c49ece1b31d8bd90b459d84e512eecdd'",
   'MANIFEST_SHA='+repr(pin(native['source-manifest.json'])['sha256']),1),
  ("ELF_SHA='f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962'",
   'ELF_SHA='+repr(None if elf is None else elf['sha256']),1)])
 compare=change('comparison/compare_saved36.py',parents['comparison'],[
  ("NATIVE_READER=(11297,'bdb863bcb3e931798d5098d78c43f5f0634282def86a811f112a1dba0a084e93')",
   'NATIVE_READER='+repr((pin(pure)['bytes'],pin(pure)['sha256'])),1),
  ("ELF_SHA='f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962'",
   'ELF_SHA='+repr(None if elf is None else elf['sha256']),1)])
 files={'native/'+k:v for k,v in native.items()}
 files.update({'pure/replay.py':pure,'pure/reader_support.py':parents['reader_support'],
               'comparison/compare_saved36.py':compare,'comparison/reader_support.py':parents['reader_support']})
 need(len(files)==21 and pin(native['fixed-inputs.json'])==pin(parents['native_files']['fixed-inputs.json']),
      'complete21 derived sources and original36 byte-identical input plan')
 need(native['native/saved_core.py']==parents['native_files']['native/saved_core.py'],
      'complete original SavedRun and all lifecycle/Owner/numerical predicates retained')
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
 need(proof['schema']=='heptatorch.saved2090.original36.actual-stage-derivation.v1'
      and proof['actual_binding']==binding and proof['whole_module_inverses']==edits
      and proof['generated_sources']==meta and proof['generation_inputs']==records,
      'entire original stage manifest and byte-for-byte transforms')
 bridge=module(HERE/'admission.py',cfg['admission'],'saved2090_formal_stage_admission')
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
 bridge=module(HERE/'admission.py',cfg['admission'],'saved2090_stage_admission')
 actual=bridge.context(a.repository,a.formal_source,a.first,a.second,a.pair,HERE/'formal_rebind.py')
 binding=bridge.binding_from_context(actual)
 sources,edits=transform(parents,bodies,binding)
 out.mkdir()
 generated={name:new(out/name,text)for name,text in sorted(sources.items())}
 proof=dict(schema='heptatorch.saved2090.original36.actual-stage-derivation.v1',
  actual_binding=binding,generation_inputs=records,generated_sources=generated,
  whole_module_inverses=edits,original_source_capsule=cfg['original_records'],
  original36_plan_unchanged=True,source_and_cold_predicates_not_relaxed=True,
  native_executed=False,Torch_executed=False,full36_numerical_result=None)
 new(out/'derivation.json',jt(proof))
 verify_existing(out)
 print(json.dumps(dict(status='PASS_ACTUAL_SAME_RUN_DERIVED_ORIGINAL36_SOURCES',
  actual_elf=binding['actual_elf'],generated_sources={k:pin(v)for k,v in sources.items()},
  original_cases=36,predicted_numerical_result=None,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
