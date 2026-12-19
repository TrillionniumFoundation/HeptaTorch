from pathlib import Path
import ast,hashlib,importlib.util,json
R=Path('/run/heptatorch-root-workbench');P=R/'wave49-evidence/checkout/tests/class_index_common3692_public192_generation3_pure_v2';V1=R/'nd-generation3-pure531-source';V2=R/'nd-generation3-pure534-source'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def inverse(old,new,row):
 assert pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse']
 t=old.decode()
 for e in row['edits']:assert t.count(e['before'])==e['count'];t=t.replace(e['before'],e['after'])
 assert t.encode()==new
 for e in row['edits'][::-1]:assert t.count(e['after'])==e['count'];t=t.replace(e['after'],e['before'])
 assert t.encode()==old
 return len(row['edits'])
old={str(p.relative_to(V1/'source')):p.read_bytes() for p in (V1/'source').rglob('*') if p.is_file()}
new={str(p.relative_to(V2/'source')):p.read_bytes() for p in (V2/'source').rglob('*') if p.is_file()}
assert old==new and len(new)==518
assert (P/'actual-Primary-source-proof.json').read_bytes()==(R/'wave49-evidence/nd-pure531-source-root-report.json').read_bytes()
a={str(p.relative_to(V1/'wrapper')):p.read_bytes() for p in (V1/'wrapper').rglob('*') if p.is_file()}
b={str(p.relative_to(V2/'wrapper')):p.read_bytes() for p in (V2/'wrapper').rglob('*') if p.is_file()}
assert len(a)==13 and len(b)==16 and not set(a)-set(b)
added=set(b)-set(a);changed={n for n in a if a[n]!=b[n]}
assert added=={'basis-generation3-v1-run_pure.py','generation3-resource-environment-inverse.json','generation3_preflight.py'}
assert changed=={'wrapper-manifest.json','run-pure-inverse.json','run_pure.py'}
assert b['basis-generation3-v1-run_pure.py']==a['run_pure.py']
assert inverse(a['run_pure.py'],b['run_pure.py'],rd(P/'generation3-resource-environment-inverse.json'))==1
assert inverse(b['basis-run-native.py'],b['run_pure.py'],rd(V2/'wrapper/run-pure-inverse.json'))==23
checks=[]
for oldname,newname,inv in [('basis-bootstrap.py','bootstrap.py','bootstrap-inverse.json'),('basis-generation3-v1-bootstrap.py','bootstrap.py','generation3-v2-bootstrap-inverse.json'),('basis-prepare.py','prepare.py','prepare-inverse.json'),('basis-generation3-v1-prepare.py','prepare.py','generation3-v2-prepare-inverse.json')]:
 checks.append({'original':oldname,'derived':newname,'edits':inverse((P/oldname).read_bytes(),(P/newname).read_bytes(),rd(P/inv))})
assert [r['edits'] for r in checks]==[11,4,19,7]
manifest=rd(V2/'wrapper/wrapper-manifest.json');assert set(manifest['files'])|{'wrapper-manifest.json'}==set(b)
for n,want in manifest['files'].items():assert pin(b[n])==want
for n,raw in b.items():
 assert ((V2/'wrapper'/n).stat().st_mode&0o777)==0o644
 if n.endswith('.py'):ast.parse(raw)
spec=importlib.util.spec_from_file_location('root_review_generation3_preflight',V2/'wrapper/generation3_preflight.py');G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
request_rows=[]
for name,item in G.ORIGINAL_REQUESTS.items():
 path=P/'argv-preaudit/original'/(name+'-request.json');raw=path.read_bytes();assert pin(raw)==item['pin']
 request=json.loads(raw);assert request['argv'][:4]==['/usr/bin/python3','-I','-S','-B']
 want=300 if name=='native-source' else 1200 if name in ['cold-source','cold-partition','cold-native-first','cold-native-second'] else 3600
 assert request['timeout_seconds']==want
 request_rows.append({'name':name,'whole_original':pin(raw),'seconds':want})
assert len(request_rows)==8
for n,want in G.UNCHANGED_ACTIVE_SOURCES.items():assert pin(new[n])==want
contract=rd(V2/'source/reference-successor/rebind-contract.json');cfg=rd(P/'configuration-template.json')
assert cfg['comparison']['reference_environment_successor']==contract['configuration'] and contract['new_environment']==G.ENVIRONMENT
env=(R/'nd-generation3-original-fourteen/environment-v1/environment.json').read_bytes()
assert pin(env)==G.ENVIRONMENT and env==new['reference-successor/new-environment.json']
assert rd(V2/'wrapper/generation3-resource-environment-inverse.json')==G.RESOURCE_INVERSE
tree=ast.parse(b['run_pure.py']);needle=ast.dump(ast.parse("actual['reference_environment']",mode='eval').body)
pred=[n for n in ast.walk(tree) if isinstance(n,ast.Compare) and ast.dump(n.left)==needle]
assert len(pred)==1 and len(pred[0].ops)==1 and isinstance(pred[0].ops[0],ast.Eq)
call=pred[0].comparators[0];assert isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id=='dict'
assert {k.arg:ast.literal_eval(k.value) for k in call.keywords}==G.ENVIRONMENT
for n in ['bootstrap.py','prepare.py']:
 tree=ast.parse((P/n).read_bytes())
 calls=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and isinstance(x.func.value,ast.Name) and x.func.value.id=='binding_module' and x.func.attr=='check']
 assert len(calls)==1 and [ast.unparse(x) for x in calls[0].args]==['cfg','source','wrapper']
 assert calls[0].lineno<min(x.lineno for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and isinstance(x.func.value,ast.Name) and x.func.value.id=='P' and x.func.attr=='execute')
out={'schema':'heptatorch.root-ND-generation3-v2-source-review.v1','status':'PASS_COMPLETE534_SOURCE_AND_EXPLICIT_CONFIGURATION_FIXES_ONLY','source_files_unchanged':518,'wrapper_files':16,'new_wrapper_members':sorted(added),'changed_wrapper_members':sorted(changed),'full_controller_inverses':checks,'full_resource_inverse_edits':23,'only_resource_runtime_change':'one exact environment identity equality','original_eight_request_bytes':request_rows,'unchanged_active_worker_and_readers':G.UNCHANGED_ACTIVE_SOURCES,'actual_archived_environment':G.ENVIRONMENT,'preflight_before_first_child_execution_in_both_entrypoints':True,'original300_1200_3600_budgets_preserved':True,'root_source_gate_reexecution_needed':False,'reason':'all518 source files and complete544271-byte previously executed source report are byte-identical','actual_H_physical_preflight_by_root':False,'numerical_qualification':False,'original14_qualification':False}
(R/'wave49-evidence/nd-pure534-root-review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
