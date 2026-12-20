"""Retain complete pinned actual and canonical HIA source; no native execution."""
from pathlib import Path
import argparse,hashlib,importlib.util,io,json,os,re,stat,sys,tarfile,time,traceback
HERE=Path(__file__).resolve().parent
REPO=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
SOURCE=Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first/runtime.hepta')
SOURCE_SHA='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CANONICAL_SHA='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
NAMES=('binary_saved_get','typed_descriptor','incoming_mark_preserve_targets','scalar_previous_typed_descriptor','scalar_previous_incoming_mark_preserve_targets','gradient_workspace_size','history_prepare_leaf','gradient_new','descriptor','descriptor_page','alloc','storage_capacity','dview_previous_mark_preserve_targets')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);start=time.monotonic();inputs={};saved={}
 def bind(path,expected=None):
  p=Path(path).absolute();s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary source input');b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'whole stable source input');row=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=identity(s));need(expected is None or row['sha256']==expected,'whole source pin '+str(p));need(str(p)not in inputs or inputs[str(p)]==row,'source input unchanged '+str(p));inputs[str(p)]=row;return b
 def audit(event,args):
  if event.startswith('subprocess.')or event in('os.system','os.exec','os.fork','os.forkpty','os.posix_spawn','pty.spawn','socket.__new__','socket.connect','ctypes.dlopen','ctypes.dlsym','ctypes.call_function'):raise RuntimeError('source extraction forbids '+event)
 sys.addaudithook(audit)
 report=dict(schema='heptatorch.original-resource7.complete-source-capture.v1',status='RUNNING',native_or_Torch_executed=False,source_extraction_is_qualification=False,full_pytorch_rewrite_complete=False)
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),'exact isolated original interpreter')
  lock=bind(HERE/'source-lock.json');index=json.loads(lock);need(index['schema']=='heptatorch.original-resource7.source-capture-source.v1'and set(index)=={'schema','files'},'closed source index');need({p.name for p in HERE.iterdir()}==set(index['files'])|{'source-lock.json'},'closed source population')
  for name,w in index['files'].items():need(pin(bind(HERE/name))==w,'whole capture source')
  actual=bind(SOURCE,SOURCE_SHA);saved['actual/runtime.hepta']=actual
  for name,w in [('qualify.py','5beb5d4d40267b6ee332b9e3ce4f22b9eb372235b382e807d6ae9b82f4cf73cf'),('adapter.py','f45579a304c51ea5d057e518aa455e07a64ebcf8d256d6d1c9044c7d238a087e'),('sources.json','863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a')]:saved['resource7/'+name]=bind(REPO/'tests/current_runtime_resources'/name,w)
  path=REPO/'tests/current_runtime_resources/qualify.py';spec=importlib.util.spec_from_file_location('original_resource7_source_reader',path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  canonical,inverse=mod.current_admission.restore_canonical(actual,bind);need(pin(canonical)['sha256']==CANONICAL_SHA,'complete actual canonical800 inverse');saved['canonical800/runtime.hepta']=canonical;saved['actual-complete-inverse.json']=js(inverse)
  for relative in ('tests/wrapped_scalar_resource_review/portable07b/source-obligations.json','tests/backward_private_cache_resource_review/obligations.json','tests/differentiable_view_preserve_resource_review/oom-budget.json'):
   saved['original-obligations/'+Path(relative).parent.name+'-'+Path(relative).name]=bind(REPO/relative)
  bodies={};selection={}
  for label,raw,want in(('actual',actual,3632),('canonical800',canonical,800)):
   matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n',raw,re.M|re.S));functions={m[1].decode():m[0]for m in matches};need(len(functions)==len(matches)==want,'full function census '+label);bodies[label]=functions;selection[label]={n:dict(**pin(functions[n]),text=functions[n].decode())for n in NAMES if n in functions}
   for name,body in functions.items():
    if any(name.endswith('_'+n)for n in NAMES)and name not in selection[label]:selection[label][name]=dict(**pin(body),text=body.decode())
  saved['complete-selected-functions.json']=js(selection)
  for path,row in list(inputs.items()):bind(path,row['sha256'])
  saved['all-source-inputs.json']=js(inputs);archive=out/'complete-sources.tar.xz';rows=[]
  with tarfile.open(archive,'x:xz',preset=6)as tar:
   for name,b in sorted(saved.items()):i=tarfile.TarInfo(name);i.size=len(b);i.mode=0o644;i.mtime=0;tar.addfile(i,io.BytesIO(b));rows.append(dict(path=name,**pin(b),mode=0o644))
  compressed=archive.read_bytes()
  with tarfile.open(archive,'r:xz')as tar:
   ms=tar.getmembers();need(len(ms)==len(rows),'complete source archive population')
   for m,row in zip(ms,rows):need(m.isfile()and m.name==row['path']and m.mode==row['mode']and pin(tar.extractfile(m).read())=={k:row[k]for k in('bytes','sha256')},'entire original source archive member')
  for path,row in list(inputs.items()):bind(path,row['sha256'])
  report.update(status='PASS_COMPLETE_ACTUAL_B689_AND_CANONICAL800_SOURCE_BYTES_ONLY',archive=pin(compressed),files=rows,source_sha256=SOURCE_SHA,canonical_source_sha256=CANONICAL_SHA,functions={k:len(v)for k,v in bodies.items()},selected_function_names={k:list(v)for k,v in selection.items()},all_inputs_unchanged=True,capture_source_lock=pin(lock),elapsed_seconds=time.monotonic()-start)
 except BaseException:report.update(status='FAIL_SOURCE_CAPTURE_ONLY',error=traceback.format_exc(),elapsed_seconds=time.monotonic()-start)
 with(out/'report.json').open('xb')as f:f.write(js(report))
 print(json.dumps({k:v for k,v in report.items()if k!='files'},sort_keys=True),flush=True);return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
