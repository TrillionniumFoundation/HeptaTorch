"""Verify all local route-proof originals and replay without changing any original gate."""
from pathlib import Path
import argparse,base64,hashlib,io,json,os,stat,subprocess,sys,tarfile,time,zlib
HERE=Path(__file__).resolve().parent
def h(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=h(b))
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def info(p):
 before=physical(p.stat());b=p.read_bytes();assert physical(p.stat())==before
 return dict(pin(b),mode=stat.S_IMODE(before[2]),physical=before)
def safe(name):
 p=Path(name);assert not p.is_absolute()and'..'not in p.parts and p.as_posix()==name and p.parts
 return p
def main():
 assert __debug__ and not sys.flags.optimize
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--output',type=Path,help='Restore all original files into a new directory')
 ap.add_argument('--existing',type=Path,help='Compare against the unchanged original proof directory')
 ap.add_argument('--replay-output',type=Path,help='Execute the archived source proof into a new directory')
 a=ap.parse_args();assert not(a.output and a.existing)
 assert not a.replay_output or a.output or a.existing
 began=time.monotonic()
 public={p.relative_to(HERE).as_posix():info(p)for p in HERE.rglob('*')if p.is_file()}
 c=json.loads((HERE/'container.json').read_bytes())
 mb=(HERE/'originals-manifest.json').read_bytes()
 assert pin(mb)==dict(bytes=c['manifest_bytes'],sha256=c['manifest_sha256'])
 ix=json.loads(mb);rows={r['path']:r for r in ix['files']}
 assert len(rows)==len(ix['files'])==ix['members']==c['members']
 assert sum(r['bytes']for r in rows.values())==ix['logical_bytes']==c['logical_bytes']
 chunks=[]
 for r in c['parts']:
  e=(HERE/safe(r['path'])).read_bytes()
  assert pin(e)==dict(bytes=r['encoded_bytes'],sha256=r['encoded_sha256'])and e.endswith(b'\n')
  b=base64.b64decode(e[:-1],validate=True);assert base64.b64encode(b)+b'\n'==e
  assert pin(b)==dict(bytes=r['bytes'],sha256=r['sha256']);chunks.append(b)
 blob=b''.join(chunks);del chunks
 assert pin(blob)==dict(bytes=c['compressed_bytes'],sha256=c['compressed_sha256'])
 d=zlib.decompressobj(31);raw=d.decompress(blob)+d.flush();del blob
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert pin(raw)==dict(bytes=c['tar_bytes'],sha256=c['tar_sha256'])
 if a.output:
  a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
 keep={'work/actual-v1/report.json','work/actual-v1/summary.json','work/control-v1/terminal.json',
       'work/control-v1/stdout','work/control-v1/stderr','work/to_command_clone.py','work/run.py','work/preparation-spec.json'}
 captured={};restored={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();assert len(members)==len(rows)+1 and all(m.isfile()for m in members)
  assert len({m.name for m in members})==len(members)
  assert {m.name for m in members}=={'originals-manifest.json'}|{'originals/'+p for p in rows}
  assert tar.extractfile('originals-manifest.json').read()==mb
  for rel,r in rows.items():
   assert safe(rel).parts[0]=='work'
   m=tar.getmember('originals/'+rel);b=tar.extractfile(m).read()
   assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
   if rel in keep:captured[rel]=b
   if a.existing:
    p=a.existing/safe(rel).relative_to('work')
    assert info(p)=={k:r[k]for k in('bytes','sha256','mode','physical')}
   if a.output:
    p=a.output/'originals'/safe(rel);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    p.chmod(r['mode']);restored[rel]=info(p)
    assert {k:restored[rel][k]for k in('bytes','sha256','mode')}=={k:r[k]for k in('bytes','sha256','mode')}
 del raw
 report=json.loads(captured['work/actual-v1/report.json'])
 summary=json.loads(captured['work/actual-v1/summary.json'])
 terminal=json.loads(captured['work/control-v1/terminal.json'])
 assert report['status']==summary['status']=='PASS_LOCAL_ORIGINAL_DTYPE_TO_COMMAND'
 assert pin(captured['work/actual-v1/report.json'])==summary['report']
 assert terminal['exit_code']==0 and not terminal['timeout']and terminal['stdout_EOF']and terminal['stderr_EOF']
 for name in('stdout','stderr'):assert pin(captured['work/control-v1/'+name])==terminal[name]
 assert not captured['work/control-v1/stderr']and json.loads(captured['work/control-v1/stdout'])==summary
 assert report['all_input_bytes_modes_and_physical_identities_unchanged']and report['all_complete_input_copies_verified']
 assert len(report['inputs'])==summary['inputs']==80
 for path,r in report['inputs'].items():
  row=rows['work/actual-v1/'+r['stored_as']]
  assert {k:row[k]for k in('bytes','sha256','mode')}=={k:r[k]for k in('bytes','sha256','mode')}
  final=report['input_final_readback'][path]
  assert final['physical']==r['physical']and final['stored_physical']==row['physical']
  assert final['bytes']==r['bytes']and final['sha256']==r['sha256']
 proof=report['proof']
 assert proof['actual_routes']['cases']==len(proof['actual_routes']['facts'])==192
 assert proof['selector']['cases']==10 and len(proof['negative_controls'])==8
 assert all(x['status']=='REJECTED'for x in proof['negative_controls'])
 assert proof['unchanged_original_NG_proof']['cases']==proof['unchanged_original_NG_proof']['original_helper_proof']['cases']==192
 assert proof['source_sha256']==c['actual_source_sha256']
 assert all(proof[k]is False for k in('native_executed','source33_admitted','original35_qualified','default_promoted','owner_lifetime_proved','constructor_population_proved'))
 for name in('to_command_clone.py','run.py'):assert(HERE/name).read_bytes()==captured['work/'+name]
 replay=None
 if a.replay_output:
  out=a.replay_output.absolute();out.mkdir(parents=True,exist_ok=False)
  work=a.existing.absolute()if a.existing else a.output/'originals/work'
  before_spec=captured['work/preparation-spec.json'];spec=json.loads(before_spec);changed=before_spec;edits=[]
  for key in('actual','ng','previous','canonical'):
   old=spec['sources'][key]['path'];new=str(work/'actual-v1'/safe(report['inputs'][old]['stored_as']))
   before=json.dumps(old,ensure_ascii=False).encode();after=json.dumps(new,ensure_ascii=False).encode()
   assert changed.count(before)==1;changed=changed.replace(before,after,1)
   edits.append(dict(role=key,before=before.decode(),after=after.decode()))
  inverse=changed
  for edit in reversed(edits):
   before,after=edit['before'].encode(),edit['after'].encode()
   assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
  assert inverse==before_spec
  spec_path=out/'input-spec.json';spec_path.write_bytes(changed)
  (out/'path-only-inverse.json').write_text(json.dumps(dict(before=pin(before_spec),after=pin(changed),edits=edits,whole_inverse_exact=True),sort_keys=True,indent=2)+'\n')
  control=out/'control';control.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(work/'run.py'),'--input-spec',str(spec_path),'--output',str(out/'result')]
  (control/'request.json').write_text(json.dumps(dict(argv=argv,cwd='/',timeout_seconds=180),sort_keys=True,indent=2)+'\n')
  start=time.monotonic()
  p=subprocess.Popen(argv,cwd='/',stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  try:stdout,stderr=p.communicate(timeout=180);timeout=False
  except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timeout=True
  (control/'stdout').write_bytes(stdout);(control/'stderr').write_bytes(stderr)
  term=dict(exit_code=p.returncode,timeout=timeout,elapsed_seconds=time.monotonic()-start,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True)
  (control/'terminal.json').write_text(json.dumps(term,sort_keys=True,indent=2)+'\n')
  assert p.returncode==0 and not timeout and stderr==b''
  new_report=json.loads((out/'result/report.json').read_bytes())
  assert new_report['status']==report['status']and new_report['proof']==proof
  assert new_report['all_input_bytes_modes_and_physical_identities_unchanged']
  replay=dict(terminal=term,entire_proof_result_identical=True,actual_route_cases=192,selector_cases=10,negative_controls=8)
 for rel,before in restored.items():assert info(a.output/'originals'/rel)==before
 if a.existing:
  for rel,r in rows.items():assert info(a.existing/safe(rel).relative_to('work'))=={k:r[k]for k in('bytes','sha256','mode','physical')}
 assert {p.relative_to(HERE).as_posix():info(p)for p in HERE.rglob('*')if p.is_file()}==public
 result=dict(status='PASS_COMPLETE_LOCAL_ROUTE_PACKAGE',members=c['members'],logical_bytes=c['logical_bytes'],
             actual_route_cases=192,selector_cases=10,negative_controls=8,original_NG_cases=192,historical_cases=192,
             all_public_and_restored_files_unchanged=True,replay=replay,native_executed=False,
             source33_admitted=False,original35_qualified=False,default_promoted=False,physical_qualification_transferred=False,
             elapsed_seconds=time.monotonic()-began)
 if a.replay_output:(a.replay_output/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 elif a.output:(a.output/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
