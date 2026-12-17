"""Read every byte and mode of this exact 3033 image successor before native execution."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary complete source input')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(b)==s.st_size,'complete source stable across read');return b
def nonmain(raw):
 tree=ast.parse(raw)
 return {node.name:ast.get_source_segment(raw,node) for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.name!='main'}
def verify(expected):
 raw=read(HERE/'source-index.json');need(pin(raw)['sha256']==expected,'external entire source index pin');index=json.loads(raw)
 files=index['files'];actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
 need(actual==set(files)|{'source-index.json'} and all(not p.is_symlink() for p in HERE.rglob('*')),'complete all-and-only original source census')
 bodies={}
 for name,w in files.items():
  p=HERE/name;b=read(p);need(pin(b)=={k:w[k] for k in ('bytes','sha256','blob')} and stat.S_IMODE(p.stat().st_mode)==w['mode'],'full source bytes and explicit source mode: '+name);bodies[name]=b.decode('utf-8')
  if name.endswith('.py'):compile(bodies[name],str(p),'exec',dont_inherit=True)
 producer=json.loads(bodies['producer-successor-inverse.json'])
 for row in producer['records']:
  prior=row['complete_basis_source'];current=bodies[row['derived']]
  need(pin(prior.encode())==row['basis_pin'] and pin(current.encode())==row['derived_pin'],'complete prior and current producer source')
  value=prior
  for e in row['edits']:
   need(value.count(e['before'])==e['count'],'each exact producer edit');value=value.replace(e['before'],e['after'])
  need(value==current,'every producer source byte explained')
  for e in reversed(row['edits']):
   need(value.count(e['after'])==e['count'],'each exact producer inverse');value=value.replace(e['after'],e['before'])
  need(value==prior,'whole original producer recovered')
 proof=json.loads(bodies['image-inverse.json']);old=bodies['basis/native48-image2846.py'];new=bodies['observer/native48.py']
 need(pin(old.encode())==proof['original'] and pin(new.encode())==proof['derived'],'whole original and successor driver identities')
 replay=old
 for edit in proof['edits']:
  need(replay.count(edit['before'])==edit['count']==1,'each of three original identity literals is unique');replay=replay.replace(edit['before'],edit['after'])
 need(replay==new and len(proof['edits'])==3,'all and only the three source/image/function-count changes')
 for edit in reversed(proof['edits']):
  need(replay.count(edit['after'])==1,'each replacement has one inverse');replay=replay.replace(edit['after'],edit['before'])
 need(replay==old and nonmain(new)==nonmain(old),'whole original driver inverse and all non-main functions byte-identical')
 original=proof['original_observer19'];need(len(original)==19 and {p.name for p in (HERE/'observer').iterdir()}==set(original),'exact original nineteen observer filenames')
 for name,w in original.items():
  body=old if name=='native48.py' else bodies['observer/'+name]
  need(pin(body.encode())=={k:w[k] for k in ('bytes','sha256','blob')},'all eighteen helper files and complete prior driver byte-identical')
 for name,w in files.items():need(pin(read(HERE/name))=={k:w[k] for k in ('bytes','sha256','blob')},'all source bytes unchanged after whole inverse')
 return dict(status='PASS_COMPLETE3033_CLONE54_SOURCE_ONLY',files=len(files)+1,observer_files=19,identity_edits=3,unchanged_helpers=18,literal_cases=54,whole_original_inverse=True,numeric_predicates_unchanged=True,Owner_predicates_unchanged=True,actual_native_qualification=False,index=pin(raw))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'actual -I -S -B source verifier')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.source_index_sha256)
 with a.output.open('x') as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main()
