from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
HERE=ROOT/'repository/tools/current_runtime/f64_factory3485_noalias_resource37_v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete evidence write')
def function(text,name):
 return ast.get_source_segment(text,[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name][0])
old_text=(HERE/'resource_noalias.py').read_text();changes=[]
need(pin(old_text.encode())==dict(bytes=22983,sha256='de747b7cfe342cde8d54f90a3124e70a44f621202152a6246c7af81101608b5b'),'fixed complete original consumer')
def edit(label,before,after):changes.append((label,before,after))
edit('explicit actual runtime callback path','NOALIAS = HERE / "basis/noalias/source.py"','NOALIAS = HERE / "basis/noalias/source.py"\nRUNTIME_CALLBACK = HERE / "basis/actual-canonical/repository/tools/current_runtime/f64_factory3485_noalias_original35_v1/source_inverse.py"')
edit('complete194 dependency lock','8f773c510e1c96ba3e9c99d6fbd1fc0d7a5cf8b459801d5cf5fcf96706373c44',pin((HERE/'inputs.json').read_bytes())['sha256'])
configuration=function(old_text,'configuration')
new=configuration.replace('lock["fixed_input_count"] == 188','lock["fixed_input_count"] == 194').replace('== 188, "all fixed complete dependencies"','== 194, "all fixed complete dependencies"')
new=new.replace('and lock["old_commit"] ==','and lock["actual_runtime_callback_files"] == 4 and lock["previous_E48_consumer_basis_files"] == 2\n         and lock["previous_E48_consumer_commit"] == "62661e0485bd1b5a3c6ceaaf1b5487e5dcaa8a1b"\n         and lock["runtime_callback_commit"] == "5ec79cdc2fcce42a62415a00554dc4e62ba20ff4"\n         and lock["old_commit"] ==')
new=new.replace('"unchanged_noalias_controls")}', '"unchanged_noalias_controls", "fixed_actual_runtime_callback", "unchanged_E48_consumer_basis")}').replace('"unchanged_noalias_controls": 1}', '"unchanged_noalias_controls": 1, "fixed_actual_runtime_callback": 4, "unchanged_E48_consumer_basis": 2}')
edit('whole configuration preserving prior input populations',configuration,new)
dependencies=function(old_text,'dependencies');edit('all196 fixed physical inputs',dependencies,dependencies.replace('len(result) == 190','len(result) == 196').replace('all190','all196'))
validator=function(old_text,'validate_actual_inverse');branch=(ROOT/'runtime_branch.txt').read_text()
edit('old inverse validator plus the exact actual callback contract',validator,validator.replace('def validate_actual_inverse(report):\n','def validate_actual_inverse(report):\n'+branch,1))
context=function(old_text,'source_context')
new=context.replace('    validate_actual_inverse(runtime_inverse)\n','''    validate_actual_inverse(runtime_inverse)
    need(runtime_inverse["schema"] == "heptatorch.f64-factory3485.complete3485-to800-inverse.v1",
         "the actual runtime exposes the newly published E48 callback contract")
    callback = runtime_callback(bind)
    callback_canonical, callback_report = callback.verify(actual, bind)
    validate_actual_inverse(callback_report)
    need(callback_canonical == canonical and callback_report == runtime_inverse,
         "every actual runtime callback field equals its independently executed complete fixed producer")
''',1)
new=new.replace('        actual_noalias_relation_and_static_gates=current_relation,','''        actual_runtime_callback=dict(bytes=3374, sha256="46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9"),
        actual_runtime_callback_commit="5ec79cdc2fcce42a62415a00554dc4e62ba20ff4",
        complete_actual_runtime_callback_report_equal=True,
        all_four_actual_runtime_callback_inputs_bound=True,
        actual_noalias_relation_and_static_gates=current_relation,''',1).replace('all190','all196')
runtime=(ROOT/'runtime_callback.txt').read_text().rstrip('\n')+'\n\n\n'
edit('complete independent actual runtime callback and existing ancestry chain',context,runtime+new)
validator=function(old_text,'validate_result')
new=validator.replace('    relation = result["source_relation"]\n','''    relation = result["source_relation"]
    need(relation["actual_runtime_callback"] == dict(bytes=3374,
         sha256="46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9")
         and relation["actual_runtime_callback_commit"] == "5ec79cdc2fcce42a62415a00554dc4e62ba20ff4"
         and relation["complete_actual_runtime_callback_report_equal"] is True
         and relation["all_four_actual_runtime_callback_inputs_bound"] is True,
         "the complete actual canonical callback is bound and actually compared")
''',1).replace('len(result["complete_inputs_before"]) == 190','len(result["complete_inputs_before"]) == 196')
edit('full result validation plus actual runtime provenance',validator,new)
changed=old_text;history=[]
for label,before,after in changes:
 need(before!=after and changed.count(before)==1,'unique whole source anchor: '+label)
 changed=changed.replace(before,after,1);history.append(dict(label=label,before=before,after=after,count=1))
restored=changed
for row in reversed(history):
 need(restored.count(row['after'])==1,'one whole source inverse');restored=restored.replace(row['after'],row['before'],1)
need(restored==old_text,'entire old22983 source recovered')
ast.parse(changed);(HERE/'resource_noalias.py').write_text(changed)
write(ROOT/'consumer-interface-inverse.json',enc(dict(schema='heptatorch.noalias-resource37.actual-runtime-callback-layer.v1',old=pin(old_text.encode()),new=pin(changed.encode()),old_lock=pin((HERE/'basis/consumer-v1/inputs.json').read_bytes()),new_lock=pin((HERE/'inputs.json').read_bytes()),replacements=history,whole_file_inverse_exact=True,actual_runtime_callback_commit='5ec79cdc2fcce42a62415a00554dc4e62ba20ff4',complete_original37_and_all_conditions_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False)))
print(json.dumps(dict(status='PASS_WHOLE_RUNTIME_INTERFACE_SOURCE_INVERSE_ONLY',producer=pin(changed.encode()),replacements=len(history),original=pin(old_text.encode())),sort_keys=True))
