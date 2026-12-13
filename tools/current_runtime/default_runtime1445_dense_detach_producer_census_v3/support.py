"""Stable whole-input reads and exact source loading; no subprocess or oracle."""
from pathlib import Path
import hashlib,json,os,stat,types

def need(value,message):
 if not value:raise ValueError('dense detach source admission: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def signature(v):return(v.st_dev,v.st_ino,v.st_size,v.st_mode,v.st_mtime_ns,v.st_ctime_ns)

class Inputs:
 def __init__(self):self.rows={}
 def bind(self,path,expected=None,size=None,mode=None):
  path=Path(path).absolute();before=path.lstat()
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'regular single-link whole input '+str(path))
  raw=path.read_bytes();after=path.lstat()
  need(signature(before)==signature(after)and len(raw)==before.st_size,'stable complete input '+str(path))
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),identity=list(signature(after)))
  need((expected is None or row['sha256']==expected)and(size is None or len(raw)==size)
       and(mode is None or row['mode']==mode),'fixed complete identity '+str(path))
  need(str(path)not in self.rows or self.rows[str(path)]==row,'unchanged repeated binding '+str(path))
  self.rows[str(path)]=row;return raw
 def unchanged(self):
  for name in list(self.rows):
   row=self.rows[name];self.bind(name,row['sha256'],row['bytes'],row['mode'])
  return True

def pinned(inputs,path,row):return inputs.bind(Path(path),row['sha256'],row['bytes'],row.get('mode'))
def module(raw,path,name):
 value=types.ModuleType(name);value.__file__=str(path);value.__package__=''
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__);return value
def write(path,raw):
 path=Path(path)
 with path.open('xb')as file:file.write(raw)
 os.chmod(path,0o600);need(path.read_bytes()==raw,'complete create-only output '+str(path))
def contract(root,expected,inputs):
 root=Path(root).resolve(strict=True);raw=inputs.bind(root/'source-contract.json',expected);value=json.loads(raw)
 need(value['schema']=='heptatorch.default1445.dense-detach-entry-successors.v1'
      and value['native_executed']is False and value['candidate_source_unchanged']is True
      and value['original_suite_results_rewritten']is False,'explicit observer contract and unchanged candidate')
 for name,pin in value['local_inputs'].items():
  relative=Path(name);need(not relative.is_absolute()and'..'not in relative.parts,'safe complete local input')
  pinned(inputs,root/relative,pin)
 return value
