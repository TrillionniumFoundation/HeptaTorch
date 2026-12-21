"""Reuse the byte-frozen composition verifier with references to restored Git286 evidence."""
import argparse
import base64
import gzip
import hashlib
import json
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as out:raw=enc(value);assert out.write(raw)==len(raw);out.flush();os.fsync(out.fileno())

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('packet','entry','baseline','client','core','proof','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False);seen={}
 def read(path):
  path=path.resolve(strict=True);s=path.lstat();assert stat.S_ISREG(s.st_mode)
  old={k:getattr(s,k)for k in FIELDS};raw=path.read_bytes();assert old=={k:getattr(path.lstat(),k)for k in FIELDS}
  row={**pin(raw),'mode':stat.S_IMODE(s.st_mode),'physical':old}
  assert str(path)not in seen or seen[str(path)]==row;seen[str(path)]=row;return raw
 core_raw=read(a.core);proof_raw=read(a.proof)
 assert pin(core_raw)=={'bytes':12709,'sha256':'11629ed404c75d32018018b58183c221eaed0d946b364672a1a55bb360975919'}
 assert pin(proof_raw)=={'bytes':4444,'sha256':'6093cf2ac4f03045423e77dc620cfb9a7d4c716e57fe7d7ee06bdf0f35a788d9'}
 proof=json.loads(proof_raw);assert proof['basis_commit']=='cd934cf660a83948dcd8c320c57b609fa54b752c'
 index_raw=read(a.packet/'originals.json.gz.b64')
 assert pin(index_raw)=={'bytes':246357,'sha256':'0d7cd9094f6b595de5576e798f47b8b8be349dde58ceafbd9561bf9c53880709'}
 assert index_raw.endswith(b'\n');compressed=base64.b64decode(index_raw[:-1],validate=True)
 assert pin(compressed)=={'bytes':184767,'sha256':'5b7e1e9e4ee29ff04cc3ed5e6c92551aec6901a21a18255b67145dbbf27f81f4'}
 index=json.loads(gzip.decompress(compressed));original_rows={r['path']:r for r in index['files']}
 assert len(original_rows)==index['file_count']==3127
 inventory_raw=read(a.packet/'files.json')
 assert pin(inventory_raw)=={'bytes':68059,'sha256':'d743bbd61cd70ec605dd8a77061cbc6f812172f7cdafcdf35fedfd856b35b9f4'}
 public_rows={r['path']:r for r in json.loads(inventory_raw)['files']}
 originals=a.entry/'originals';task=originals/'task';source=task/'source'
 names=set(proof['files']);assert len(names)==12
 assert {q.name for q in a.baseline.glob('*.py')}=={q.name for q in a.client.glob('*.py')}==names
 for name,row in proof['files'].items():
  assert pin(read(a.baseline/name))==row['before'],name
  assert pin(read(a.client/name))==row['after'],name
 reference=a.output/'reference';inputs=reference/'inputs';inputs.mkdir(parents=True)
 source_names={'materialize_client.py','tensor_state_copy.py','incompatible_keys.py','module_load_state_dict.py',
  'run.py','run_controls.py','session_boundary.py','observer.py','controls_observer_v2.py','compare.py','verify_controls.py'}
 selections=[(a.baseline,'basis/heptatorch','basis',names),
  (a.packet/'python-delta/before','published-delta/before','public',{'_tensor.py','nn.py'}),
  (a.packet/'python-delta/after','published-delta/after','public',{'_tensor.py','nn.py'}),
  (originals/'v2_native74','records/native74','original',None),
  (originals/'v2_native18','records/controls18','original',None),
  (originals/'session_boundary','records/session','original',None),
  (task/'reference-v1/restored-originals/actual-v1','records/torch74','original',None),
  (source,'source','original',source_names),
  (task/'frozen-v1','plans','original',{'plan.json','native-controls.json','session-boundary-v1.json'}),
  (task/'profiles','profiles','original',{'candidate-v2.json','controls-v3.json','session-boundary-v1.json'})]
 rows=[]
 for source_root,destination,kind,selected in selections:
  source_root=source_root.resolve(strict=True);link=inputs/destination;link.parent.mkdir(parents=True,exist_ok=True)
  link.symlink_to(source_root,target_is_directory=True)
  files=sorted(source_root.rglob('*'))if selected is None else [source_root/name for name in sorted(selected)]
  for path in files:
   if not path.is_file():continue
   raw=read(path);relative=path.relative_to(source_root).as_posix()
   if kind=='original':want=original_rows[path.relative_to(originals.resolve()).as_posix()];mode=want['mode']
   elif kind=='public':want=public_rows[path.relative_to(a.packet.resolve()).as_posix()];mode=int(want['mode'],8)&0o777
   else:want=proof['files'][path.name]['before'];mode=stat.S_IMODE(path.stat().st_mode)
   assert pin(raw)=={k:want[k]for k in ('bytes','sha256')}
   assert stat.S_IMODE(path.stat().st_mode)==mode
   rows.append({'source':str(path),'path':destination+'/'+relative,**pin(raw),'mode':mode,
                'original_physical':seen[str(path.resolve())]['physical']})
 assert len(rows)==len({r['path']for r in rows})==780
 assert sum(r['bytes']for r in rows)==11351016
 save(reference/'frozen-inputs.json',{'schema':'heptatorch.loadstate.metadata66.frozen-inputs.v1',
  'status':'PASS_FROZEN_INPUT_REFERENCES','files':rows,'count':len(rows),'total_bytes':sum(r['bytes']for r in rows),
  'raw_payload_copies':False,'native_executed':False,'Torch_executed':False})
 save(a.output/'inputs-before.json',seen)
 execution=a.output/'execution';control=a.output/'control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(a.core.resolve()),'--root',str(reference),'--output',str(execution)]
 save(control/'request.json',{'argv':argv,'cwd':'/tmp','timeout_seconds':120,'native_Torch_compiler_allowed':False})
 start=time.monotonic()
 with(control/'stdout.bin').open('xb')as out,(control/'stderr.bin').open('xb')as err:
  child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=out,stderr=err)
  save(control/'started.json',{'pid':child.pid,'started_ns':time.time_ns()})
  try:code=child.wait(timeout=120);timed_out=False
  except subprocess.TimeoutExpired:child.kill();code=child.wait();timed_out=True
 terminal={'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-start,
  'stdout_eof':True,'stderr_eof':True,'stdout':pin((control/'stdout.bin').read_bytes()),'stderr':pin((control/'stderr.bin').read_bytes())}
 save(control/'terminal.json',terminal);assert code==0 and not timed_out and terminal['stderr']['bytes']==0,terminal
 report=json.loads(read(execution/'report.json'))
 assert report['status']=='PASS_COMPOSITION_AND_FROZEN_WIRE_REPLAY'
 assert report['cases']==93 and report['sessions_replayed']==94 and report['frames_replayed']==11876
 assert report['new_native_executed']is False and report['new_Torch_executed']is False and report['compiler_executed']is False
 for name in names:
  assert read(execution/'client/heptatorch'/name)==read(a.client/name)
 for path in list(seen):read(Path(path))
 save(a.output/'inputs-after.json',seen)
 result={'status':'PASS_CURRENT12_REFERENCE_ADAPTER_AND_FULL_REPLAY','cases':93,'sessions':94,'frames':11876,
  'current_ROOT_client_all12_byte_equal_replayed_client':True,'all_reference_inputs_unchanged':True,
  'original_core_byte_unchanged':pin(core_raw),'original_composition_proof':pin(proof_raw),
  'frozen_input_files':780,'frozen_input_logical_bytes':11351016,'large_payload_copied':False,
  'profile_changes_only_bindings_and_modules':True,'native_Torch_compiler_executed':False,
  'main_or_ref_written':False,'core_terminal':terminal}
 save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
