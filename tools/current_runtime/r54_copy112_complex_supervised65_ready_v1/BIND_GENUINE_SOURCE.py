"""Bind the six whole source records read by Root, without running cold65."""
import difflib,hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 F=runpy.run_path(str(W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'))
 assets={n:(W/'factory-inputs'/n).read_bytes()for n in F['INPUT_PINS']}
 names=dict(report='REPORT.json',handoff='HANDOFF.json',source_index='SOURCE_INDEX.json',start='H_SOURCE_START.raw.json',status='H_SOURCE_STATUS.raw.json',streams='H_SOURCE_STREAMS.raw.json')
 actual={k:(W/'actual-source'/n).read_bytes()for k,n in names.items()}
 custody=json.loads((W/'ACTUAL_SOURCE_GIT_READBACK.json').read_bytes())
 for r in custody:
  b=(W/'actual-source'/r['name']).read_bytes()
  assert pin(b)=={k:r[k]for k in('bytes','sha256')}
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_sha']
 assert len(custody)==6
 files,c=F['derive'](assets,actual)
 assert len(files)==26 and c['actual_source_job']=='1a2c8960259-49c7-2721d'
 assert c['actual_cold']is c['actual_native']is c['qualification']is None
 assert c['original65_resources']==dict(timeout_seconds=600,memory_max_bytes=4294967296)
 assert c['original14_limits']['image_bytes']==16777216
 out=W/'ready';out.mkdir(exist_ok=True)
 for n,b in files.items():
  p=out/n
  if p.exists():assert p.read_bytes()==b
  else:
   with p.open('xb')as f:f.write(b)
  assert p.read_bytes()==b
 unbound={p.name:p.read_bytes()for p in (W/'unbound').iterdir()if p.is_file()}
 inverses={}
 for a,b in [('REQUEST.unbound.json','REQUEST.ready.json'),('LAUNCH.unbound.json','LAUNCH.ready.json')]:
  inverses[b]=F['object_inverse'](unbound[a],files[b])
 for n in ['COMPLEX_COPY_SOURCE_BINDING.py','SUPERVISED_ORIGINAL65.py']:
  old,new=unbound[n],files[n]
  aa_lines,bb_lines=old.splitlines(keepends=True),new.splitlines(keepends=True)
  changes=[(i,j,k,l)for tag,i,j,k,l in difflib.SequenceMatcher(a=aa_lines,b=bb_lines,autojunk=False).get_opcodes()if tag!='equal']
  assert len(changes)==1
  i,j,k,l=changes[0];aa=b''.join(aa_lines[i:j]);bb=b''.join(bb_lines[k:l])
  derived,iv=F['whole_edits'](old,[('only genuine source execution binding',aa,bb)])
  assert derived==new;inverses[n]=iv
 original=assets['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py']
 cumulative=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
 F['verify_cumulative'](original,files['SUPERVISED_ORIGINAL65.py'],cumulative)
 assert len(cumulative['edits'])==71
 relation=dict(schema='r54.complex-copy.genuine-source-binding.local.v1',status='PASS_GENUINE_SIX_SOURCE_RECORDS_BOUND_NO_COLD_EXECUTION',actual_source_custody=custody,actual_source_execution=c['actual_source_execution'],complete_outputs={n:pin(b)for n,b in sorted(files.items())},unbound_to_ready_complete_inverses=inverses,parent61_controller_edits_preserved=True,cumulative71_controller_edits_replayed=True,original3_compute_blocks=cumulative['preserved_blocks'],original14_limits=c['original14_limits'],original65_resources=c['original65_resources'],capacity_diagnosis_pending_on_parent6bac=True,new_cold=None,new_native=None,H_operations=0)
 (W/'GENUINE_SOURCE_BINDING_CHECK.json').write_bytes(enc(relation))
 print(json.dumps(dict(status=relation['status'],job=c['actual_source_job'],outputs=len(files),bytes=sum(map(len,files.values())),controller=pin(files['SUPERVISED_ORIGINAL65.py']),source_binding=pin(files['COMPLEX_COPY_SOURCE_BINDING.py'])),sort_keys=True))
if __name__=='__main__':main()
