#!/usr/bin/env python3
"""Compose exact scalar64 ownership, F64 parameters and inspection source stages."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
PINS={'parent':(11900931,'3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc'),'scalar64':(11994678,'ede92c1273a4b0057b055f30d894da7cc21cd70eb13ea80084d059aba8a6bb25'),'f64':(11914640,'756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc'),'inspection':(11958990,'8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2')}
F64_CHANGED={'owned_adam_audit_entry','owned_adam_fill_group','owned_adam_initialize','owned_adam_zero','owned_amsgrad_audit_state3','owned_amsgrad_audit_state4','owned_amsgrad_element','owned_amsgrad_initialize4'}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('parent','scalar64','f64','inspection-package','checkers','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();B=module(a.checkers/'basis-dense-builder.py','whole_original_dense');C=module(a.checkers/'basis-source-checker.py','whole_original_source');S=module(a.checkers/'basis-ssa-slot-checker.py','whole_original_slots')
 raw={n:getattr(a,n).read_bytes() for n in ('parent','scalar64','f64')}
 for n,b in raw.items():need((len(b),pin(b)['sha256'])==PINS[n],'entire pinned '+n+' source')
 G=module(a.inspection_package/'graft.py','whole_frozen_inspection_graft');inputs=G.package(a.inspection_package);inspected,inspection_proof=G.apply(raw['parent'],inputs);need((len(inspected),pin(inspected)['sha256'])==PINS['inspection'],'entire original inspection source')
 parsed={n:B.parse_source(b)['definitions'] for n,b in raw.items()};base=parsed['parent'];scalar=parsed['scalar64'];f64=parsed['f64'];inspect=B.parse_source(inspected)['definitions']
 need(len(base)==3700 and len(scalar)==3730 and len(f64)==3708 and len(inspect)==3710,'all entire source stage counts')
 scalar_changed={n for n in base if scalar[n]!=base[n]};f64_changed={n for n in base if f64[n]!=base[n]};inspect_changed={n for n in base if inspect[n]!=base[n]}
 need(len(scalar_changed)==9 and f64_changed==F64_CHANGED and inspect_changed=={'entry','frame_valid'},'whole original change boundaries')
 need(not scalar_changed&f64_changed,'no hidden scalar/F64 replacement conflict')
 new_f64=[n for n in f64 if n not in base];new_inspect=[n for n in inspect if n not in base];need(len(new_f64)==8 and len(new_inspect)==10,'complete new namespaces')
 need(not set(scalar)&set(new_f64) and not (set(scalar)|set(f64))&set(new_inspect),'no private function collision')
 intermediate=raw['scalar64']
 for n in sorted(f64_changed):need(intermediate.count(base[n])==1,'one exact F64 replacement');intermediate=intermediate.replace(base[n],f64[n],1)
 f64_tail=b''.join(f64[n] for n in new_f64);intermediate+=f64_tail
 intermediate_defs=B.parse_source(intermediate)['definitions'];combined=intermediate
 for n in sorted(inspect_changed):need(combined.count(intermediate_defs[n])==1,'one exact inspection selector');combined=combined.replace(intermediate_defs[n],inspect[n],1)
 private={n:inspect[n] for n in new_inspect};refinements=[]
 for name,alias in [('entry','publicinspect_legacy_entry'),('frame_valid','publicinspect_legacy_frame_valid')]:
  before=private[alias];old_header=('fn '+name+'(').encode();new_header=('fn '+alias+'(').encode();prior=intermediate_defs[name]
  need(prior.count(old_header)==1,'exact preceding entry declaration');after=prior.replace(old_header,new_header,1)
  need(after.replace(new_header,old_header,1)==prior,'entire preceding scalar64 dispatch inverse');need(before.replace(new_header,old_header,1)==base[name],'entire original inspection alias inverse')
  private[alias]=after;refinements.append(dict(name=alias,original_inspection=pin(before),composed=pin(after),complete_preceding_body=pin(prior),only_preceding_declaration_renamed=True))
 inspect_tail=b''.join(private[n] for n in new_inspect);combined+=inspect_tail;all_defs=B.parse_source(combined)['definitions'];need(len(all_defs)==3748,'complete composed function count')
 recovered=combined[:-len(inspect_tail)]
 for n in reversed(sorted(inspect_changed)):need(recovered.count(inspect[n])==1,'one whole inspection inverse');recovered=recovered.replace(inspect[n],intermediate_defs[n],1)
 need(recovered==intermediate,'whole F64-plus-scalar64 inverse');recovered=recovered[:-len(f64_tail)]
 for n in reversed(sorted(f64_changed)):need(recovered.count(f64[n])==1,'one whole F64 inverse');recovered=recovered.replace(f64[n],base[n],1)
 need(recovered==raw['scalar64'],'whole qualified scalar64 source inverse')
 for n,b in all_defs.items():C.check_function(n,b)
 slots=S.inspect_source(combined,B);a.output.mkdir(parents=True,exist_ok=False);(a.output/'functions').mkdir();(a.output/'aggregate.hepta').write_bytes(combined)
 for n in sorted(f64_changed|inspect_changed|set(new_f64)|set(new_inspect)):(a.output/'functions'/(n+'.hepta')).write_bytes(all_defs[n])
 report=dict(schema='heptatorch.combined-scalar64-f64-inspection-source.v1',status='PASS_COMPLETE_COMPOSED_SOURCE_ONLY',inputs={n:pin(b) for n,b in raw.items()},inspection_source=pin(inspected),source=pin(combined),functions=len(all_defs),unchanged_parent_functions=sum(all_defs[n]==base[n] for n in base),scalar_changed=sorted(scalar_changed),f64_changed=sorted(f64_changed),inspection_changed=sorted(inspect_changed),new_f64=new_f64,new_inspection=new_inspect,inspection_alias_refinements=refinements,whole_scalar64_source_inverse=True,whole_intermediate_source_inverse=True,original_inspection_graft_proof=inspection_proof,all_original_function_grammar_and_ssa_checks_executed=True,highest_ssa_slot=max(r['highest_ssa_slot'] for r in slots),inspection_storage_bytes_exported=False,wide_optimizer_step_implemented=False,native_executed=False,full_pytorch_rewrite_complete=False)
 (a.output/'composition.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('status','source','functions','unchanged_parent_functions','highest_ssa_slot')}))
if __name__=='__main__':main()
