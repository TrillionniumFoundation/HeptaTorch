"""Verify original whole-file inverses and, with the prior source packet, all guards."""
from pathlib import Path
import argparse,hashlib,json,sys,types
HERE=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False,description=__doc__);ap.add_argument('--source-root',type=Path);a=ap.parse_args();scope=json.loads((HERE/'scope.json').read_bytes());lock=json.loads((HERE/'package/source-lock.json').read_bytes())
 need(set(lock['files'])=={'runtime.py','source-proof.py','actual-domain.py','run.py','adapter.py','qualify.py'},'complete six-source package')
 for name,row in lock['files'].items():
  b=(HERE/'package'/name).read_bytes();need(len(b)==row['bytes']and sha(b)==row['sha256'],'whole source package');compile(b,str(HERE/'package'/name),'exec')
 for role in('adapter','qualify'):
  row=json.loads((HERE/'development'/(role+'-inverse.json')).read_bytes());old=(HERE/'basis'/(role+'.py')).read_bytes();new=(HERE/'development'/('derived-'+role+'.py')).read_bytes();need(sha(old)==row['original_sha256']and sha(new)==row['derived_sha256']and new.hex()==row['derived_hex'],'complete source versions')
  inverse=new
  for edit in reversed(row['edits']):
   before,after=bytes.fromhex(edit['before_hex']),bytes.fromhex(edit['after_hex']);need(inverse.count(after)==edit['count'],'whole inverse anchor');inverse=inverse.replace(after,before,edit['count'])
  need(inverse==old,'entire original driver or adapter restored')
 source_proof=json.loads((HERE/'development/complete-source-proof.json').read_bytes());need(source_proof['status']=='PASS_CONDITIONAL_SOURCE_ONLY_ORIGINAL_NATIVE_RECIPES_REQUIRED'and len(source_proof['obligations'])==9,'all explicit conditional source relations')
 if a.source_root:
  D=module(HERE/'basis/guard.py','resource7_verify_guard_derivation');G=D.derive((HERE/'basis/bounded_guard.py').read_bytes(),HERE/'basis/bounded_guard.py');P=module(HERE/'package/source-proof.py','resource7_verify_complete_source');L=module(HERE/'basis/lookup.py','resource7_verify_old_lookup');actual=(a.source_root/'actual/runtime.hepta').read_bytes();canonical=(a.source_root/'canonical800/runtime.hepta').read_bytes();got=P.prove(actual,canonical,G,L.prove(P.functions(actual),P.functions(canonical),G));need(got==source_proof,'entire independently recomputed actual-source guard result')
 need(scope['new_resource7_native_run_launched']is False and scope['last_observed_source_workers']['r3']=='UNKNOWN','pending original execution remains explicit')
 print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_INVERSIONS',source_package_files=6,conditional_source_relations=9,full_source_guard_recomputed=bool(a.source_root),original_numeric_and_resource_assertions_unchanged=True,new_native_executed_by_verifier=False,Torch_executed=False,resource7_status='OPEN',whole35_status='OPEN',all17_full_subsystems_status='OPEN_HOLD',full_pytorch_rewrite_complete=False),sort_keys=True))
if __name__=='__main__':main()
