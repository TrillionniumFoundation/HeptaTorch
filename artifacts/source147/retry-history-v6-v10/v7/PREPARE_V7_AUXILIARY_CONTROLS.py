import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
V6=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6/working')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(old,changes,name):
 raw=old;edits=[]
 for a,b in changes:
  a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));at=raw.index(a);new=raw[:at]+b+raw[at+len(a):]
  edits.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
 ast.parse(raw);back=raw
 for e in reversed(edits):
  a,b=e['before'].encode(),e['after'].encode();i=e['offset'];assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
 assert back==old
 (ROOT/(name+'.whole_inverse.json')).write_bytes(enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True)))
 (ROOT/name).write_bytes(raw);return raw
def main():
 old=(V6/'RELEASE_TERMINATED_V5_UNIT.py').read_bytes()
 if not old:raise AssertionError('original release controller missing')
 native=json.loads((ROOT/'unit-release/H_SERVICE_BEFORE.raw.json').read_bytes());svc=native['services'][0]
 assert svc['resolution']=='unique'and svc['resolution_complete']and svc['scope']=='user'
 p=svc['properties'];assert p['InvocationID']=='216d1fd95e0b4481b1e1bdfd8059463b'and p['MainPID']=='0'and p['ActiveState']==p['SubState']=='failed'and p['ExecMainStatus']=='1'
 changes=[('r56-current110-source147-controls-v5','r56-current110-source147-controls-v6')]
 # The original description contains two distinct v5 actual paths.
 changes += [('r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/REQUEST.json','r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/REQUEST.json'),('r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json','r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json'),('491a7cc449e547759757ff9efe683b92','216d1fd95e0b4481b1e1bdfd8059463b'),('exact_dead_original_v5_unit_verified','exact_dead_original_v6_unit_verified'),('PASS_EXACT_TERMINATED_V5_UNIT_NAME_RELEASED','PASS_EXACT_TERMINATED_V6_UNIT_NAME_RELEASED')]
 release=derive(old,changes,'RELEASE_TERMINATED_V6_UNIT.py')
 original=json.loads((V6/'unit-release/LAUNCH.json').read_bytes());launch=dict(original)
 launch['args']=['-I','-S','-B','-c',release.decode()];launch['idempotency_key']='heptatorch-r56-source147-release-exact-terminated-v6-unit'
 (ROOT/'unit-release/LAUNCH.json').write_bytes(enc(launch))
 old=(V6/'VERIFY_COMPLETE_BINDING.v6.py').read_bytes();s=old.decode();tree=ast.parse(s)
 values=dict(STAGE=H+'/r56-current110-source147-controls-v7',EXPECTED_MANIFEST=pin((ROOT.parent/'derived-values/stage/CONTROL_MANIFEST.json').read_bytes()),AUDIT=H+'/r56-current110-source147-binding-preflight-v7')
 changes=[]
 for name,value in values.items():
  n=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));changes.append((ast.get_source_segment(s,n),name+'='+repr(value)))
 changes.append(('heptatorch.complete-original-source-prelaunch-binding.v6','heptatorch.complete-original-source-prelaunch-binding.v7'))
 binding=derive(old,changes,'VERIFY_COMPLETE_BINDING.v7.py')
 q=json.loads((V6/'prepared/BINDING_LAUNCH.json').read_bytes());q['args']=['-I','-S','-B',H+'/r56-current110-source147-VERIFY_COMPLETE_BINDING.v7.py'];q['idempotency_key']='heptatorch-r56-current110-source147-entire-original-binding-v7'
 (ROOT/'prepared/BINDING_LAUNCH.json').write_bytes(enc(q))
 rows=[]
 for name in ['prepared/MATERIALIZE_SOURCE147.v7.py','prepared/MATERIALIZATION_REQUEST.v7.json','prepared/MATERIALIZATION_LAUNCH.json','prepared/SOURCE_EXECUTION_ARGS.json','VERIFY_COMPLETE_BINDING.v7.py','prepared/BINDING_LAUNCH.json','RELEASE_TERMINATED_V6_UNIT.py','unit-release/LAUNCH.json','PREPARE_V7_INPUTS.py','PREPARE_V7_AUXILIARY_CONTROLS.py','TEST_QUERY_CONTEXT_LIFETIME.py','QUERY_CONTEXT_LIFETIME_CHECKS.json','ACTUAL_LOCAL_CHECKS_ORIGINAL26.json']:
  p=ROOT/name;b=p.read_bytes();rows.append(dict(name=name,path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),receipt_root=str(ROOT/'git-receipts')))
 (ROOT/'CRITICAL_BLOBS.local.json').write_bytes(enc(rows));print(json.dumps(dict(critical=len(rows),binding=pin(binding),release=pin(release),fixed_unit=svc['name']),sort_keys=True))
if __name__=='__main__':main()
