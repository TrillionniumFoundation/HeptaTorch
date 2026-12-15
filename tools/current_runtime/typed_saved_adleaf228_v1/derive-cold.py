import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path('/workspace/scratch/96be4b2d4f31/scope_savedoriginal220_v1')
OUT=HERE/'cold-source-v1'
RUN=HERE/'own-execution-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def write(p,b):
 with p.open('xb')as f:f.write(b)
def derive(before,steps):
 after=before;edits=[]
 for a,b in steps:
  count=after.count(a);assert count>0 and a!=b,a
  after=after.replace(a,b);edits.append(dict(before=a,after=b,count=count))
 reverse=after
 for row in reversed(edits):
  assert reverse.count(row['after'])==row['count'],row
  reverse=reverse.replace(row['after'],row['before'])
 assert reverse==before;ast.parse(after)
 return after,edits
def main():
 assert not OUT.exists()and not RUN.exists();OUT.mkdir();RUN.mkdir()
 reader0=(PARENT/'cold-source-v3/artifacts39.py').read_text()
 reader,re=derive(reader0,[('FUNCTIONS = 2115','FUNCTIONS = 2136'),('PREFIX = "typed_saved_original2115_v1"','PREFIX = "typed_saved_adleaf2136_v1"')]);write(OUT/'artifacts39.py',reader.encode())
 before=(PARENT/'cold-source-v3/build.py').read_text()
 parent=PARENT/'generated-v2/aggregate.hepta';candidate=HERE/'generated-v1/aggregate.hepta';inverse=HERE/'generated-v1/whole-inverse.json'
 inv=json.loads(inverse.read_bytes());old_inv=json.loads((PARENT/'generated-v2/whole-inverse.json').read_bytes())
 changes=[r['name']for r in inv['replaced']];added=[r['name']for r in inv['added']];old_changes=[r['name']for r in old_inv['replaced']];old_added=[r['name']for r in old_inv['added']]
 tree=ast.parse(before);assign={n.targets[0].id:n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)}
 values=dict(OUTPUT=str(RUN/'own-cold-v1'),PROFILE='typed_saved_adleaf2136_v1',PARENT_SOURCE=str(parent),PARENT_PIN=pin(parent.read_bytes()),CANDIDATE_SOURCE=str(candidate),CANDIDATE_PIN=pin(candidate.read_bytes()),SOURCE_INVERSE=str(inverse),SOURCE_INVERSE_PIN=pin(inverse.read_bytes()),ARTIFACT_READER=str(OUT/'artifacts39.py'),ARTIFACT_READER_PIN=pin(reader.encode()))
 steps=[(ast.get_source_segment(before,assign[n]),n+' = '+repr(v))for n,v in values.items()]
 steps += [('== 2115','== 2136'),('functions=2115','functions=2136'),('artifacts.bind(native, 2115,','artifacts.bind(native, 2136,'),('len(old) == 2090','len(old) == 2115'),(repr(old_changes),repr(changes)),(repr(old_added),repr(added)),('{'+', '.join(repr(n)for n in sorted(old_changes))+'}','{'+', '.join(repr(n)for n in sorted(changes))+'}'),('all2083 unchanged','all2111 unchanged'),('unchanged_bodies=2083','unchanged_bodies=2111'),('frozen2090','frozen2115'),('own2115','own2136'),('OWN2115','OWN2136'),('typed-saved-original2115.local','typed-saved-adleaf2136.local'),('DRAFT_ORIGINAL_NOAD_ROOT_SAVED_UNQUALIFIED','DRAFT_ORIGINAL_F32_AD_LEAF_SAVED_UNQUALIFIED'),('seven exact old-function changes and twenty-five original-Tensor Saved helpers','four exact delegated audit/entry changes and twenty-one AD-leaf Saved helpers')]
 after,edits=derive(before,steps);newtree=ast.parse(after)
 oldf={n.name:ast.get_source_segment(before,n)for n in tree.body if isinstance(n,ast.FunctionDef)};newf={n.name:ast.get_source_segment(after,n)for n in newtree.body if isinstance(n,ast.FunctionDef)}
 assert oldf.keys()==newf.keys();changed=[n for n in oldf if oldf[n]!=newf[n]];assert changed==['validate_new_build','main']
 for name in ['PROCESS_LIMITS','BACKEND_LIMITS','TOOL_PINS','FIXED','FIXED_INPUT_NAMES']:
  n=next(n for n in newtree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
  assert ast.get_source_segment(before,assign[name])==ast.get_source_segment(after,n)
 write(OUT/'build.py',after.encode())
 runner0=(PARENT/'run-cold-supervised.py').read_text()
 runner,rs=derive(runner0,[("OUT=Path('/tmp/heptatorch_scope_original220_cold_v1')","OUT=ROOT/'own-execution-v1'"),("REPO=ROOT.parent/'root_cold2073/extracted/workspace'","REPO=Path('/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace')"),('cold-source-v3','cold-source-v1'),('heptatorch.original-saved220.own-cold-complete-archive.v1','heptatorch.saved-adleaf228.own-cold-complete-archive.v1')]);write(HERE/'run-cold-supervised.py',runner.encode())
 proof=dict(schema='heptatorch.saved-adleaf228.own-cold-full-inverse.v1',before=before,after=after,original=pin(before.encode()),current=pin(after.encode()),edits=edits,changed_functions=changed,unchanged_helpers=[n for n in oldf if n not in changed],reader=dict(before=reader0,after=reader,edits=re),runner=dict(before=runner0,after=runner,edits=rs),all_process_backend_limits_unchanged=True,all39_units_new=True,functions=2136,objects=39,processes=40,artifacts=123,actual_native=None)
 write(OUT/'whole-inverse.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(dict(build=pin(after.encode()),reader=pin(reader.encode()),runner=pin(runner.encode()),edits=len(edits),unchanged_helpers=proof['unchanged_helpers'],actual_native=None),sort_keys=True))
if __name__=='__main__':main()
