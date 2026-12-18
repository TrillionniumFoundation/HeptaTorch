import ast,gzip,hashlib,json,types
from pathlib import Path
R=Path(__file__).resolve().parent
B=R/'original-controls'
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
raw=(R/'derive.py').read_bytes();m=types.ModuleType('actual252_source_constructor_only')
exec(compile(raw,'derive.py','exec',dont_inherit=True,optimize=0),m.__dict__)
unit=b'{"source_construction_unit_only":true}\n'
args=[(B/'basis-dual168.py').read_bytes(),(B/'basis-run_bound.py').read_bytes(),unit,gzip.compress(unit,mtime=0),(B/'reference_reader.py').read_bytes(),(B/'complete-population.json').read_bytes()]
observer,wrapper,edits,wrapper_edits,inputs=m._construct_sources(*args)
tree=ast.parse(observer)
native=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='native')
helpers={n.name:n for n in ast.walk(native) if isinstance(n,ast.FunctionDef)}
need('storage_pointers' in helpers and 'relations' in helpers,'both complete actual helper bodies')
env={'need':need}
code=compile(ast.fix_missing_locations(ast.Module(body=[helpers['relations'],helpers['storage_pointers']],type_ignores=[])),'actual-observer-helper-source-only','exec',dont_inherit=True,optimize=0)
exec(code,env)
def value(node,token,base,size=2):
 words=[0]*84;words[27]=token;words[40]=1
 row=[1,1,base,size,0,1,1,0]
 return dict(node=node,descriptor_words=words,storage_row_words=row,full_storage_hex='00'*size)
a=value(1,17,128);b=value(2,18,256);alias=value(1,17,128)
wanted=[[True,False,True],[False,True,False],[True,False,True]]
need(env['storage_pointers']([a,b,alias])==wanted,'same and different actual observed storage bases')
positives=['same live Storage base and distinct live Storage base']
empty_a=value(3,19,4096,0);empty_b=value(4,20,8192,0)
need(env['storage_pointers']([empty_a,empty_b])==[[True,True],[True,True]],'shared zero Storage data_ptr observation for empty storages')
positives.append('two empty Storage observations both denote zero pointers')
bad=value(2,18,128)
old_tensor,old_storage=env['relations']([a,bad])
identity=[[True,False],[False,True]]
need(old_tensor==old_storage==identity,'old two identity matrices alone admit distinct live Storage handles at the same base')
new_pointer=env['storage_pointers']([a,bad])
try:need(new_pointer==identity,'complete actual held Storage base-pointer identity matrix')
except AssertionError as error:collision=dict(name='distinct-live-StorageImpl-with-one-actual-base',status='PASS_EXPECTED_NEW_POINTER_REJECTION',old_tensor_matrix=old_tensor,old_storage_matrix=old_storage,new_pointer_matrix=new_pointer,expected_reference_pointer_matrix=identity,error=str(error))
else:raise AssertionError('wrong actual data pointer matrix accepted')
mismatch=value(2,18,256);mismatch['storage_row_words'][3]=4
try:env['storage_pointers']([a,mismatch])
except AssertionError as error:extent=dict(name='incomplete-observed-Storage-payload',status='PASS_EXPECTED_REJECTION',error=str(error))
else:raise AssertionError('partial physical payload accepted')
need((R/'derive.py').read_bytes()==raw,'whole source remains unchanged')
result=dict(schema='heptatorch.branch252.observed-storage-pointer-controls.v1',status='PASS_ADDED_POINTER_OBSERVATION_SOURCE_CONTROLS',source=pin(raw),helper_source=pin(ast.get_source_segment(observer.decode(),helpers['storage_pointers']).encode()),positive=positives,rejections=[collision,extent],synthetic_constructor_inputs_only=True,actual_reference_consumed=False,fixture_or_native_executed=False,Torch_executed=False,whole_reference_input_reader_unchanged=True,original_Owner_functions_and_cleanup_preserved=True)
with (R/'pointer-controls.json').open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True))
