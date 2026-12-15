import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OLD=BASE/'scope_audit_218_v300/add-layout2077-v1/cold-source-v3/build.py'
READER_OLD=BASE/'scope_audit_218_v300/add-layout2077-v1/cold-source-v1/artifacts38.py'
OUT=HERE/'cold-source-v1'
DEST=Path('/tmp/heptatorch_scope_saved219_v1')
ADDED=['typed_saved219_hold','typed_saved219_snapshot','typed_saved219_audit_hold','typed_saved219_admit','typed_saved219_copy_axes','typed_saved219_create','typed_saved219_checked','typed_saved219_bind','typed_saved219_make_descriptor','typed_saved219_unpack','typed_saved219_emit_response','typed_saved219_command','typed_saved219_previous_command']
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def emit(p,b):
 with p.open('xb')as f:f.write(b)
def main():
 assert not OUT.exists();OUT.mkdir();DEST.mkdir(exist_ok=True)
 before=OLD.read_text();after=before;edits=[]
 def edit(a,b,count=1):
  nonlocal after
  assert after.count(a)==count,(a,after.count(a),count)
  after=after.replace(a,b);edits.append(dict(before=a,after=b,count=count))
 r0=READER_OLD.read_text();r1=r0;re=[]
 for a,b in [('FUNCTIONS = 2075','FUNCTIONS = 2090'),('PREFIX = "typed_chain2077_add_layout_v1"','PREFIX = "typed_saved2090_v1"')]:
  assert r1.count(a)==1;r1=r1.replace(a,b);re.append(dict(before=a,after=b,count=1))
 inv=r1
 for row in reversed(re):
  assert inv.count(row['after'])==1;inv=inv.replace(row['after'],row['before'])
 assert inv==r0
 emit(OUT/'artifacts38.py',r1.encode())
 parent=BASE/'scope_audit_218_v300/add-layout2077-v1/generated/aggregate.hepta'
 candidate=HERE/'generated/aggregate.hepta';inverse=HERE/'generated/whole-inverse.json'
 bindings=dict(OUTPUT=str(DEST/'own-cold-v1'),PROFILE='typed_saved2090_v1',PARENT_SOURCE=str(parent),PARENT_PIN=pin(parent.read_bytes()),CANDIDATE_SOURCE=str(candidate),CANDIDATE_PIN=pin(candidate.read_bytes()),SOURCE_INVERSE=str(inverse),SOURCE_INVERSE_PIN=pin(inverse.read_bytes()),ARTIFACT_READER=str(OUT/'artifacts38.py'),ARTIFACT_READER_PIN=pin(r1.encode()))
 tree=ast.parse(before)
 for name,value in bindings.items():
  node=next(n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
  edit(ast.get_source_segment(before,node),name+' = '+repr(value))
 edit("report['complete_core_bodies_matched'] == 2077","report['complete_core_bodies_matched'] == 2090")
 edit('functions=2077, blocks=', 'functions=2090, blocks=',2)
 edit('artifacts.bind(native, 2077, PROFILE, repository)','artifacts.bind(native, 2090, PROFILE, repository)',2)
 edit("binding['functions'] == 2077", "binding['functions'] == 2090")
 edit('len(old) == 2075 and len(new) == 2077','len(old) == 2077 and len(new) == 2090')
 edit("'complete preserved2075 V2 and own2077 Add-layout formal parser'","'complete frozen2077 and own2090 typed Saved formal parser'")
 edit("[r['name'] for r in inverse['replaced']] == ['tad218_create_add']\n             and [r['name'] for r in inverse['added']] == ['tad218_add_layout_compare', 'tad218_add_output']", "[r['name'] for r in inverse['replaced']] == ['so_audit_records', 'command']\n             and [r['name'] for r in inverse['added']] == "+repr(ADDED))
 edit("'one allocation-call replacement and two output-layout helpers'","'only audit dispatch plus new wire delegation and thirteen full Saved helpers'")
 edit("if n != 'tad218_create_add'","if n not in {'so_audit_records', 'command'}")
 edit("'whole byte inverse, old order and all2074 unchanged bodies'","'whole byte inverse, old order and all2075 unchanged bodies'")
 edit("changed=['tad218_create_add']","changed=['so_audit_records', 'command']")
 edit('unchanged_bodies=2074','unchanged_bodies=2075')
 edit("report['partition_report']['functions'] == 2077", "report['partition_report']['functions'] == 2090")
 edit("schema='heptatorch.typed-chain2077.add-layout.local-cold.v1'","schema='heptatorch.typed-saved2090.local-cold.v1'")
 edit("policy='DRAFT_PENDING_OWN44_42_AND_FULL17'","policy='DRAFT_TYPED_SAVED_FIXED_DOMAIN_UNQUALIFIED'")
 edit("status='PASS_OWN2077_LOCAL_COLD_ONLY'","status='PASS_OWN2090_LOCAL_COLD_ONLY'")
 edit("status='FAIL_OWN2077_LOCAL_COLD'","status='FAIL_OWN2090_LOCAL_COLD'")
 edit('"""Own2077 Add-layout local cold;','"""Own2090 typed Saved local cold;')
 edit("'fresh own2077 Add-layout output; no retry'","'fresh own2090 typed Saved output; no retry'")
 edit("'actual original partition yields own2077 and38 full new units'","'actual original partition yields own2090 and38 full new units'")
 rev=after
 for row in reversed(edits):
  assert rev.count(row['after'])==row['count'],row
  rev=rev.replace(row['after'],row['before'])
 assert rev==before
 oldtree,newtree=ast.parse(before),ast.parse(after)
 oldf={n.name:ast.get_source_segment(before,n)for n in oldtree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 newf={n.name:ast.get_source_segment(after,n)for n in newtree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 assert oldf.keys()==newf.keys()
 unchanged=[n for n in oldf if oldf[n]==newf[n]]
 assert set(oldf)-set(unchanged)=={'main','validate_new_build'}
 ast.parse(r1)
 emit(OUT/'build.py',after.encode())
 proof=dict(schema='heptatorch.typed-saved219.own-cold-source-derivation.v1',
  before=before,after=after,edits=edits,whole_inverse=True,unchanged_helpers=unchanged,
  reader=dict(before=r0,after=r1,edits=re,original=pin(r0.encode()),current=pin(r1.encode()),
              ancestor2077_wrong_FUNCTIONS_literal_preserved=True),
  original=pin(before.encode()),current=pin(after.encode()),
  fixed_process_and_backend_limits_unchanged=True,
  actual_native=None,runtime_qualified=False)
 emit(OUT/'whole-inverse.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(dict(build=pin(after.encode()),reader=pin(r1.encode()),full_edits=len(edits),unchanged_helpers=unchanged),sort_keys=True))
if __name__=='__main__':main()

