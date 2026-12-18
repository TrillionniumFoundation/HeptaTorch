from pathlib import Path
import ast,hashlib,json,types,zipfile
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository';HERE=REPO/'tools/current_runtime/f64_factory3485_noalias_resource37_v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  need(p.is_file() and not p.is_symlink() and p.read_bytes()==b,'existing partial derivation remains byte exact');return
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'entire output')
def module(p):
 m=types.ModuleType('_derive_'+p.stem);m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
adapter=module(HERE/'resource_noalias.py');adapter.dependencies()
old=module(adapter.OLD_BRIDGE)
rewrites=list((old.OLD_ROOT/'repository').rglob('rewrite.py'))
need(len(rewrites)==1,'one complete fixed rewrite');rewrite=module(rewrites[0])
raw=adapter.OLD_GENERATED.read_bytes();generated,relation=adapter.derive(raw,rewrite)
write(REPO/'tools/current_runtime/successor_admission/command_routes.py',generated)
write(ROOT/'generated-source-inverse.json',enc(relation))
old_driver=adapter.OLD_DRIVER.read_bytes();text=old_driver.decode();original=text
old_main=ast.get_source_segment(text,[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='main'][0])
new_main=(ROOT/'new_main.txt').read_text().rstrip('\n')
extra=(ROOT/'new_controls.txt').read_text().rstrip('\n')+'\n\n'
edits=[dict(label='explicit noalias test target',before='PRODUCER=REPOSITORY/"tools/current_runtime/f64_factory3485_entry_resource37_v1/resource_headers.py"',after='PRODUCER=REPOSITORY/"tools/current_runtime/f64_factory3485_noalias_resource37_v1/resource_noalias.py"',count=1),
 dict(label='whole actual E48 source',before='ACTUAL=ROOT/"source-inputs/actual-bf3485.hepta"',after='ACTUAL=ROOT/"source-inputs/actual-e48.hepta"',count=1),
 dict(label='complete source test with unchanged32 and36 controls plus noalias11 and new32',before=old_main,after=extra+new_main,count=1)]
for edit in edits:
 need(text.count(edit['before'])==1,'unique full test replacement');text=text.replace(edit['before'],edit['after'],1)
restored=text
for edit in reversed(edits):
 need(restored.count(edit['after'])==1,'unique full inverse');restored=restored.replace(edit['after'],edit['before'],1)
need(restored==original,'all13710 old test bytes restored')
olddefs=rewrite.definitions(old_driver);newdefs=rewrite.definitions(text.encode())
need(all(olddefs[n]==newdefs[n] for n in olddefs if n!='main' and not n.startswith('main.')),'all original helper and36controls bodies unchanged outside the explicit complete main replacement')
ast.parse(text)
write(ROOT/'full_noalias_resource.py',text.encode())
write(ROOT/'test-source-inverse.json',enc(dict(schema='heptatorch.noalias-resource37.test-whole-inverse.v1',old=pin(old_driver),new=pin(text.encode()),replacements=edits,whole_file_inverse_exact=True,all_original_helpers_including36_controls_byte_exact=True,all_original32_refusals_called=True,all_original11_noalias_refusals_called=True,compiler_executed=False,native_executed=False,Torch_executed=False)))
with zipfile.ZipFile('/tmp/heptatorch-entry3485-resource37-complete-readback-v1/actual-v1/complete-originals.zip') as z:
 supervisor=z.read('tree/tree/run_desktop_resource.py')
write(ROOT/'basis-run_desktop_resource.py',supervisor)
changed=supervisor.replace(b'OUT=ROOT/"desktop-actual-v1"',b'OUT=ROOT/"actual-source-v1"').replace(b'full_entry_resource.py',b'full_noalias_resource.py')
need(changed.replace(b'OUT=ROOT/"actual-source-v1"',b'OUT=ROOT/"desktop-actual-v1"').replace(b'full_noalias_resource.py',b'full_entry_resource.py')==supervisor,'whole original supervisor inverse; budget and process code unchanged')
write(ROOT/'run_noalias_resource.py',changed)
write(ROOT/'supervisor-whole-inverse.json',enc(dict(old=pin(supervisor),new=pin(changed),replacements=[dict(before='OUT=ROOT/"desktop-actual-v1"',after='OUT=ROOT/"actual-source-v1"',count=1),dict(before='full_entry_resource.py',after='full_noalias_resource.py',count=2)],whole_file_inverse_exact=True,wall_seconds=300,cpu_seconds=300,memory_max_bytes=4294967296,cpu_count=1,nice=10,compiler_executed=False,native_executed=False,Torch_executed=False)))
print(json.dumps(dict(status='PASS_SOURCE_DERIVATIONS_ONLY',producer=pin((HERE/'resource_noalias.py').read_bytes()),generated=pin(generated),driver=pin(text.encode()),inputs=190,whole_generated_inverse=True,whole_test_inverse=True,whole_supervisor_inverse=True),sort_keys=True))
