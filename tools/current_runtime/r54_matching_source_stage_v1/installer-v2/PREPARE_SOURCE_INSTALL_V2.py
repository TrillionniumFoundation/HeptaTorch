"""Repair only two Path argument boundaries in the exact frozen SOURCE26 installer."""
import ast,copy,hashlib,json,os,zlib,base64
from pathlib import Path
HERE=Path(__file__).parent;OUT=HERE/'install-v2'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=OUT/n
 if p.exists():need(p.read_bytes()==b,'same immutable v2 output')
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'entire v2 readback');return dict(path=str(p),**pin(b))
def main():
 OUT.mkdir(exist_ok=True);before=(HERE/'MATERIALIZE_SOURCE_STAGE.v1.py').read_bytes();need(pin(before)==dict(bytes=56067,sha256='db343ba805dd01a14f10d62054d6fe9315cc25bb4d5061d98c70ad4d0cb67f64'),'frozen original failed installer')
 value=before;edits=[]
 for a,b in [('inventories={root:closed_tree(root,names)for root,names in q[\'closed_directories\'].items()}','inventories={root:closed_tree(Path(root),names)for root,names in q[\'closed_directories\'].items()}'),('need(all(closed_tree(root,names)==inventories[root]for root,names in q[\'closed_directories\'].items()),','need(all(closed_tree(Path(root),names)==inventories[root]for root,names in q[\'closed_directories\'].items()),')]:
  a,b=a.encode(),b.encode();need(value.count(a)==1,'one exact directory boundary');at=value.index(a);after=value[:at]+b+value[at+len(a):];edits.append(dict(offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(value),output=pin(after)));value=after
 after=value
 for e in reversed(edits):
  at=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();need(pin(value)==e['output']and value[at:at+len(b)]==b,'complete directory-fix reverse');value=value[:at]+a+value[at+len(b):];need(pin(value)==e['input'],'entire predecessor hash')
 need(value==before,'whole frozen failed predecessor restored');ast.parse(after);compile(after,'<SOURCE26-installer-v2>','exec')
 def defs(raw):return{n.name:b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 a,b=defs(before),defs(after);need(set(a)==set(b)and all(a[k]==b[k]for k in a if k!='install_main'),'all complete helpers/derivation/inverse algorithms unchanged')
 direct=dict(schema='r54.matching-inspection.source26-directory-boundary-whole-source-inverse.v2',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,closed_tree_whole_function_unchanged=True,all_other_whole_definitions_unchanged=True,whole_original_failure_retained=True)
 base=json.loads((HERE/'SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json').read_bytes());base['after']=dict(**pin(after),whole_utf8=after.decode());base['edits']+=edits;base['schema']='r54.matching-inspection.source-installer-additive-whole-source-inverse.v2'
 oldlaunch=(HERE/'SOURCE_INSTALL_EXECUTION_ARGS.json').read_bytes();j=json.loads(oldlaunch);j['args'][-1]=after.decode();j['idempotency_key']='r54-matching-inspection-source-stage-materialize-v2';launch=enc(j)
 need(j['stdin'].encode()==(HERE/'SOURCE_INSTALL_PACKET.json').read_bytes(),'full original1014733 stdin remains identical')
 need({k:v for k,v in j.items()if k not in('args','idempotency_key')}=={k:v for k,v in json.loads(oldlaunch).items()if k not in('args','idempotency_key')},'all original launch resource/stdin/environment fields unchanged')
 inverse=enc(dict(schema='r54.matching-inspection.source26-launch-whole-inverse.v2',before=dict(**pin(oldlaunch),whole_utf8=oldlaunch.decode()),after=dict(**pin(launch),whole_utf8=launch.decode()),changed_fields=['args','idempotency_key'],stdin_byte_identical=True,all_resource_fields_identical=True))
 files={n:put(n,raw)for n,raw in [('MATERIALIZE_SOURCE_STAGE.v2.py',after),('DIRECT_V1_V2_WHOLE_SOURCE_INVERSE.json',enc(direct)),('CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json',enc(base)),('SOURCE_INSTALL_EXECUTION_ARGS.v2.json',launch),('LAUNCH_V1_V2_WHOLE_INVERSE.zlib_base64.json',enc(dict(schema='whole-bytes.zlib-base64.v1',decoded=pin(inverse),compressed=pin(zlib.compress(inverse,9)),data_base64=base64.b64encode(zlib.compress(inverse,9)).decode())))]}
 print(json.dumps(dict(files=files,direct_edits=2,cumulative_edits=len(base['edits']),original_failed_job='1a2c614f554-49c7-1f680',H_executed=False),sort_keys=True))
if __name__=='__main__':main()
