import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OLD=BASE/'scope_saved219_v1/cold-source-v1/build.py'
READER_OLD=OLD.with_name('artifacts38.py')
OUT=HERE/'cold-source-v3'
DEST=Path('/tmp/heptatorch_scope_original220_cold_v1')
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def emit(p,b):
 with p.open('xb')as f:f.write(b)
def transform(before,steps):
 after=before;edits=[]
 for a,b in steps:
  count=after.count(a);assert count>0,a
  after=after.replace(a,b);edits.append(dict(before=a,after=b,count=count))
 rev=after
 for row in reversed(edits):
  assert rev.count(row['after'])==row['count'],row
  rev=rev.replace(row['after'],row['before'])
 assert rev==before
 ast.parse(after)
 return after,edits
def main():
 assert not OUT.exists();OUT.mkdir();DEST.mkdir(exist_ok=True)
 reader0=READER_OLD.read_text()
 reader_steps=[('FUNCTIONS = 2090','FUNCTIONS = 2115'),('PREFIX = "typed_saved2090_v1"','PREFIX = "typed_saved_original2115_v1"'),
  ('== 39','== 40'),('processes=39','processes=40'),('range(36)','range(37)'),
  ('== 38','== 39'),('38, 4, 0','39, 4, 0'),('units=38','units=39'),('core_units=36','core_units=37'),
  ('== 120','== 123'),('artifacts=120','artifacts=123'),('all120','all123'),
  ('38-unit','39-unit'),('all38','all39'),('_38_units','_39_units'),('declared38unit','declared39unit')]
 reader,reader_edits=transform(reader0,reader_steps);emit(OUT/'artifacts39.py',reader.encode())
 before=OLD.read_text();after=before;edits=[]
 def edit(a,b,count=1):
  nonlocal after
  assert after.count(a)==count,(a,after.count(a),count)
  after=after.replace(a,b);edits.append(dict(before=a,after=b,count=count))
 parent=BASE/'scope_saved219_v1/generated/aggregate.hepta';candidate=HERE/'generated-v2/aggregate.hepta';inverse=HERE/'generated-v2/whole-inverse.json'
 inv=json.loads(inverse.read_text());changed=[r['name']for r in inv['replaced']];added=[r['name']for r in inv['added']]
 bindings=dict(OUTPUT=str(DEST/'own-cold-v1'),PROFILE='typed_saved_original2115_v1',PARENT_SOURCE=str(parent),PARENT_PIN=pin(parent.read_bytes()),CANDIDATE_SOURCE=str(candidate),CANDIDATE_PIN=pin(candidate.read_bytes()),SOURCE_INVERSE=str(inverse),SOURCE_INVERSE_PIN=pin(inverse.read_bytes()),ARTIFACT_READER=str(OUT/'artifacts39.py'),ARTIFACT_READER_PIN=pin(reader.encode()))
 tree=ast.parse(before)
 for name,value in bindings.items():
  n=next(n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
  edit(ast.get_source_segment(before,n),name+' = '+repr(value))
 for a,b in [('== 2090','== 2115'),('functions=2090','functions=2115'),('artifacts.bind(native, 2090,','artifacts.bind(native, 2115,'),
  ('len(old) == 2077','len(old) == 2090'),("len(report['processes']) == 39","len(report['processes']) == 40"),('tool_processes=39','tool_processes=40'),
  ('== 38','== 39'),('objects=38','objects=39'),('range(36)','range(37)'),('== 44','== 45'),
  ('== 120','== 123'),('artifacts=120','artifacts=123'),('all120','all123'),('complete120','complete123'),
  ('all38','all39'),('and38','and39'),('38 units','39 units'),('39 actual','40 actual'),('38-unit','39-unit'),('44-input','45-input'),
  ('frozen2077','frozen2090'),('own2090','own2115'),('OWN2090','OWN2115'),('typed-saved2090.local','typed-saved-original2115.local'),
  ('DRAFT_TYPED_SAVED_FIXED_DOMAIN_UNQUALIFIED','DRAFT_ORIGINAL_NOAD_ROOT_SAVED_UNQUALIFIED'),('all2075 unchanged','all2083 unchanged'),('unchanged_bodies=2075','unchanged_bodies=2083')]:
  if a in after:edit(a,b,after.count(a))
 old_added=repr(['typed_saved219_hold','typed_saved219_snapshot','typed_saved219_audit_hold','typed_saved219_admit','typed_saved219_copy_axes','typed_saved219_create','typed_saved219_checked','typed_saved219_bind','typed_saved219_make_descriptor','typed_saved219_unpack','typed_saved219_emit_response','typed_saved219_command','typed_saved219_previous_command'])
 edit(old_added,repr(added));edit("['so_audit_records', 'command']",repr(changed),2)
 edit("{'so_audit_records', 'command'}",'{' + ', '.join(repr(n) for n in sorted(changed)) + '}')
 edit("'only audit dispatch plus new wire delegation and thirteen full Saved helpers'","'seven exact old-function changes and twenty-five original-Tensor Saved helpers'")
 reverse=after
 for row in reversed(edits):
  assert reverse.count(row['after'])==row['count'],row
  reverse=reverse.replace(row['after'],row['before'])
 assert reverse==before
 oldtree,newtree=ast.parse(before),ast.parse(after)
 oldf={n.name:ast.get_source_segment(before,n)for n in oldtree.body if isinstance(n,ast.FunctionDef)}
 newf={n.name:ast.get_source_segment(after,n)for n in newtree.body if isinstance(n,ast.FunctionDef)}
 assert oldf.keys()==newf.keys();unchanged=[n for n in oldf if oldf[n]==newf[n]]
 assert set(oldf)-set(unchanged)=={'main','validate_new_build'}
 emit(OUT/'build.py',after.encode())
 proof=dict(schema='heptatorch.original-saved220.own-cold-derivation.v1',before=before,after=after,edits=edits,whole_inverse=True,unchanged_helpers=unchanged,reader=dict(before=reader0,after=reader,edits=reader_edits),original=pin(before.encode()),current=pin(after.encode()),fixed_process_and_backend_limits_unchanged=True,expected_objects=39,expected_tool_processes=40,expected_artifacts=123,actual_native=None)
 emit(OUT/'whole-inverse.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(dict(build=pin(after.encode()),reader=pin(reader.encode()),edits=len(edits),unchanged_helpers=unchanged),sort_keys=True))
if __name__=='__main__':main()
