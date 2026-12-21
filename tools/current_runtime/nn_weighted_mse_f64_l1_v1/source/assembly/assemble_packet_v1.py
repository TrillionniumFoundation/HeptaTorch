"""Materialize the public N/J saved-record entry and exact reader inverse sources."""
import ast,difflib,hashlib,json,os,sys
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-weighted-f64-joint-publication-v1');Q=P/'repository-v1/tools/current_runtime/nn_weighted_mse_f64_l1_v1';S=P/'scientific-final-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else raw(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
transport=json.loads((Q/'transport.json').read_bytes());science=json.loads((S/'manifest.json').read_bytes());report=json.loads((S/'report.json').read_bytes())
assert transport['manifest.json']==pin((S/'manifest.json').read_bytes())==report['manifest']=={'bytes':29301180,'sha256':'c51e48e36d78b29af81e1a78e9d2fdbfd1f13ed82c7d979b9b55c34e6d5928d3'}
assert (report['files'],report['bytes'])==(27751,1133374412)
for p in sorted((P/'readers-v1').rglob('*')):
 if not p.is_file():continue
 name=p.relative_to(P/'readers-v1').as_posix()
 if name=='report.json':name='records/reader-derivations-report.json'
 save(Q/name,p.read_bytes())
for target,source in [('run.py','run_f64_l1_v1.py'),('restore.py','restore_f64_l1_v1.py'),('README.md','README.md'),('qualification.json','qualification-v1.json')]:save(Q/target,(P/'source'/source).read_bytes())
for role,source,target in [('entry-driver','entry-derivation-input-v1.json','run.py'),('restore-script','restore-derivation-input-v1.json','restore.py')]:
 d=json.loads((P/'source'/source).read_bytes());before=d['before'];after=d['after'];text=before
 for r in d['replacements']:
  count=r.get('count',1);assert text.count(r['before'])==count;text=text.replace(r['before'],r['after'])
 assert text==after and (Q/target).read_bytes()==after.encode()
 for r in reversed(d['replacements']):
  count=r.get('count',1);assert text.count(r['after'])==count;text=text.replace(r['after'],r['before'])
 assert text==before
 def funcs(text):return {n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
 assert funcs(before)==funcs(after);compile(after,str(Q/target),'exec')
 dst=Q/'source'/role
 save(dst/'before.py',before.encode());save(dst/'after.py',after.encode());save(dst/'replacements.json',d['replacements'])
 save(dst/'report.json',{'before':pin(before.encode()),'after':pin(after.encode()),'replacement_count':len(d['replacements']),'whole_forward_inverse_bytes_exact':True,'non_main_functions_unchanged':sorted(funcs(before)),'new_native_Torch_compiler_execution':False})
 save(dst/'whole-file.patch',''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='before.py',tofile='after.py')).encode())
for name in ('build_scientific_base_v1.py','build_scientific_base_v2.py','build_scientific_base_v3.py','build_scientific_final_v1.py','assemble_transport_v1.py','build_readers_v1.py','readers-build-input-v1.json','scientific-final-plan-v1.json','selection-derivations-v1.json','assemble_packet_v1.py'):
 save(Q/'source/assembly'/name,(P/'source'/name).read_bytes())
for name,source in [
 ('base-selection-report.json',P/'scientific-base-v3/report.json'),('final-selection-report.json',S/'report.json'),('transport-assembly-report.json',P/'transport-assembly-v1/report.json'),
 ('selector-v1-failure.json',P/'source/scientific-base-v1-failure.json'),('selector-v2-failure.json',P/'source/scientific-base-v2-failure.json'),
 ('historical-ledger-path-classification.json',P/'source/historical-ledger-path-classification-v1.json'),('historical-ledger-copy-check.json',P/'source/historical-ledger-copy-check-v1.json'),('historical-ledger-content-check.json',P/'source/historical-ledger-content-check-v1.json'),('historical-physical-field-schema.json',P/'source/historical-physical-field-schema-v1.json'),
 ('N-independent-products-report.json',Path('/var/tmp/HeptaTorch-weighted-f64-final-merge-independent-products-v1/successor-v3/readback-v1/report.json')),
 ('J-independent-products-report.json',Path('/var/tmp/HeptaTorch-weighted-f64-l1-joint-independent-products-v1/readback-v1/report.json')),
 ('N-portable-products-report.json',Path('/var/tmp/HeptaTorch-weighted-f64-final-products-portable-v1/successor-v2/readback-v1/report.json')),
 ('J-portable-products-report.json',Path('/var/tmp/HeptaTorch-weighted-f64-l1-joint-products-portable-v1/successor-v2/readback-v1/report.json'))]:
 save(Q/'records'/name,source.read_bytes())
qual=json.loads((Q/'qualification.json').read_bytes());assert qual['scientific_manifest']==report['manifest']and qual['products']==science['products']
rows=[]
for p in sorted(Q.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();b.decode('utf-8');assert not p.is_symlink()and p.stat().st_nlink==1
 if p.suffix in('.json','.jsonl'):assert not any(x in b for x in(b'"ssh_target"',b'"launch_nonce"',b'"request_fingerprint"',b'"audit_recorded"'))
 rows.append({'path':p.relative_to(Q).as_posix(),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
ip=save(Q/'EXECUTION_INPUTS.json',{'schema':'heptatorch.weighted-f64-l1.public-execution-inputs.v1','files':rows})
result={'status':'PASS_N_AND_J_PUBLIC_SAVED_RECORD_PACKET_ASSEMBLY','files':len(rows)+1,'bytes':sum(r['bytes']for r in rows)+ip['bytes'],'execution_inputs':ip,'run':pin((Q/'run.py').read_bytes()),'restore':pin((Q/'restore.py').read_bytes()),'source_inverses_complete':True,'new_native_Torch_compiler_execution':False}
save(P/'packet-assembly-v1/report.json',result);print(json.dumps(result,sort_keys=True))
