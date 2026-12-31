#!/usr/bin/env python3
"""Derive original source/65/machine64 gates with complete source inverses."""
import argparse,ast,hashlib,json,types
from pathlib import Path
BASIS={
 'ORIGINAL_CURRENT110_ENTRY.py':(11424,'8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91'),
 'ORIGINAL_SUPERVISED65.py':(21946,'45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7'),
 'ORIGINAL_MACHINE64.py':(42267,'0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'),
 'ORIGINAL_CURRENT110_CI.py':(66111,'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'),
 'CHECK_COMPLETE_ORIGINAL_HEADER.py':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
PROFILE={'bytes':21792,'sha256':'547793c686ccb480b44bbe193117dc69ffa79b3581caa926819588bd8b9d6a5c'}
OLD_PROFILE={'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}
COUNTS={'functions':4482,'blocks':44491,'instructions':210595,'units_planned':64}
LIMITS={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,w):
 need(p.is_file() and not p.is_symlink(),'ordinary complete original source');b=p.read_bytes();need(pin(b)==w,'whole exact original '+str(p));return b
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def functions(s):
 lines=s.splitlines(keepends=True);return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
class Derivation:
 def __init__(self,raw):self.original=raw.decode();self.current=self.original;self.edits=[]
 def replace(self,before,after,count=1):
  need(self.current.count(before)==count,'exact replacement count '+before[:100]);positions=[];start=0
  for _ in range(count):at=self.current.index(before,start);positions.append(at);start=at+len(before)
  for at in reversed(positions):self.edits.append({'offset':at,'before':before,'after':after});self.current=self.current[:at]+after+self.current[at+len(before):]
 def numeric_counts(self):
  for old,new,count in (('4470','4482',3),('44441','44491',2),('210404','210595',2),('26562','26586',1)):self.replace(old,new,count)
 def finish(self,path,allowed):
  inverse=self.current
  for e in reversed(self.edits):
   at=e['offset'];need(inverse[at:at+len(e['after'])]==e['after'],'complete reverse edit');inverse=inverse[:at]+e['before']+inverse[at+len(e['after']):]
  need(inverse==self.original,'entire original controller reconstructed');ast.parse(self.current);old=functions(self.original);new=functions(self.current);need(set(old)==set(new),'all original functions retained');changed=[n for n in old if old[n]!=new[n]];need(set(changed)<=set(allowed),'all non-admission computation functions byte-identical');raw=self.current.encode();path.write_bytes(raw)
  return {'path':str(path),'original':pin(self.original.encode()),'derived':pin(raw),'whole_before_utf8':self.original,'whole_after_utf8':self.current,'edits':self.edits,'complete_inverse_equal':True,'all_functions_retained':len(old),'changed_admission_functions':changed,'unchanged_function_names':[n for n in old if n not in changed]}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('basis','canonical','package','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();basis=a.basis.resolve();package=a.package.resolve();out=a.output.resolve();need(not out.exists(),'fresh complete derived gates');out.mkdir(parents=True)
 originals={n:read(basis/n,{'bytes':v[0],'sha256':v[1]}) for n,v in BASIS.items()};profile=json.loads(read(package/'PROFILE.json',PROFILE));need(profile['schema']=='heptatorch.scalar-result.full-current-source-candidate.v1' and profile['source_counts']==COUNTS and profile['source_origin_index'] is None and profile['original14_limits']==LIMITS and profile['runtime_qualified'] is False,'whole source-owned4482 candidate profile')
 d=Derivation(originals['ORIGINAL_CURRENT110_ENTRY.py']);d.replace(json.dumps(OLD_PROFILE),repr(PROFILE));d.replace('heptatorch.current110.production-source.v1','heptatorch.scalar-result.full-current-source-candidate.v1');d.replace('default=Path(__file__).resolve().parents[2] / "runtime/current110"','required=True');entry=d.finish(out/'current110.py',('load','main'));ep=entry['derived']
 E=types.ModuleType('_whole_scalar_candidate_source_entry');E.__file__=str(out/'current110.py');exec(compile(d.current,E.__file__,'exec'),E.__dict__);context=E.load(package);M=context['builder'];manifest_path=E.relative(package,profile['source_manifest'])
 def bind(p,expected=None):
  name=E.clean(p).relative_to(package).as_posix();need(name in context['data'],'declared complete source');raw=context['data'][name];need(expected is None or pin(raw)['sha256']==expected,'same complete checker input');return raw
 runtime,units,summary=M.check_sources(E.parse(context['data'][profile['source_manifest']]),manifest_path.parent,bind);calls=sum(sum(t.decode() in u['imports'] for t in M.CALL.findall(body)) for e,r,u in units for body in u['definitions'].values());need(calls==26586 and len(units)==64 and all(summary[k]==v for k,v in COUNTS.items()) and summary['complete_core_bodies_matched']==4482 and M.LIMITS==LIMITS,'actual all4482 bodies/64 units/26586 imported calls and original14 caps');E.recheck(context)
 refused=[]
 try:E.load(a.canonical.resolve())
 except (ValueError,AssertionError) as error:refused.append({'case':'candidate_entry_rejects_original_profile','type':type(error).__name__,'error':str(error)})
 old=types.ModuleType('_whole_original_current110_entry');old.__file__=str(basis/'ORIGINAL_CURRENT110_ENTRY.py');exec(compile(originals['ORIGINAL_CURRENT110_ENTRY.py'],old.__file__,'exec'),old.__dict__)
 try:old.load(package)
 except (ValueError,AssertionError) as error:refused.append({'case':'original_entry_rejects_candidate_profile','type':type(error).__name__,'error':str(error)})
 need(len(refused)==2,'actual original/candidate profile refusals')
 d=Derivation(originals['ORIGINAL_SUPERVISED65.py']);d.replace('EXPECTED_ENTRY=dict(bytes=11424,sha256="'+BASIS['ORIGINAL_CURRENT110_ENTRY.py'][1]+'")','EXPECTED_ENTRY='+repr(ep));d.numeric_counts();supervised=d.finish(out/'current110_supervised65.py',())
 d=Derivation(originals['ORIGINAL_MACHINE64.py']);d.replace('EXPECTED_ENTRY = '+json.dumps({'bytes':11424,'sha256':BASIS['ORIGINAL_CURRENT110_ENTRY.py'][1]}),'EXPECTED_ENTRY = '+repr(ep));d.replace('EXPECTED_SUPERVISOR = '+json.dumps({'bytes':21946,'sha256':BASIS['ORIGINAL_SUPERVISED65.py'][1]}),'EXPECTED_SUPERVISOR = '+repr(supervised['derived']));d.replace('EXPECTED_PROFILE = '+json.dumps(OLD_PROFILE),'EXPECTED_PROFILE = '+repr(PROFILE));d.numeric_counts();d.replace('profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}','profile["source_origin_index"] is None');auditor=d.finish(out/'current110_machine64.py',('checked_build',))
 d=Derivation(originals['ORIGINAL_CURRENT110_CI.py']);d.replace('ENTRY = "tools/current_runtime/current110.py"','ENTRY = '+repr(str(out/'current110.py')));d.replace('ENTRY_PIN = (11424, "'+BASIS['ORIGINAL_CURRENT110_ENTRY.py'][1]+'")','ENTRY_PIN = '+repr((ep['bytes'],ep['sha256'])));d.replace('PROFILE = "runtime/current110/PROFILE.json"','PROFILE = '+repr(str(package/'PROFILE.json')));d.replace('PROFILE_PIN = (21724, "'+OLD_PROFILE['sha256']+'")','PROFILE_PIN = '+repr((PROFILE['bytes'],PROFILE['sha256'])));d.replace('MACHINE = "tools/current_runtime/current110_machine64.py"','MACHINE = '+repr(str(out/'current110_machine64.py')));d.replace('MACHINE_PIN = (42267, "'+BASIS['ORIGINAL_MACHINE64.py'][1]+'")','MACHINE_PIN = '+repr((auditor['derived']['bytes'],auditor['derived']['sha256'])));d.replace('root / "runtime/current110"','Path('+repr(str(package))+')',7);controller=d.finish(out/'current110_ci.py',('main',))
 (out/'CHECK_COMPLETE_ORIGINAL_HEADER.py').write_bytes(originals['CHECK_COMPLETE_ORIGINAL_HEADER.py']);relations={'schema':'heptatorch.scalar-result.original-formal-control-complete-inverses.v1','entry':entry,'original65':supervised,'machine64':auditor,'stage_controller':controller,'original14_limits':LIMITS,'original_supervised_gate':profile['original_supervised_gate'],'source_counts':COUNTS,'actual_all64_imported_call_occurrences':calls,'whole_original_ELF_stack_cgroup_algorithms_retained':True,'source_origin_index':None,'old_origin_not_inherited':True,'runtime_qualified':False};dump(out/'COMPLETE_CONTROL_INVERSES.json',relations)
 report={'schema':'heptatorch.scalar-result.original-formal-control-preparation.v1','status':'PASS_COMPLETE_SOURCE_AND_FORMAL_CONTROL_DERIVATION_ONLY','profile':PROFILE,'source_summary':summary,'all64_imported_call_occurrences':calls,'original14_limits':LIMITS,'actual_cross_profile_refusals':refused,'derived':{k:relations[k]['derived'] for k in ('entry','original65','machine64','stage_controller')},'source_package':str(package),'formal_controls':str(out),'complete_inverses':pin((out/'COMPLETE_CONTROL_INVERSES.json').read_bytes()),'original65_executed':False,'machine64_executed':False,'native_runtime_executed':False,'runtime_qualified':False};dump(out/'PREPARATION_REPORT.json',report);print(json.dumps({'status':report['status'],'profile':PROFILE,'derived':report['derived'],'actual_imported_calls':calls,'refusals':len(refused)},sort_keys=True))
if __name__=='__main__':main()
