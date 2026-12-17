import ast,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path('/home/agent/heptatorch-root-continuation-v13/generator-workspace32-root-source')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
m=json.loads((root/'publication-map.json').read_bytes());records=[]
for row in m['files']:
 p=root/row['path'];raw=p.read_bytes()
 if len(raw)==row['bytes']+1 and raw.endswith(b'\n') and hashlib.sha256(raw[:-1]).hexdigest()==row['sha256']:raw=raw[:-1];p.write_bytes(raw)
 assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 p.chmod(row.get('mode',420));records.append(dict(path=row['path'],blob=row['blob'],**pin(raw),complete_original_and_Git_equal=True))
path=root/'tools/current_runtime/generator_abi_workspace32_v1/build.py'
spec=importlib.util.spec_from_file_location('root_workspace32_source_build',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
previous,derived,proof=module.derive()
assert derived==(path.parent/'derived-original-build.py').read_bytes()
assert proof==json.loads((path.parent/'complete-producer-inverse.json').read_bytes())
assert proof['complete_previous_producer_inverse'] and proof['changed_functions']==['main'] and proof['original_ten_native_compiler_linker_processes_preserved'] and proof['both_original_native_ABI_tools_must_be_reproduced_before_success']
for row in m['files']:
 if row['path'].endswith('.py'):ast.parse((root/row['path']).read_bytes())
assert len(records)==7 and sum(row['bytes'] for row in records)==61794
report=dict(status='PASS_ROOT_COMPLETE7_GIT_SOURCE_BYTES_AND_PRODUCER_INVERSE',files=records,complete_files=7,complete_bytes=61794,producer_inverse=proof,new_native_executed=False,original44_HIA_transform_executed=False,original59_qualified=False,original131_qualified=False,full_pytorch_rewrite_complete=False)
(root/'root-source-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('files','producer_inverse')},sort_keys=True))
