"""Bind the original finite RReLU cohort to the independently built graph candidate."""
import argparse,ast,hashlib,json
from pathlib import Path
OLD='e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'
NEW='78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b'
IMAGE='efe6fb316f30b4132641abee6b60876f7b40f5ecc07b77b8271aea398ad33299'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def bound(p):return dict(path=str(p),content=pin(p.read_bytes()))
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--image-binding',type=Path,required=True);a=ap.parse_args();d=Path(__file__).resolve().parent
 qr=(d/'NATIVE_REQUEST.v1.json').read_bytes();q=json.loads(qr);old=Path(q['worker']['path']).read_bytes();assert pin(old)==q['worker']['content']
 text=old.decode();assert text.count(OLD)==1;new=text.replace(OLD,NEW);assert new.count(NEW)==1 and new.replace(NEW,OLD)==text;ast.parse(new)
 br=a.image_binding.read_bytes();b=json.loads(br)
 assert b['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
 assert b['runtime']['content']['sha256']==NEW and b['runtime']['content']['bytes']==16108734
 assert b['image']['content']['sha256']==IMAGE and b['image']['content']['bytes']==16666624
 assert b['source_units']==64 and b['completed_native_processes']==65
 assert b['objects_reused'] is False and b['native_application_execution_inherited'] is False
 assert pin(Path(b['image']['path']).read_bytes())==b['image']['content']
 worker=d/'CHECK_RRELU.v2.py';put(worker,new.encode());out=d/'actual-native18-v2/result';n=dict(q)
 n.update(worker=bound(worker),image_binding=bound(a.image_binding),image={k:b['image'][k]for k in('path','content')},client=str(d/'candidate-v2/client'),client_manifest=bound(d/'candidate-v2/CLIENT15_MANIFEST.json'),output=str(out),worker_report_path=str(out/'REPORT.json'))
 n['control_inputs']=[bound(worker)if x['path']==q['worker']['path']else x for x in q['control_inputs']]
 for k in('plan','reference','limits','cohort','expected_worker_status'):assert n[k]==q[k]
 relation=dict(schema='heptatorch.rrelu.native-v2-worker-relation.v1',status='PASS_SOURCE_ONLY_EXACT_IDENTITY_REBIND',parent=q['worker'],candidate=bound(worker),old_source=OLD,new_source=NEW,whole_inverse_equal=True,all_observation_and_comparison_bodies_unchanged=True,original_plan_reference_and_bounds_unchanged=True,original_request=pin(qr),new_binding=bound(a.image_binding),native_execution_started=False,original_executions_repeated=False)
 put(d/'NATIVE_WORKER_V2_RELATION.json',enc(relation));path=d/'NATIVE_REQUEST.v2.json';put(path,enc(n))
 assert(d/'NATIVE_REQUEST.v1.json').read_bytes()==qr and Path(q['worker']['path']).read_bytes()==old and a.image_binding.read_bytes()==br
 print(json.dumps(dict(status=relation['status'],request=bound(path))))
if __name__=='__main__':main()
