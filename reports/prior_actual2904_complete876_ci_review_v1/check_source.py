from pathlib import Path
import hashlib,json,ast
r=Path("/workspace/scratch/c10d27f434b9/four-axis2904-public-ci-v1/repo")
base='tools/ci/typed_leaf_four_axis2904_v1/'
pins=json.loads((r/base/'source-lock.json').read_bytes())
rows={}
for name,expected in sorted(pins['files'].items()):
 p=r/name;b=p.read_bytes();actual={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 assert actual==expected,(name,actual,expected)
 if p.suffix=='.py':ast.parse(b,filename=str(p))
 rows[name]=actual
proof=json.loads((r/base/'cold-source-inverse.json').read_bytes())
current=(r/proof['current_path']).read_bytes();text=current.decode()
for e in reversed(proof['edits']):
 assert text.count(e['after'])==e['count'],e
 text=text.replace(e['after'],e['before'])
basis=(r/proof['basis_path']).read_bytes()
assert text.encode()==basis
for e in proof['edits']:
 assert text.count(e['before'])==e['count'],e
 text=text.replace(e['before'],e['after'])
assert text.encode()==current
result={'schema':'heptatorch.prior.actual2904.complete876.readonly-source-review.v1','status':'PASS_FIXED125_CENSUS_AST_AND_WHOLE_COLD_SOURCE_INVERSE_ONLY','fixed_inputs':len(rows),'cold_current_bytes':len(current),'cold_original_bytes':len(basis),'cold_edits':len(proof['edits']),'whole_cold_source_inverse':True,'actual_native_executed':False,'Torch_executed':False,'numerical_qualification_transferred':False,'files':rows}
out=Path('/dev/shm/heptatorch-prior-ci2904-review-c10d-v1');out.mkdir(exist_ok=False)
(out/'whole-source-check.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='files'},sort_keys=True))
