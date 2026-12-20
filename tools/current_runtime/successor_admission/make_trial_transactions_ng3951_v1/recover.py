"""Read all transport bytes, restore complete originals, optionally replay in a fresh identity."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'regular single-link input');b=p.read_bytes()
 need((s.st_ino,s.st_dev,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(p.stat().st_ino,p.stat().st_dev,p.stat().st_size,p.stat().st_mtime_ns,p.stat().st_ctime_ns),'unchanged whole input');return b
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)==b,'restored complete bytes')
def inside(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and p.parts and all(x not in('..','.')for x in p.parts)and str(p)==name,'strict relative path');return root.joinpath(*p.parts)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated assertions enabled')
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--evidence-output',type=Path,required=True);p.add_argument('--replay',action='store_true');a=p.parse_args();out=a.output.resolve();e=a.evidence_output.resolve();need(out!=e and out not in e.parents and e not in out.parents,'separate fresh roots');out.mkdir(parents=True,exist_ok=False);e.mkdir(parents=True,exist_ok=False)
 put(e/'executed-reader.py',read(Path(__file__).resolve()))
 ix=json.loads(read(ROOT/'transport-index.json'));manifest_raw=read(ROOT/'originals-manifest.json');need(pin(manifest_raw)==ix['manifest'],'whole manifest');manifest=json.loads(manifest_raw)
 compressed=bytearray();transport=[]
 for r in ix['chunks']:
  b=read(inside(ROOT,r['path']));need(pin(b)==r['encoded'],'whole encoded part');need(b.endswith(b'\n')and b.count(b'\n')==1,'canonical base64 line');raw=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(raw)+b'\n'==b and pin(raw)==r['raw']and r['start']==len(compressed),'whole decoded ordered part');compressed.extend(raw);transport.append(dict(path=r['path'],**pin(b)))
 need(pin(compressed)==ix['compressed'],'whole compressed originals');tarbytes=lzma.decompress(compressed);need(pin(tarbytes)==ix['tar'],'whole decompressed originals')
 expected={r['path']:r for r in manifest['files']};need(len(expected)==len(manifest['files']),'unique manifest');restored=[]
 with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:')as tar:
  members=tar.getmembers();need([m.name for m in members]==sorted(expected),'exact ordered full archive population')
  for m in members:
   r=expected[m.name];need(m.isfile()and not m.linkname and m.mode==r['mode']and m.size==r['bytes'],'ordinary exact-mode archive member');b=tar.extractfile(m).read();need(pin(b)=={k:r[k]for k in('bytes','sha256')},'complete archived member');q=inside(out,m.name);put(q,b,r['mode']);s=q.stat();restored.append(dict(path=m.name,mode=stat.S_IMODE(s.st_mode),physical=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns],**pin(read(q))))
 need(sum(r['bytes']for r in restored)==manifest['total_bytes'],'full restored bytes');put(e/'restored-inputs.json',enc(restored));put(e/'transport-readback.json',enc(transport))
 result=dict(status='PASS_COMPLETE_ORIGINALS_RESTORATION',files=len(restored),bytes=sum(r['bytes']for r in restored),archive=pin(compressed),tar=pin(tarbytes),old_physical_ledgers_reused=False,replayed=False)
 if a.replay:
  reports=[]
  for program,original_dir,outputs in [('prove_trial_transactions','actual-transactions-v2',['proof.json']),('prove_semantic_selection','actual-selection-v1',['proof.json']),('prove_semantic_propagation','actual-propagation-v1',['proof.json']),('prove_capacity_error_status','actual-capacity-status-v1',['proof.json']),('check_trial_controls','actual-controls-v1',['proof.json'])]:
   stage=e/program;stage.mkdir()
   argv=[str(Path(sys.executable).resolve()),'-I','-S','-B',str(out/'source'/(program+'.py')),'--inputs',str(out/'trial'),'--output',str(stage/'new-result')];put(stage/'request.json',enc(dict(argv=argv,cwd=str(out),timeout_seconds=120,new_physical_identity=True)))
   t=time.monotonic();timed_out=False
   try:p=subprocess.run(argv,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120);code=p.returncode;stdout=p.stdout;stderr=p.stderr
   except subprocess.TimeoutExpired as x:code=None;timed_out=True;stdout=x.stdout or b'';stderr=x.stderr or b''
   put(stage/'stdout',stdout);put(stage/'stderr',stderr);term=dict(exit_code=code,elapsed_seconds=time.monotonic()-t,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=not timed_out,stderr_EOF=not timed_out,timed_out=timed_out);put(stage/'terminal.json',enc(term));need(code==0 and stderr==b''and not timed_out,'fresh full component replay')
   for name in outputs:
    old=read(out/'trial'/original_dir/'result'/name);fresh=read(stage/'new-result'/name);need(fresh==old,'whole deterministic proof identity');reports.append(dict(program=program,name=name,proof=pin(fresh)))
  result.update(status='PASS_COMPLETE_RESTORATION_AND_FRESH_REPLAY',replayed=True,proofs=reports)
 put(e/'report.json',enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()

