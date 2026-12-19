#!/usr/bin/env python3
"""Check whole cold-controller inverses and reject corrupt complete source/capacity evidence."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,d):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole inverse input identities');x=before
 for e in d['changes']:
  a=e['before'].encode();b=e['after'].encode();need(x.count(a)==e['count'],'whole forward occurrence');x=x.replace(a,b)
 need(x==after,'complete forward equality')
 for e in reversed(d['changes']):
  a=e['before'].encode();b=e['after'].encode();need(x.count(b)==e['count'],'whole reverse occurrence');x=x.replace(b,a)
 need(x==before,'complete original controller recovered')
def node(raw,name):
 rows=[x for x in ast.walk(ast.parse(raw))if isinstance(x,ast.FunctionDef)and x.name==name];need(len(rows)==1,'one complete function '+name);return ast.dump(rows[0],include_attributes=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source process')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('source-proof','preflight','supervised-preflight','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();lock=json.loads((HERE/'source-lock.json').read_bytes());expected={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(expected)==11 and not any(q.is_symlink()for q in HERE.rglob('*'))and {q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()}==expected,'complete11 cold source files')
 for row in lock['files']:
  q=HERE/row['path'];s=q.lstat();raw=q.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in ('bytes','sha256')}and q.lstat()==s,'complete unchanged source/mode')
 for name in ('build','guard'):
  before=(HERE/('basis-retain800-'+name+'.py')).read_bytes();after=(HERE/(name+'.py')).read_bytes();d=json.loads((HERE/(name+'-inverse.json')).read_bytes());inverse(before,after,d)
  for function in (('pin','projection_inputs','save','run')if name=='build'else ('pin','projection_inputs','save')):need(node(before,function)==node(after,function),'unchanged complete '+name+'/'+function+' AST')
  ast.parse(after)
 spec=importlib.util.spec_from_file_location('joint3837_checked_source_evidence',HERE/'source_evidence.py');E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
 raw=a.source_proof.read_bytes();need(pin(raw)==E.SOURCE_PROOF,'entire actual source proof');source=json.loads(raw)
 raw=a.preflight.read_bytes();need(pin(raw)==E.PREFLIGHT,'entire actual capacity proof');cap=json.loads(raw)
 raw=a.supervised_preflight.read_bytes();need(pin(raw)==E.SUPERVISED_PREFLIGHT,'entire original source supervisor');outer=json.loads(raw)
 E.validate_source(source);E.validate_preflight(cap,outer);refused=[]
 def negative(name,kind,change):
  x,y,z=copy.deepcopy(source),copy.deepcopy(cap),copy.deepcopy(outer);change(x,y,z)
  try:
   if kind=='source':E.validate_source(x)
   else:E.validate_preflight(y,z)
  except (ValueError,KeyError,TypeError):refused.append(name);return
  raise ValueError('corrupt evidence accepted '+name)
 for name,key,value in [('source-count','functions',3836),('source-parent-inverse','whole_parent_source_inverse',False),('source-component-projections','whole_component_projections',False),('source-input-recheck','all_inputs_bytes_modes_and_identity_rechecked',False),('source-original-controls','original_all_AD_and_joint_controls_preserved',False),('source-timeout','original_phase_timeout_seconds',1201)]:
  negative(name,'source',lambda x,y,z,k=key,v=value:x.__setitem__(k,v))
 negative('source-missing-physical-input','source',lambda x,y,z:x['inputs'].pop(next(iter(x['inputs']))))
 negative('source-SSA','source',lambda x,y,z:x['source_checks'].__setitem__('highest_ssa_slot',2048))
 negative('source-modeled-limit','source',lambda x,y,z:x['original_limits'].__setitem__('image_bytes',33554432))
 negative('capacity-call-overflow','capacity',lambda x,y,z:y['partition_capacity'].__setitem__('external_call_sites',32769))
 negative('capacity-unit-count','capacity',lambda x,y,z:y['partition_capacity'].__setitem__('units',32))
 negative('capacity-limit-weakened','capacity',lambda x,y,z:y['partition_capacity'].__setitem__('global_patch_capacity',65536))
 negative('capacity-original-inverse','capacity',lambda x,y,z:y.__setitem__('complete_two_layer_inverse',False))
 negative('capacity-missing-old-control','capacity',lambda x,y,z:y['original_negative_controls'].pop())
 negative('capacity-missing-new-control','capacity',lambda x,y,z:y['adapter_negative_controls'].pop())
 negative('capacity-original800','capacity',lambda x,y,z:y.__setitem__('all_original800_in_actual_partition',False))
 negative('capacity-native-limit','capacity',lambda x,y,z:y.__setitem__('unchanged_required_image_capacity_bytes',33554432))
 negative('capacity-forced-cleanup','capacity',lambda x,y,z:z['terminal'].__setitem__('forced_cleanup',True))
 negative('capacity-budget','capacity',lambda x,y,z:z['terminal'].__setitem__('timeout_seconds',1201))
 need(len(refused)==19,'all19 source/capacity corruptions refused')
 report=dict(schema='heptatorch.joint3837.cold-package-source-check.v1',status='PASS_FULL_CONTROLLER_INVERSES_AND_ALL_EVIDENCE_REFUSALS',source_files=11,complete_controller_inverses=2,whole_original_build_run_AST_unchanged=True,whole_original_projection_and_input_readers_AST_unchanged=True,source_proof=E.SOURCE_PROOF,preflight=E.PREFLIGHT,negative_controls=refused,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,original_units=31,original_products_per_side=66,original_image_limit_bytes=16777216,native_executed=False,Torch_executed=False)
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
