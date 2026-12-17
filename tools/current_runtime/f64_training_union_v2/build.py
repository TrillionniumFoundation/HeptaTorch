#!/usr/bin/env python3
"""Execute the whole3167 launcher and all prior inverses, then one explicit successor driver."""
import hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'whole ordinary build input')
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')) and len(raw)==before.st_size,'complete stable source')
 return raw
def derive(raw,edits,label):
 text=raw.decode()
 for e in edits:
  need(text.count(e['before'])==e['count'] and e['after'] not in text,label+' forward count')
  text=text.replace(e['before'],e['after'])
 inverse=text
 for e in reversed(edits):
  need(inverse.count(e['after'])==e['count'],label+' inverse count');inverse=inverse.replace(e['after'],e['before'])
 need(inverse.encode()==raw,label+' entire original inverse')
 return text
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated paired build')
 declaration=json.loads(read(HERE/'paired-build-inverse.json'))
 fixed={str(ROOT/p):v for p,v in declaration['complete_original_builder_sources'].items()}
 for path,expected in fixed.items():need(pin(read(path))==expected,'entire original builder helper '+path)
 for name in ('build.py','basis-paired3167.py','paired-build-derived.py','paired-build-inverse.json'):
  path=HERE/name;fixed[str(path)]=pin(read(path))
 old_path=ROOT/declaration['original_launcher']['path'];raw=read(old_path)
 need(pin(raw)=={k:declaration['original_launcher'][k] for k in ('bytes','sha256')},'whole original3167 launcher')
 effective=derive(raw,declaration['launcher_edits'],'complete3167 launcher with one explicit execution handoff')
 def execute_successor(old_driver,environment):
  basis=read(HERE/'basis-paired3167.py')
  need(old_driver.encode()==basis and pin(basis)=={k:declaration['basis'][k] for k in ('bytes','sha256')},'complete3167 driver after every original launcher proof')
  driver=derive(basis,declaration['edits'],'complete3167 to repaired-union3168 paired driver')
  need(driver.encode()==read(HERE/'paired-build-derived.py') and pin(driver.encode())==declaration['derived'],'entire frozen successor driver')
  child=dict(environment);child['__file__']=str(HERE/'build.py')
  child['CLONE_BUILD_ORIGINAL']=HERE/'basis-paired3167.py';child['CLONE_BUILD_ORIGINAL_SHA']=pin(basis)['sha256']
  inherited=dict(environment['UNION_COMPLETE_BUILDER_INPUTS'])
  for path,expected in fixed.items():
   need(path not in inherited or inherited[path]==expected,'whole old/new builder pin agreement');inherited[path]=expected
  child['UNION_COMPLETE_BUILDER_INPUTS']=inherited
  child['CLONE_BUILD_DERIVATION']=dict(environment['CLONE_BUILD_DERIVATION'],complete3167_to_union3168=declaration,
   complete_original3167_launcher_inverse=True,actual_parameter_nan_launcher_argv=list(sys.orig_argv),
   actual_parameter_nan_forwarded_argv=[str(HERE/'build.py'),*sys.argv[1:]],all_original_source_object_stream_and_inventory_predicates_preserved=True)
  argv=list(sys.argv)
  try:
   sys.argv=[str(HERE/'build.py'),*argv[1:]]
   exec(compile(driver,str(HERE/'paired-build-derived.py'),'exec',dont_inherit=True,optimize=0),child)
  finally:sys.argv=argv
 scope=dict(__name__='__main__',__file__=str(old_path),_EXEC_SUCCESSOR_DRIVER=execute_successor)
 try:exec(compile(effective,str(HERE/'build.py')+':complete-original3167-launcher','exec',dont_inherit=True,optimize=0),scope)
 finally:
  for path,expected in fixed.items():need(pin(read(path))==expected,'every complete old/new builder input unchanged')
if __name__=='__main__':main()
