"""Restore and reproduce the fixed source-only 6120 capacity candidate."""
import argparse,base64,hashlib,json,os,shutil,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath

def sha(b):return hashlib.sha256(b).hexdigest()
def jb(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def checked_path(root,name):
 q=PurePosixPath(name)
 assert name and not q.is_absolute() and '..' not in q.parts and str(q)==name and '\\' not in name
 return root.joinpath(*q.parts)
def run_process(argv,out,expected):
 out.mkdir(parents=True,exist_ok=False)
 write(out/'request.json',jb({'argv':argv,'expected_exit':expected,'timeout_seconds':120}))
 t=time.monotonic()
 with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:
  p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=out)
  try:code=p.wait(timeout=120);timeout=False
  except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
  stdout.flush();os.fsync(stdout.fileno());stderr.flush();os.fsync(stderr.fileno())
 terminal={'exit_code':code,'elapsed_seconds':time.monotonic()-t,'timed_out':timeout,
           'stdout_EOF':True,'stderr_EOF':True,
           'stdout':{'bytes':(out/'stdout').stat().st_size,'sha256':sha((out/'stdout').read_bytes())},
           'stderr':{'bytes':(out/'stderr').stat().st_size,'sha256':sha((out/'stderr').read_bytes())}}
 write(out/'terminal.json',jb(terminal));assert not timeout and code==expected
 if expected==0:assert terminal['stderr']['bytes']==0
 return terminal

def main():
 assert __debug__ and not sys.flags.optimize
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
 a.add_argument('--output',type=Path,required=True);x=a.parse_args()
 root=x.root.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
 before={};manifest=json.loads((root/'manifest.json').read_bytes())
 assert manifest['schema']=='heptatorch.capacity6120-public-source.v1'
 for row in manifest['files']:
  p=checked_path(root,row['path']);assert p.is_file() and not p.is_symlink()
  st=physical(p);b=p.read_bytes();assert physical(p)==st
  assert len(b)==row['bytes'] and sha(b)==row['sha256'];before[row['path']]={'physical':st,**row}
 mp=root/'manifest.json';before['manifest.json']={'physical':physical(mp),'path':'manifest.json','bytes':mp.stat().st_size,'sha256':sha(mp.read_bytes())}
 write(out/'package-inputs-before.json',jb(before))
 index=json.loads((root/'archive-index.json').read_bytes())
 archive=out/'originals.tar.xz';h=hashlib.sha256();length=0
 with archive.open('xb') as f:
  for part in manifest['transport_parts']:
   text=checked_path(root,part['path']).read_bytes();assert text.endswith(b'\n')
   b=base64.b64decode(text[:-1],validate=True);assert len(b)==part['decoded_bytes'] and sha(b)==part['decoded_sha256']
   f.write(b);h.update(b);length+=len(b)
  f.flush();os.fsync(f.fileno())
 assert length==manifest['archive']['bytes'] and h.hexdigest()==manifest['archive']['sha256']
 expected={}
 for row in index['members']:
  assert row['sha256'] not in expected or expected[row['sha256']]==row['bytes']
  expected[row['sha256']]=row['bytes']
 atoms=out/'atoms';atoms.mkdir();seen=set()
 with tarfile.open(archive,'r:xz') as tf:
  for member in tf:
   assert member.isfile() and member.name.startswith('atoms/')
   key=member.name[6:];assert key in expected and key not in seen
   b=tf.extractfile(member).read();assert len(b)==expected[key] and sha(b)==key
   write(atoms/key,b,0o444);seen.add(key)
 assert seen==expected.keys()
 originals=out/'originals';originals.mkdir();restored=[]
 for row in index['members']:
  p=checked_path(originals,row['name']);p.parent.mkdir(parents=True,exist_ok=True)
  assert not p.exists();shutil.copyfile(atoms/row['sha256'],p);p.chmod(row['mode'])
  b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
  restored.append({'name':row['name'],'bytes':len(b),'sha256':row['sha256'],'mode':row['mode'],'new_physical':physical(p)})
 assert len(restored)==index['selected_files']
 write(out/'restoration.json',jb({'status':'PASS_COMPLETE_NEW_IDENTITY_RESTORATION','files':len(restored),'bytes':sum(r['bytes'] for r in restored),'members':restored}))
 work=originals/'work';basis=originals/'basis';script=work/'source/materialize.py'
 actual={}
 for label,request,expected in [('candidate','candidate-request.json',0),('four-cycle','four-cycle-control-request.json',1),('six-cycle','six-cycle-control-request.json',1)]:
  product=out/('source-'+label)
  argv=[sys.executable,'-I','-S','-B',str(script),'--basis',str(basis),'--request',str(work/request),'--output',str(product)]
  terminal=run_process(argv,out/('control-'+label),expected)
  report=json.loads((product/'report.json').read_bytes())
  if expected==0:
   assert report['status']=='PASS_SOURCE_ONLY_COMPLETE_BODY_UNIT_MANIFEST_INVERSE'
   assert report['whole_bodies_byte_identical']==3829 and report['full_unit_inverses']==31
   assert report['manifest_inverse_byte_exact'] and report['external_calls']==32504
   assert report['after_resources']['scan3920v1_03']['instructions']==7832
   assert report['after_resources']['scan3920v1_18']['signatures']==236
   assert report['all_14_limits_unchanged'] and not report['cold_object_image_stack_qualification']
   old=work/'materialized-v1/candidate';new=product/'candidate'
   of={str(p.relative_to(old)):p for p in old.rglob('*') if p.is_file()}
   nf={str(p.relative_to(new)):p for p in new.rglob('*') if p.is_file()}
   assert of.keys()==nf.keys() and len(of)==35
   for name,p in of.items():assert p.read_bytes()==nf[name].read_bytes() and stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(nf[name].stat().st_mode)
  else:
   assert report['status']=='FAIL_SOURCE_ONLY' and report['error']=='cyclic module imports'
  actual[label]={'terminal':terminal,'report':{'path':str(product/'report.json'),'bytes':(product/'report.json').stat().st_size,'sha256':sha((product/'report.json').read_bytes())},'matched_expected_result':True}
 for name,row in before.items():
  p=root/name;assert physical(p)==row['physical'];b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256']
 write(out/'package-inputs-after.json',jb(before))
 result={'status':'PASS_SOURCE_ONLY_CAPACITY22_COMPLETE_PUBLIC_ENTRY','restored_files':len(restored),'restored_bytes':sum(r['bytes'] for r in restored),
         'runtime_sha256':'6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066',
         'functions_byte_identical':3829,'units':31,'moves':22,'external_calls':32504,'external_call_headroom':264,
         'unit03_instruction_headroom':360,'unit18_signature_headroom':20,'all35_materialized_files_byte_identical':True,
         'actual':actual,'all_package_inputs_unchanged':True,'compiler_executed':False,'native_executed':False,'torch_executed':False,
         'object_link_image_stack_qualification':False,'source33_qualified':False,'original35_qualified':False,'global_ownership_qualified':False,'default_changed':False}
 write(out/'report.json',jb(result));print(json.dumps({k:result[k] for k in ['status','restored_files','functions_byte_identical','moves','external_calls']}))
 return 0
if __name__=='__main__':raise SystemExit(main())
