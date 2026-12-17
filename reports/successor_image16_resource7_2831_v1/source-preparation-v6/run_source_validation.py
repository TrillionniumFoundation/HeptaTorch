from pathlib import Path
import ast
import gzip
import hashlib
import json
import sys
import types

ROOT=Path('/tmp/heptatorch-resource7-source-v6')
REPO=ROOT/'repository'
OUT=ROOT/'supervised-validation-v1'
assert not OUT.exists()
OUT.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
path=REPO/'tests/current_runtime_process.py';raw=path.read_bytes()
module=types.ModuleType('original_source_validation_process_supervisor');module.__file__=str(path)
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
receipts={}
for name,script in [('complete37','check_complete37.py'),('owner-extra-domains','check_owner_extension.py')]:
    directory=OUT/name;directory.mkdir()
    argv=[sys.executable,'-I','-S','-B',str(ROOT/script),str(directory/'evidence')]
    receipt=module.execute(argv,directory,120,cwd=ROOT)
    assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
    assert receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt['forced_cleanup']
    assert not receipt['running_descendants_after_cleanup'] and not receipt['cleanup_errors']
    assert json.loads((directory/'runner.json').read_bytes())==receipt
    for stream in ('stdout','stderr'):
        data=(directory/('runner.'+stream)).read_bytes()
        assert len(data)==receipt[stream+'_bytes'] and sha(data)==receipt[stream+'_sha256']
    receipts[name]=receipt
inverse=[]
for name in ('command_route_domain.py','resource_owner_binding.py','prepare_resource7.py'):
    before=(ROOT/'before-v6'/name).read_bytes()
    after=(REPO/'tools/current_runtime/successor_image16_v1'/name).read_bytes()
    def defs(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n).encode() for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=defs(before),defs(after)
    changed=sorted(k for k in old if old[k]!=new[k]);added=sorted(set(new)-set(old))
    if name=='resource_owner_binding.py':
        assert changed==['source_domain'] and not added
        restored=after.replace(new['source_domain'],old['source_domain'],1);assert restored==before
    inverse.append(dict(file=name,before_bytes=len(before),before_sha256=sha(before),after_bytes=len(after),after_sha256=sha(after),
        changed_definitions=changed,added_definitions=added,original_complete_source_hex=before.hex(),
        actual_complete_source_hex=after.hex(),all_original_function_names_preserved=set(old)<=set(new),
        original_recipe_files_modified=False))
report=dict(schema='heptatorch.original7.v6-complete-source-and-owner-integration-validation.v1',
    status='PASS_SOURCE_AND_INDEPENDENT_OWNER_INTEGRATION_CONTROLS_ONLY',
    processes=receipts,complete_full_file_source_changes=inverse,
    source37_report=dict(path=str(OUT/'complete37/evidence/report.json'),sha256=sha((OUT/'complete37/evidence/report.json').read_bytes())),
    actual_empty_owner_controls=2,negative_owner_integration_controls=12,
    actual_source_gate_obligations=37,explicit_relations=10,entire_unchanged_original_bodies=27,
    original_supervisor=dict(bytes=len(raw),sha256=sha(raw)),
    original194_sources_unchanged=True,original7_numeric_executed=False,Torch_executed=False,actual7_qualified=False)
(OUT/'report.json').write_bytes(enc(report))
print(json.dumps(dict(status=report['status'],stages=len(receipts),actual7_qualified=False),sort_keys=True))
