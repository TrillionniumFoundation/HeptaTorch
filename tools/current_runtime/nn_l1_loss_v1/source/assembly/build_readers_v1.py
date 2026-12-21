"""Materialize two explicit reversible public reader derivatives; execute no native producers."""
import ast,difflib,hashlib,json,os,sys
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-l1-publication-v1')
Q=Path('/var/tmp/HeptaTorch-weighted-publication-v1/repository-v2/tools/current_runtime/nn_weighted_mse_loss_v1')
D=P/'readers-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def unchanged_nonmain(old,new):
 def fs(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
 assert fs(old)==fs(new);return sorted(fs(old))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
data=json.loads((P/'source/readers-build-input-v1.json').read_bytes());D.mkdir(exist_ok=False)
records=[]
for role,name,deriv,expected in [
 ('regressions','replay_current_regressions_v1.py','derivation',{'bytes':21166,'sha256':'00e24f588119bec7b769382398a2c52a8edde242fe7c2091470894be4169dec0'}),
 ('history','replay_mse_histories_v2.py','history-derivation',{'bytes':10141,'sha256':'8087b57befaeb34c95b30947c6bd14c4dac2606dc0f08764932bbb5d3756c7a9'})]:
 r=data[role];before=r['before'].encode();after=r['after'].encode();assert pin(before)==expected and (Q/name).read_bytes()==before
 text=r['before']
 for pair in r['replacements']:assert text.count(pair['before'])==1;text=text.replace(pair['before'],pair['after'],1)
 assert text.encode()==after
 for pair in reversed(r['replacements']):assert text.count(pair['after'])==1;text=text.replace(pair['after'],pair['before'],1)
 assert text.encode()==before
 functions=unchanged_nonmain(r['before'],r['after']);compile(after,str(D/name),'exec')
 save(D/name,after);save(D/deriv/'before.py',before);save(D/deriv/'after.py',after);save(D/deriv/'replacements.json',r['replacements'])
 report={'before':pin(before),'after':pin(after),'replacement_count':len(r['replacements']),'whole_forward_inverse_bytes_exact':True,'non_main_functions_unchanged':functions,'original_workers_observers_comparers_unchanged':True,'new_native_Torch_compiler_execution':False}
 save(D/deriv/'report.json',report)
 save(D/deriv/'whole-file.patch',''.join(difflib.unified_diff(r['before'].splitlines(True),r['after'].splitlines(True),fromfile='before.py',tofile='after.py')).encode());records.append({'role':role,**report})
for f in [Q/'offline.py',*sorted((Q/'source/targeted').glob('*'))]:
 assert f.is_file()and not f.is_symlink();save(D/f.relative_to(Q),f.read_bytes())
assert pin((D/'offline.py').read_bytes())=={'bytes':1022,'sha256':'9441c2172dd6b0d571a84ebec3fb4f7046121e49e015438a51cbd4d059f6b17d'}
plan=data['plan'];assert len(plan['runs'])==5
for r in plan['runs']:
 n=json.loads((Path(r['native'])/'report.json').read_bytes());w=json.loads((Path(r['wire'])/'report.json').read_bytes());c=json.loads((Path(r['comparison'])/'report.json').read_bytes())
 assert n['native_executed']is True and w['native_executed']is False
 assert n['cases']==n['sessions']==w['cases']==w['sessions']==c['cases']==r['cases']
 assert n['frames']==w['frames']==r['frames']and c['passed']==r['expected_passed']
 for key in ('profile','plan','observer','runner','comparer'):assert Path(r[key]).is_file()
 assert (Path(r['reference'])/'case-results.json').is_file()
 rp=json.loads(Path(r['profile']).read_bytes())
 assert rp['plan']==pin(Path(r['plan']).read_bytes())and rp['observer']==pin(Path(r['observer']).read_bytes())
 if r['name']in('l1-v2-layout','weighted173-l1-image','f64-93-l1-image'):
  products=rp.get('products',rp);assert products['image']['sha256']=='482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db'
 save(D/'history-record-bindings'/(r['name']+'.json'),{'profile':pin(Path(r['profile']).read_bytes()),'native_report':pin((Path(r['native'])/'report.json').read_bytes()),'wire_report':pin((Path(r['wire'])/'report.json').read_bytes()),'comparison_report':pin((Path(r['comparison'])/'report.json').read_bytes()),'cases':r['cases'],'frames':r['frames'],'expected_passed':r['expected_passed']})
save(D/'history-plan.json',plan)
report={'status':'PASS_EXPLICIT_L1_PUBLIC_READER_DERIVATIONS_AND_ORIGINAL_HISTORY_BINDINGS','derivations':records,'runs':5,'cases':sum(x['cases']for x in plan['runs']),'frames':sum(x['frames']for x in plan['runs']),'new_native_Torch_compiler_execution':False}
save(D/'report.json',report);print(json.dumps(report,sort_keys=True))
