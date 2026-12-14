#!/usr/bin/env python3
"""Create-only fixed48 reference source and its SOURCE-only evidence."""
from pathlib import Path,PurePosixPath
import base64,hashlib,importlib.util,json,os,stat,sys,traceback,zlib
CFG=json.loads("{\"repository\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1\",\"source_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-reference-source-v1\",\"files\":39,\"contract\":{\"bytes\":22057,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\",\"git_blob_sha1\":\"d81f4552119ba1336ecf62ca0cf73558ed5cc40d\"},\"payload\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-overlap-view-vjp167-complete-reference-source-zlib-v1.json\",\"mode\":384,\"bytes\":1886572,\"sha256\":\"37223f2a3e017ad489df214e2e6edb6f0aabeee0c26767b711cdb369540e25b2\",\"git_blob_sha1\":\"a5d48d15aa8e84d46ce9702fc95faa6c8b7fa98c\"},\"derivation_path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-overlap-view-vjp167-fixed-reference-v1-derivation.json\",\"intent_path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-overlap-view-vjp167-reference-source-intent-v1.json\"}")
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def checked_text(item):
 b=item["text"].encode();need(len(b)==item["bytes"]and sha(b)==item["sha256"],"complete embedded source")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob_sha1"],"complete source Git blob");return b
def meta(s):
 return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_uid,s.st_gid)
def stable(p,pin):
 p=Path(p).absolute();need(p.resolve(strict=True)==p,'canonical non-symlink stage input')
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular singly linked stage input')
 b=p.read_bytes();z=p.lstat();need(meta(a)==meta(z),'stable complete stage input')
 need(len(b)==pin['bytes']and sha(b)==pin['sha256'],'whole stage bytes '+str(p))
 if pin.get('mode')is not None:need(stat.S_IMODE(a.st_mode)==pin['mode'],'exact stage input mode')
 return b
def create(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,0o600)
 need(stable(p,dict(bytes=len(b),sha256=sha(b),mode=0o600))==b,'complete created source readback')
def absent(p):
 try:Path(p).lstat()
 except FileNotFoundError:return
 raise AssertionError('exact new path must be absent: '+str(p))
def pin(raw):
 return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def module(p,name,expected):
 raw=stable(p,expected);s=importlib.util.spec_from_file_location(name,p)
 m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def run():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and
      sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch'not in sys.modules,
      'original SOURCE-only interpreter boundary')
 need(str(Path.cwd().resolve())==CFG['repository'],'original repository cwd')
 packed=stable(CFG['payload']['path'],CFG['payload']);container=json.loads(packed)
 need(container['schema']=='heptatorch.overlap-vjp167.complete-source-zlib.v1','one source payload schema')
 encoded=base64.b64decode(container['base64'],validate=True)
 need(pin(encoded)==container['compressed'],'complete compressed payload identity')
 decoder=zlib.decompressobj();raw=decoder.decompress(encoded,container['decoded']['bytes']+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one bounded complete zlib stream')
 raw+=decoder.flush();need(pin(raw)==container['decoded'],'whole decoded source payload')
 data=json.loads(raw)
 need(data['schema']=='heptatorch.overlap-vjp167.complete-reference-source.v1'and
      data['directory']==CFG['directory']and data['source_output']==CFG['source_output']and
      len(data['files'])==CFG['files'],'exact new package and output')
 files={}
 for item in data['files']:
  name=item['name'];p=PurePosixPath(name)
  need(type(name)is str and bool(name)and not p.is_absolute()and p.as_posix()==name and
       all(part not in('.','..','')for part in p.parts)and name not in files,'unique exact source path')
  b=checked_text(item)
  if name.endswith('.py'):compile(b,name,'exec',dont_inherit=True,optimize=0)
  files[name]=b
 contract=files['reference-contract.json'];need(pin(contract)==CFG['contract'],'static complete contract')
 c=json.loads(contract)
 need(set(files)==set(c['local_inputs'])|{'reference-contract.json'},'entire source file set')
 for name,expected in c['local_inputs'].items():
  need(pin(files[name])=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')}and
       expected['mode']==0o600,'whole local source identity and final mode')
 own=Path(__file__).read_bytes();proof_raw=Path(CFG['derivation_path']).read_bytes();proof=json.loads(proof_raw)
 parent=files['history/source160-installer.py']
 need(proof['before']==pin(parent)and proof['after']==pin(own),'full installer endpoints')
 current=parent.decode()
 for e in proof['edits']:
  need(e['count']==1 and current.count(e['before'])==1,'full installer forward occurrence')
  current=current.replace(e['before'],e['after'],1)
 need(current.encode()==own,'complete installer forward')
 for e in reversed(proof['edits']):
  need(current.count(e['after'])==1,'full installer inverse occurrence')
  current=current.replace(e['after'],e['before'],1)
 need(current.encode()==parent,'complete original installer restored')
 intent_raw=Path(CFG['intent_path']).read_bytes();intent=json.loads(intent_raw)
 need(intent['request']==c['source_request']and intent['static_contract']==CFG['contract'],
      'exact reviewed SOURCE request and static contract')
 for key,p,b in [('installer',Path(__file__),own),('payload',Path(CFG['payload']['path']),packed),
                 ('derivation',Path(CFG['derivation_path']),proof_raw)]:
  need(intent[key]['path']==str(p)and all(intent[key][k]==pin(b)[k]for k in pin(b)),
       'complete reviewed C stage identity: '+key)
  stable(p,dict(pin(b),mode=0o600))
 stable(CFG['intent_path'],dict(pin(intent_raw),mode=0o600))
 for spelling,expected in c['external_sources'].items():stable(spelling,expected)
 Q=Path(CFG['directory']);O=Path(CFG['source_output']);absent(Q);absent(O)
 need(Q.parent.resolve(strict=True)==Q.parent,'canonical existing source parent')
 Q.mkdir(exist_ok=False)
 for name,b in files.items():create(Q/name,b)
 ad=module(Q/'admission.py','overlap_vjp167_admission',c['local_inputs']['admission.py'])
 gate=module(Q/'source_gate.py','overlap_vjp167_source_gate',c['local_inputs']['source_gate.py'])
 gate.main(Q,O,[str(Path(__file__)),CFG['payload']['path'],CFG['derivation_path'],CFG['intent_path']])
 need('torch'not in sys.modules,'SOURCE preparation never imported Torch')
if __name__=='__main__':run()
