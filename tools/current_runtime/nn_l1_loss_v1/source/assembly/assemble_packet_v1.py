"""Materialize the L1 executable packet and verify all reader-source inverse transformations."""
import ast,difflib,hashlib,json,os,sys
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-l1-publication-v1');Q=P/'repository-v1/tools/current_runtime/nn_l1_loss_v1';S=P/'scientific-final-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else raw(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
transport=json.loads((Q/'transport.json').read_bytes());science=json.loads((S/'manifest.json').read_bytes());report=json.loads((S/'report.json').read_bytes())
assert transport['manifest.json']==pin((S/'manifest.json').read_bytes())==report['manifest']
assert (report['files'],report['bytes'])==(17380,569893593)
for p in sorted((P/'readers-v1').rglob('*')):
 if not p.is_file():continue
 name=p.relative_to(P/'readers-v1').as_posix()
 if name=='report.json':name='records/reader-derivations-report.json'
 save(Q/name,p.read_bytes())
for target,source in [('run.py','run_l1_v1.py'),('restore.py','restore_l1_v2.py'),('README.md','README.md')]:save(Q/target,(P/'source'/source).read_bytes())
for role,source,target in [('entry-driver','entry-derivation-input-v1.json','run.py'),('restore-script','restore-derivation-input-v2.json','restore.py')]:
 d=json.loads((P/'source'/source).read_bytes());before=d['before'];after=d['after'];text=before
 for r in d['replacements']:assert text.count(r['before'])==r['count'];text=text.replace(r['before'],r['after'])
 assert text==after and (Q/target).read_bytes()==after.encode()
 for r in reversed(d['replacements']):assert text.count(r['after'])==r['count'];text=text.replace(r['after'],r['before'])
 assert text==before
 def funcs(text):return {n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
 assert funcs(before)==funcs(after);compile(after,str(Q/target),'exec')
 dst=Q/'source'/role
 save(dst/'before.py',before.encode());save(dst/'after.py',after.encode());save(dst/'replacements.json',d['replacements'])
 save(dst/'report.json',{'before':pin(before.encode()),'after':pin(after.encode()),'replacement_count':len(d['replacements']),'whole_forward_inverse_bytes_exact':True,'non_main_functions_unchanged':sorted(funcs(before)),'new_native_Torch_compiler_execution':False})
 save(dst/'whole-file.patch',''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='before.py',tofile='after.py')).encode())
for name in ('select_scientific_base_v1.py','select_scientific_final_v1.py','assemble_transport_v1.py','build_readers_v1.py','readers-build-input-v1.json','extension-plan-v1.json','restore-derivation-input-v1.json','assemble_packet_v1.py'):
 save(Q/'source/assembly'/name,(P/'source'/name).read_bytes())
for name,source in [
 ('base-selection-report.json',P/'scientific-base-v1/report.json'),('final-selection-report.json',S/'report.json'),('transport-assembly-report.json',P/'transport-assembly-v1/report.json'),
 ('independent-products-report.json',Path('/var/tmp/HeptaTorch-l1-independent-products-v1/readback-v1/report.json')),('portable-products-report.json',Path('/var/tmp/HeptaTorch-l1-products-portable-v1/readback-v1/report.json')),
 ('native-cold-only-report.json',Path('/var/tmp/HeptaTorch-root-l1-f32-v1/native-abs-layout-v1/report.json'))]:
 save(Q/'records'/name,source.read_bytes())
qualification={'schema':'heptatorch.l1-f32.final-qualified-populations.v1','scientific_files':17380,'scientific_bytes':569893593,'scientific_manifest':report['manifest'],
 'product_checker':science['product_checker'],'product_historical_inputs':science['product_historical_inputs'],'product_input_count':229,
 'final_image_sha256':science['final_image_sha256'],'product_historical_identity_boundary':science['product_historical_identity_boundary'],
 'final_qualified_cases':1147,'final_qualified_sessions':1148,'final_qualified_frames':138308,'final_same_frontend_cases':984,'final_same_frontend_sessions':985,'final_same_frontend_frames':122776,
 'final_same_frontend_populations':science['same_final_frontend_populations'],'separate_frozen11_population':163,
 'explicit_L1_API_qualified':True,'star_import_export_qualified':False,'all17_full_contract_gates_remain_open':True,'default_changed':False,'reference_policy_mutated':False}
save(Q/'qualification.json',qualification)
rows=[]
for p in sorted(Q.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();b.decode('utf-8');assert not p.is_symlink()and p.stat().st_nlink==1
 if p.suffix in('.json','.jsonl'):assert not any(x in b for x in(b'"ssh_target"',b'"launch_nonce"',b'"request_fingerprint"',b'"audit_recorded"'))
 rows.append({'path':p.relative_to(Q).as_posix(),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
ip=save(Q/'EXECUTION_INPUTS.json',{'schema':'heptatorch.l1-f32.public-execution-inputs.v1','files':rows})
result={'status':'PASS_L1_PUBLIC_EXECUTABLE_PACKET_ASSEMBLY','files':len(rows)+1,'bytes':sum(r['bytes']for r in rows)+ip['bytes'],'execution_inputs':ip,'run':pin((Q/'run.py').read_bytes()),'restore':pin((Q/'restore.py').read_bytes()),'source_inverses_complete':True,'new_native_Torch_compiler_execution':False}
save(P/'packet-assembly-v1/report.json',result);print(json.dumps(result,sort_keys=True))
