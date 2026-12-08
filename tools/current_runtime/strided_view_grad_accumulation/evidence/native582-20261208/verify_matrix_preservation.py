import pathlib,hashlib,json,ast,importlib.util,math,struct,shutil
B=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208");root=B/'development/tools/current_runtime/strided_view_grad_accumulation';out=B/'strided-view-grad-investigation-v1'
sha=lambda b:hashlib.sha256(b).hexdigest()
current=(root/'qualify.py').read_bytes()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
def function(raw,name):
 text=raw.decode();tree=ast.parse(text)
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
 return ast.get_source_segment(text,node).encode()
new_module=load(root/'qualify.py','viewgrad_compat_current')
current_matrix=(B/'strided-view-grad-qualification-v5/matrix.json').read_bytes();rows=json.loads(current_matrix)
assert len(rows)==582
results=[]
for version,count in ((1,326),(2,470),(3,470),(4,486)):
 previous=B/('strided-view-grad-candidate-v'+str(version))/'frozen-component-inputs/qualify.py'
 previous_matrix=B/('strided-view-grad-qualification-v'+str(version))/'matrix.json'
 raw=previous.read_bytes();matrix=previous_matrix.read_bytes()
 canonical=(json.dumps(rows[:count],indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 assert matrix==canonical,(version,'prefix bytes')
 assert function(raw,'qualify')==function(current,'qualify'),(version,'comparison function')
 old_module=load(previous,'viewgrad_compat_'+str(version))
 old_rows=json.loads(matrix)
 for case in old_rows:
  total=math.prod(case['shape']);layout=case['seed_layout']
  n=2*total if layout=='gap' else 1 if layout=='zero' else total
  old_words=old_module.words(case['pattern'],n);new_words=new_module.words(case['pattern'],n)
  assert old_words==new_words,(version,case['name'],'seed words')
 results.append({'version':version,'cases':count,'case_json_bytes_exact_prefix':True,'seed_words_bitwise_identical':True,'comparison_function_byte_identical':True,'matrix_sha256':sha(matrix),'qualifier_sha256':sha(raw),'comparison_function_sha256':sha(function(raw,'qualify')),'source':str(previous),'matrix':str(previous_matrix)})
frozen=B/'strided-view-grad-candidate-v5/frozen-component-inputs';frozen.mkdir(exist_ok=False)
inputs={}
for p in root.iterdir():
 if p.is_file():
  data=p.read_bytes();(frozen/p.name).write_bytes(data);assert (frozen/p.name).read_bytes()==data
  inputs[p.name]={'bytes':len(data),'sha256':sha(data)}
report={'schema':'heptatorch.strided-view-grad-matrix-preservation.v1','status':'PASS_SOURCE_AND_CASE_PRESERVATION_ONLY','original326_preserved':True,'original326_cases':326,'cascade_additional_cases':144,'outer_tail_additional_cases':16,'isolated_slot_level_additional_cases':96,'total_cases':582,'comparisons':results,'current_qualifier_sha256':sha(current),'current_matrix_sha256':sha(current_matrix),'frozen_component_inputs':inputs,'all_original_failures_preserved':True,'native_execution_performed':False,'canonical_credit':False}
(out/'matrix-preservation-v1.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True))
