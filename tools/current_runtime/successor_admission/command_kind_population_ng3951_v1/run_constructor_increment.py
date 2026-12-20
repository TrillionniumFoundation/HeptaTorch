"""Run complete conditional constructor and actual-unit callgraph proofs."""
import argparse,hashlib,json,stat,sys,time,types
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 p=argparse.ArgumentParser()
 for name in ['basis','artifact','canonical','modules','population','output']:p.add_argument('--'+name,type=Path,required=True)
 args=p.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
 module_names=['ssa_kind_projection_ng','integer_kind_error_ng','compiled_callgraph_ng','kind_contracts_ng','asstrided_request_domain_ng','resource_request_domain_ng','constructor_controls_ng']
 started=time.monotonic();paths=list(args.basis.rglob('*'))+list(args.artifact.glob('units/*.hepta'))+[args.artifact/'runtime.hepta',args.artifact/'full-aggregate.hepta',args.artifact/'manifest.json',args.canonical,Path(__file__)]+[args.modules/(name+'.py')for name in module_names]+list(args.population.rglob('*'))
 inputs={str(p):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))for p in paths if p.is_file()}
 api=load(args.basis/'api.py','constructor_original_api');M,C,G,_=api.load()
 mods={name:load(args.modules/(name+'.py'),'constructor_'+name)for name in module_names}
 projected=(args.artifact/'runtime.hepta').read_bytes();aggregate=(args.artifact/'full-aggregate.hepta').read_bytes();canonical=C.functions(args.canonical.read_bytes())
 unit_raw={p.name:p.read_bytes()for p in(args.artifact/'units').glob('*.hepta')}
 linked=mods['compiled_callgraph_ng'].prove(unit_raw,projected,aggregate,(args.artifact/'manifest.json').read_bytes(),canonical,G,M['prefix'])
 (out/'linked-proof.json').write_text(json.dumps(linked,sort_keys=True,indent=2)+'\n')
 constructors=mods['kind_contracts_ng'].prove(aggregate,projected,G,mods['ssa_kind_projection_ng'],mods['integer_kind_error_ng'],mods['compiled_callgraph_ng'])
 (out/'constructor-proof.json').write_text(json.dumps(constructors,sort_keys=True,indent=2)+'\n')
 am=mods['asstrided_request_domain_ng'];rm=mods['resource_request_domain_ng'];population={str(p.relative_to(args.population)):p.read_bytes()for p in args.population.rglob('*')if p.is_file()}
 original16=am.prove({n:population[n]for n in am.RECIPES+[am.OBSERVER,am.PROTOCOL,am.OWNER]},population['tests/current_runtime_asstrided/sources.json'])
 original7=rm.prove({n:population[n]for n in rm.RECIPES+[rm.BASE,rm.SUPPORT,rm.PROTOCOL,rm.OWNER]},population['tests/current_runtime_resources/sources.json'],am)
 bodies=mods['compiled_callgraph_ng'].parse(aggregate)[0]
 controls=mods['constructor_controls_ng'].prove(bodies,G,mods['ssa_kind_projection_ng'],mods['integer_kind_error_ng'],am,rm,population)
 for name,value in [('original16-request-proof.json',original16),('original7-request-proof.json',original7),('negative-controls.json',controls)]:
  (out/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
 for path,pin in inputs.items():
  p=Path(path);assert dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))==pin,('input changed',path)
 files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p in out.iterdir()if p.is_file()}
 summary=dict(status='PASS_CONDITIONAL_CONSTRUCTOR_LINKAGE_AND_ORIGINAL_REQUEST_INCREMENT',native_executed=False,full_source33_admission='HOLD',inputs=inputs,inputs_unchanged=True,files=files,elapsed_seconds=time.monotonic()-started,constructed_proofs=len(constructors['proofs']),parameter_contracts=len(constructors['contracts']),unresolved_scan_callers=sorted(constructors['unresolved_scan_callers']),descriptor_induction_reads=len(constructors['descriptor_read_induction_premises']),compiled_unit_definitions=linked['unit_local_definitions'],conditional_step_functions=linked['conditional_closures']['step']['functions'],original16_request_cases=original16['cases'],original7_request_cases=original7['cases'],original16_opcodes=original16['opcodes'],original7_opcodes=original7['opcodes'],negative_controls=controls['cases'])
 (out/'report.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items()if k not in ['inputs','files']}));return 0
if __name__=='__main__':raise SystemExit(main())
