"""Check exact payload, full source inverses and refusal boundaries; no H execution."""
import ast,base64,copy,hashlib,json,zlib
from pathlib import Path
W=Path(__file__).resolve().parent;P=W/'prepared';O=W/'original'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def defs(raw):
 lines=raw.splitlines(keepends=True);return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
 raw=(P/'INSTALL.py').read_bytes();tree=ast.parse(raw);scope={'__name__':'_pure_control_boundaries','__file__':str(P/'INSTALL.py')};selected=[]
 for n in tree.body:
  if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='need':break
  if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign)):selected.append(n)
 exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),'complete-pure-install-functions','exec'),scope)
 q=json.loads((P/'INSTALL_REQUEST.json').read_bytes());files=scope['decode_payload'](q);request,syntax,SB=scope['check_control_relations'](files)
 assert len(files)==28 and all((P/n).read_bytes()==b for n,b in files.items())
 launch=json.loads((P/'INSTALL_LAUNCH.json').read_bytes());assert launch['args'][-1].encode()==raw and launch['stdin'].encode()==(P/'INSTALL_REQUEST.json').read_bytes()
 assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==256<<20 and launch['nice']==19 and 'cpu_quota_percent'not in launch
 original_installer=(O/'ORIGINAL_INSTALL.py').read_bytes();a,b=defs(original_installer),defs(raw);same=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole']
 assert all(a[n]==b[n]for n in same)
 assert scope['inverse_whole'](json.loads((P/'INSTALL_WHOLE_INVERSE.json').read_bytes()))==(original_installer,raw)
 failures=[]
 def reject(name,call):
  try:call()
  except(AssertionError,ValueError,KeyError,TypeError,UnicodeError,zlib.error)as e:failures.append(dict(name=name,error=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted boundary '+name)
 for key,value in [('root',q['root']+'-other'),('schema','old-schema')]:
  bad=copy.deepcopy(q);bad[key]=value;reject(key,lambda bad=bad:scope['decode_payload'](bad))
 for key in ['cpu_seconds','alarm_seconds','outer_seconds','memory_max_bytes','nice']:
  bad=copy.deepcopy(q);bad['resources'][key]+=1;reject(key,lambda bad=bad:scope['decode_payload'](bad))
 bad=copy.deepcopy(q);bad['package']['extra']=None;reject('extra envelope field',lambda:scope['decode_payload'](bad))
 def altered(data,tail=b''):
  x=copy.deepcopy(q);decoded=enc(data);z=zlib.compress(decoded,9)+tail;x['package']=dict(compressed=pin(z),decoded=pin(decoded),data_base64=base64.b64encode(z).decode());return x
 package=json.loads(zlib.decompress(base64.b64decode(q['package']['data_base64'])))
 bad=altered(package,b'trailing');reject('complete zlib trailing bytes',lambda:scope['decode_payload'](bad))
 data=copy.deepcopy(package);data['files'].pop('LOGICAL_NOT_SOURCE_BINDING.py');bad=altered(data);reject('missing current28 member',lambda:scope['decode_payload'](bad))
 data=copy.deepcopy(package);data['files']['../escape.py']=data['files'].pop('LOGICAL_NOT_SOURCE_BINDING.py');bad=altered(data);reject('path escape substituted member',lambda:scope['decode_payload'](bad))
 data=copy.deepcopy(package);data['files']['LOGICAL_NOT_SOURCE_BINDING.py']['whole_utf8']+='\n';bad=altered(data);reject('changed full source bytes',lambda:scope['decode_payload'](bad))
 data=copy.deepcopy(package);v=data['files']['LOGICAL_NOT_SOURCE_BINDING.py'];v['whole_utf8']+='\n';v.update(pin(v['whole_utf8'].encode()));bad=altered(data);reject('re-pinned source cannot replace frozen identity',lambda:scope['decode_payload'](bad))
 def mutation(name,filename,change):
  x=dict(files);v=json.loads(x[filename]);change(v);x[filename]=enc(v);reject(name,lambda:scope['check_control_relations'](x))
 mutation('native qualification remains unbound','REQUEST.ready.json',lambda v:v.update(qualification=True))
 mutation('original native resource bound','REQUEST.ready.json',lambda v:v['resource'].update(timeout_seconds=601))
 mutation('exact launch stdin','LAUNCH.ready.json',lambda v:v.update(stdin=v['stdin']+'\n'))
 mutation('all50 controller steps','COMPLETE_CONTROLLER_INVERSE.json',lambda v:v['edits'].pop())
 mutation('preserved complete computational block','COMPLETE_CONTROLLER_INVERSE.json',lambda v:v['preserved_blocks'][0].update(whole_utf8=''))
 mutation('complete numeric-prefix inverse','SOURCE_BINDING_WHOLE_INVERSE.json',lambda v:v['after'].update(sha256='0'*64))
 mutation('complete authority inverse','TOOL_AUTHORITY_WHOLE_INVERSE.json',lambda v:v['steps'][0].update(offset=0))
 report=dict(schema='r54.logical-not.complete-local-package-check.v1',status='PASS_EXACT28_PAYLOAD_AND_ORIGINAL_BOUNDARIES',input_files=28,full_file_bytes=sum(map(len,files.values())),python_AST_and_compile=syntax,installer=pin(raw),installer_original_helpers={n:pin(a[n])for n in same},installer_inverse_steps=2,cumulative_controller_inverse_steps=50,incremental_controller_inverse_steps=14,parent_verifier_original_prefix_bytes=22110,original_native_resources=request['resource'],original_install_resources=q['resources'],negative_count=len(failures),negative_results=failures,production_payload_decode_and_control_relations_executed=True,whole_original_source_validation_report=pin((P/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').read_bytes()),actual_tool_authority_H_recheck_executed_locally=False,actual_H_inventory_executed_locally=False,old_object_native_equality_required=False,complete_fresh_header_controls=pin((P/'LOCAL_FRESH_IMAGE_STACK_CHECK.json').read_bytes()),new_original65_execution=None,qualification=None,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)
 (P/'LOCAL_PACKAGE_CHECK.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],files=28,AST=len(syntax),negatives=len(failures)),sort_keys=True))
if __name__=='__main__':main()
