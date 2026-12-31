from pathlib import Path
import ast,hashlib,json,shutil
R=Path(__file__).parent;S=Path('/workspace/heptatorch-precision-capacity-ci-v2');T=Path('/tmp/heptatorch-capacity-integration-test-repo-v3')
assert not T.exists()
manifest=json.loads((R/'prepared/ASSETS.json').read_bytes());base=T/manifest['prefix'];base.mkdir(parents=True)
for name,row in manifest['files'].items():
 raw=(S/name).read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==(row['bytes'],row['sha256'])
 target=base/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
meta=T/'tests/current110_capacity';meta.mkdir(parents=True)
for name in ['ASSETS.json','CI_INTEGRATION_CONTRACT.json','WHOLE_BASELINE_PATH_INVERSE.json','WHOLE_DRIVER_INVERSE.json','WHOLE_RESOURCE_OBSERVER_RELATION.json','ORIGINAL_TEN_STAGE_PRESERVATION.json','WHOLE_WORKFLOW_RELATION.json','CI4_BASELINE_FIELDS.zlib-base64.json','test_integration.py']:
 (meta/name).write_bytes((R/'prepared'/name).read_bytes())
for name in ['current110_capacity_ci.py','current110_capacity_collect.py']:
 (T/'tools/current_runtime'/name).write_bytes((R/'prepared'/name).read_bytes())
(T/'.github/workflows').mkdir(parents=True);(T/'.github/workflows/current110-capacity.yml').write_bytes((R/'prepared/current110-capacity.yml').read_bytes())
for p in T.rglob('*.py'):ast.parse(p.read_bytes(),filename=str(p));compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
print(json.dumps({'test_repo':str(T),'all_python_AST':True,'source110_duplicated':False,'files':sum(p.is_file()for p in T.rglob('*'))},sort_keys=True))
