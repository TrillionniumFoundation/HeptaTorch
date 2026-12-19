#!/usr/bin/env python3
"""Exercise the unchanged public observers on the newly combined native image.
This is a separate component run. It grants none of the original cold-custody,
Owner14, Storage serialization, original35 or full PyTorch acceptance gates.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=10952002,sha256='59a98317a91e5d020c42843dd7e295a6bf775a7db41bbfcd0d773d6e8bb2923a')
NATIVE=dict(bytes=12734464,sha256='998fe0299ee6c817db12fac8ea9a889f733ca380345fd4b7717a74f5096a7a15')
REFERENCE=dict(bytes=55986,sha256='e06dba0966958673a163285b3bdef1d7cbadc418c2cb201b1836609cc46f5292')

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('binary','source','reference','basis','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();basis=a.basis.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
 lock=json.loads((basis/'basis-lock.json').read_text());initial={}
 for row in lock:
  path=basis/row['name'];raw=path.read_bytes()
  assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};initial[path]=pin(raw)
 for path,identity in ((a.binary,NATIVE),(a.source,SOURCE),(a.reference,REFERENCE)):
  raw=path.read_bytes();assert pin(raw)==identity;initial[path.resolve()]=identity
 initial[Path(__file__).resolve()]=pin(Path(__file__).read_bytes())
 sys.path.insert(0,str(basis));import common
 common.NATIVE=NATIVE['sha256'];common.NATIVE_BYTES=NATIVE['bytes']
 import engine
 from transport import Live,Replay
 reference=json.loads(a.reference.read_text())
 assert reference['cases']==16 and reference['snapshots']==56 and reference['inputs_unchanged']
 specs=[row['spec'] for row in reference['rows']];plans,rows=engine.population(specs,reference)
 inputs=common.Inputs();deadline=time.monotonic()+1200;results=[]
 for index,(plan,row) in enumerate(zip(plans,rows,strict=True)):
  directory=out/('case-%03d'%index);session=None;observer=None
  result=dict(index=index,kind=plan['kind'],status='FAIL')
  try:
   session=Live(a.binary.resolve(),directory,inputs,deadline);observer=engine.Observer(session)
   result['observation']=observer.case(row,plan);result['status']='PASS'
  except BaseException:result['error']=traceback.format_exc()
  finally:
   if session:
    try:result['process']=session.finish()
    except BaseException:result.update(status='FAIL',finish_error=traceback.format_exc())
   result['checks']=observer.checks if observer else 0;result['frames']=session.frames if session else 0
  common.save(directory/'result.json',result);results.append(result)
  if result['status']=='PASS':
   replay=Replay(directory,inputs);replayed=engine.Observer(replay).case(row,plan);replay.finish()
   assert replayed==result['observation']
  if index%20==0 or result['status']=='FAIL':print(json.dumps(dict(index=index,kind=plan['kind'],status=result['status'],frames=result['frames'],error=result.get('error'))),flush=True)
 unchanged=all(pin(p.read_bytes())==value for p,value in initial.items());inputs.recheck()
 report=dict(schema='heptatorch.combined-public-inspection-component.v1',status='PASS' if unchanged and all(r['status']=='PASS' for r in results) else 'FAIL',
  source=SOURCE,native=NATIVE,reference=REFERENCE,cases=len(results),abi_passed=sum(r['kind']=='abi' and r['status']=='PASS' for r in results),
  leaf_graphs_passed=sum(r['kind']=='leaf' and r['status']=='PASS' for r in results),frames=sum(r['frames'] for r in results),checks=sum(r['checks'] for r in results),
  rows=results,all_inputs_unchanged=unchanged,inputs={str(p):v for p,v in initial.items()},public_stdio_only=True,process_memory_accessed=False,
  original_cold_custody_admission_run=False,original14_qualified=False,original35_qualified=False,storage_serialization_qualified=False,full_pytorch_rewrite_complete=False)
 common.save(out/'report.json',report)
 print(json.dumps({k:report[k] for k in ('status','cases','abi_passed','leaf_graphs_passed','frames','checks')}),flush=True)
 return int(report['status']=='FAIL')
if __name__=='__main__':raise SystemExit(main())
