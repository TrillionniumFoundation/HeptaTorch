"""Create the exact Owner134 transport audit from the published Owner132 audit."""
import ast,hashlib,json
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8')
D=W/'precision-copy-phase64-semantic-v1/owner-actual-v1'
OLD=W/'precision-semantic-recovery-v1/owner-actual-v1/VERIFY_OWNER_ACTUAL_CUSTODY.py'
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=D/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
before=OLD.read_bytes()
assert pin(before)==dict(bytes=12024,sha256='9180fc48a83af578ea4edd0bf04fa41328a6805b8fa05f036eaed76611ef93d6')
report_raw=(D/'REPORT.json').read_bytes()
assert pin(report_raw)==dict(bytes=21322,sha256='04fed84fee7bf011d4028859d4e665e79e700620cd5e12d39b462c80d556bb4b')
report=json.loads(report_raw)
text=before.decode();edits=[]
def replace(a,b):
 global text
 assert text.count(a)==1,(a[:120],text.count(a))
 old=text.encode();offset=text.index(a);text=text[:offset]+b+text[offset+len(a):]
 edits.append(dict(offset=offset,before=a,after=b,input=pin(old),output=pin(text.encode())))
def assign(name,value):
 tree=ast.parse(text);n=next(n for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name)
 lines=text.splitlines(keepends=True);a=''.join(lines[n.lineno-1:n.end_lineno]);replace(a,name+'='+repr(value)+'\n')
replace('Strict bounded audit of existing Owner132 records; never executes a model.','Strict bounded audit of existing Owner134 records; never executes a model.')
assign('REPORT_PIN',pin(report_raw))
expected={}
for label,key in [('RETURNED','returned_owner'),('DIFFERENCE','complete_difference'),('RELATION','current134_to_prior132_relation')]:
 r=report[key];c=r['compressed'];d=r['decoded'];expected[label]=(key,Path(c['path']).name,c['bytes'],c['sha256'],d['bytes'],d['sha256'])
assign('EXPECTED',expected)
assign('READBACK_PIN',{k:report['current_source_input_readback'][k]for k in('bytes','sha256')})
assign('PRIOR_PIN',dict(bytes=3032945,sha256='88fc0d30cf4f8139a9b7534c7e5f39d9485000445fd64bed7a4d0df25df1ef32'))
assign('CHANGED',['hardswish_inplace_phase64_r46_v1','rankn_to_copy_command'])
replace('PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY','PASS_ORIGINAL_COMPLETE_OWNER_COPY_PHASE64_UNION_DIAGNOSTIC_ONLY')
replace('r54.smallint.owner132.exact-zlib-envelope.v1','r54.copy-phase64.owner134.exact-zlib-envelope.v1')
replace('r54.smallint.complete-original-owner132-to130-source-metadata-relation.v1','r54.copy-phase64.complete-original-owner134-to132-source-metadata-relation.v1')
replace("old_inverse=relation['original130_inverse_rows'];new_inverse=relation['current132_inverse_rows']","old_inverse=relation['original132_inverse_rows'];new_inverse=relation['current134_inverse_rows']")
replace("len(old_inverse)==130 and len(new_inverse)==132 and sorted(set(new_inverse)-set(old_inverse))==CHANGED,'all original130 and exactly two new rows'","len(old_inverse)==132 and len(new_inverse)==134 and sorted(set(new_inverse)-set(old_inverse))==CHANGED,'all original132 and exactly two new rows'")
replace("'all original130 whole inverse rows unchanged'","'all original132 whole inverse rows unchanged'")
replace("'entire prior3032256 result reconstructed exactly'","'entire prior3032945 result reconstructed exactly'")
replace("'entire current3032945 result forward equality'","'entire current3033625 result forward equality'")
replace("'all25 original fixed inputs included in complete actual readback'","'all27 original fixed inputs included in complete actual readback'")
replace("schema='r54.smallint.owner132.complete-actual-custody-review.v1',status='PASS_COMPLETE_ORIGINAL_OWNER_RESULT_AND132_TO130_RELATION'","schema='r54.copy-phase64.owner134.complete-actual-custody-review.v1',status='PASS_COMPLETE_ORIGINAL_OWNER_RESULT_AND134_TO132_RELATION'")
replace('original_inverse_rows=130,current_inverse_rows=132','original_inverse_rows=132,current_inverse_rows=134')
after=text.encode();ast.parse(text)
forward=before.decode()
for e in edits:
 assert pin(forward.encode())==e['input'] and forward[e['offset']:e['offset']+len(e['before'])]==e['before']
 forward=forward[:e['offset']]+e['after']+forward[e['offset']+len(e['before']):]
 assert pin(forward.encode())==e['output']
assert forward.encode()==after
for e in reversed(edits):
 assert pin(forward.encode())==e['output'] and forward[e['offset']:e['offset']+len(e['after'])]==e['after']
 forward=forward[:e['offset']]+e['before']+forward[e['offset']+len(e['after']):]
 assert pin(forward.encode())==e['input']
assert forward.encode()==before
old_tree=ast.parse(before);new_tree=ast.parse(after)
unchanged=[]
for n in old_tree.body:
 if isinstance(n,ast.FunctionDef) and n.name!='main':
  old=ast.get_source_segment(before.decode(),n);current=next(m for m in new_tree.body if isinstance(m,ast.FunctionDef)and m.name==n.name)
  assert old==ast.get_source_segment(after.decode(),current),n.name
  unchanged.append(dict(name=n.name,**pin(old.encode())))
code=put('VERIFY_OWNER_ACTUAL_CUSTODY.py',after)
inverse=put('WHOLE_CUSTODY_CHECKER_INVERSE.json',enc(dict(schema='r54.copy-phase64.owner134.actual-custody-whole-inverse.v1',before=dict(text=before.decode(),**pin(before)),after=dict(text=after.decode(),**pin(after)),edits=edits,whole_forward_inverse=True)))
plan=put('TRANSPORT_PLAN.json',enc(dict(schema='r54.copy-phase64.owner134.actual-custody-transport-plan.v1',actual_report=pin(report_raw),actual_job_id='1a2c735b320-49c7-22ebf',outputs={k:report[k]for k in('returned_owner','current_owner','complete_difference','current134_to_prior132_relation','current_source_input_readback','union_transport')},page_bytes=65536,max_parallel_H_reads=2,source_report_read_from_exact_root_Git='79ac339ee2b33db829c789baff054fec92b6b768',H_process_execution=False,model_reexecution=False)))
check=put('PREPARED_CUSTODY_CHECK.json',enc(dict(schema='r54.copy-phase64.owner134.prepared-custody-check.v1',status='PASS_EXACT17_EDITS_AND_ORIGINAL_HELPERS',code=code,inverse=inverse,transport_plan=plan,edit_count=len(edits),all_original_non_main_functions_unchanged=unchanged,actual_custody_not_yet_executed=True)))
print(json.dumps(dict(code=code,inverse=inverse,check=check,edit_count=len(edits)),sort_keys=True))
