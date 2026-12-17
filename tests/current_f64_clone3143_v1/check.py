#!/usr/bin/env python3
"""Check complete source inverses and real CLI wiring without executing HIA or Torch."""
import argparse,ast,hashlib,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding,adapter,paired_readback,derive

def ast_functions(text):
 return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}

def complete_population(population,lock,captured):
 path=ROOT/adapter.POPULATIONS[population]
 original=captured[path/'binding.py']
 old='def bind(binary,build_report,parent_source):'
 new='def standalone_original_bind(binary,build_report,parent_source):'
 binding.need(original.decode().count(old)==1 and new not in original.decode(),'one entire original binding entry')
 specialized=original.decode().replace(old,new,1)+adapter._BIND_TAIL
 binding.need(specialized[:-len(adapter._BIND_TAIL)].replace(new,old,1).encode()==original,'whole original standalone binding recovered')
 compile(specialized,str(path/'binding.py')+':check','exec',dont_inherit=True,optimize=0)
 base=ROOT/'tests/f64_clone_autograd_smoke_v1/run.py'
 effective=captured[base].decode();inherited=None
 if population=='chain':
  wrapper=captured[path/'run.py']
  declarations=[n for n in ast.parse(wrapper).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_edits' for t in n.targets)]
  binding.need(len(declarations)==1,'whole chain driver edit declaration')
  edits=ast.literal_eval(declarations[0].value)
  effective,inherited=derive.apply(captured[base],edits,'complete original two-to-twelve driver specialization')
 first=effective.index('def capture_sources(output):\n');last=effective.index('\ndef transport(native):\n',first)
 old_capture=effective[first:last]
 binding.need(effective.count(old_capture)==1 and adapter._CAPTURE not in effective,'one entire original capture block')
 modified=effective[:first]+adapter._CAPTURE+effective[last:]
 binding.need(modified.replace(adapter._CAPTURE,old_capture,1)==effective,'whole numerical driver inverse')
 before,after=ast_functions(effective),ast_functions(modified)
 binding.need(set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'capture_sources','check_sources'},'only physical source capture definitions differ')
 compile(modified,str(path/'run.py')+':check','exec',dont_inherit=True,optimize=0)
 return dict(original_binding=derive.pin(original),complete_binding_effective=derive.pin(specialized.encode()),
  original_effective_driver=derive.pin(effective.encode()),complete_current_driver=derive.pin(modified.encode()),
  whole_binding_inverse=True,whole_numerical_driver_inverse=True,only_capture_definitions_change=True,
  complete_original_chain_specialization=inherited,
  unchanged_full_sources={str(p.relative_to(ROOT)):derive.pin(captured[p]) for p in captured if p.parent==path})

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original source checks')
 a.output.mkdir(parents=True,exist_ok=False)
 spec=binding.source_spec();lock,captured=adapter.fixed()
 all_paths=set(binding.source_paths())|{ROOT/name for name in spec['complete_composition_producers']}
 before={str(p):binding.identity(p) for p in sorted(all_paths)}
 for name,pin in spec['complete_composition_producers'].items():binding.need(binding.identity(ROOT/name)==pin,'complete new physical composer/build basis')
 populations={name:complete_population(name,lock,captured) for name in ('single','chain')}
 binding.need((lock['original_single_cases'],lock['original_chain_cases'],lock['original_total_backward'],lock['original_total_allocated_prefix_rollbacks'])==(2,12,42,150),'full original population and all controls')
 for pth in binding.source_paths():
  if pth.suffix=='.py':compile(binding.read(pth),str(pth),'exec',dont_inherit=True,optimize=0)
 controls=[]
 # Exact pins, complete transformations and all old Model bytes are guarded;
 # controls alter independent in-memory inputs and never touch frozen sources.
 original=ROOT/'tests/f64_clone_autograd_smoke_v1/model.py';raw=binding.read(original)
 for label,changed in [('truncated_model',raw[:-1]),('extra_model_byte',raw+b'\n')]:
  binding.need(derive.pin(changed)!=spec['original_sources'][str(original.relative_to(ROOT))],label+' must fail whole original pin')
  controls.append(dict(name=label,rejected=True,changed=derive.pin(changed),expected=derive.pin(raw)))
 for label,proof in [('binding_forward_count',binding.BINDING_DERIVATION),('paired_forward_count',paired_readback.DERIVATION['complete_current_reader_inverse'])]:
  first=proof['edits'][0];source=('x'+first['before']).encode();bad=[(first['before'],first['after'],first['count']+1)]
  try:derive.apply(source,bad,label)
  except ValueError:controls.append(dict(name=label,rejected=True))
  else:raise ValueError('corrupted full-source edit unexpectedly accepted')
 helps=[]
 for name in ('single.py','chain.py','observe_build.py'):
  start=time.monotonic();argv=[sys.executable,'-I','-S','-B',str(HERE/name),'--help']
  result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
  binding.save(a.output/(name+'.process.json'),dict(argv=argv,exit_code=result.returncode,elapsed=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout=derive.pin(result.stdout),stderr=derive.pin(result.stderr)))
  (a.output/(name+'.stdout')).write_bytes(result.stdout);(a.output/(name+'.stderr')).write_bytes(result.stderr)
  binding.need(result.returncode==0 and not result.stderr and b'--parent3125' in result.stdout,'real complete candidate CLI wiring: '+name)
  helps.append(dict(entry=name,exit_code=result.returncode,stdout=derive.pin(result.stdout),stderr=derive.pin(result.stderr)))
 after={path:binding.identity(path) for path in before};binding.need(before==after,'entire physical producer bytes before and after')
 report=dict(schema='heptatorch.current3143.clone.complete-source-check.v1',status='PASS_SOURCE_INVERSES_AND_ACTUAL_HELP_ONLY',
  complete_inputs=before,inputs_unchanged=True,original_binding_derivation=binding.BINDING_DERIVATION,
  complete_pair_reader_derivation=paired_readback.DERIVATION,whole_adapter_derivation=adapter.SOURCE_DERIVATION,
  populations=populations,negative_controls=controls,actual_help=helps,
  cases=14,backward_calls=42,prefix_rollbacks=150,actual_build_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification=False)
 binding.save(a.output/'report.json',report)
 print(json.dumps(dict(status=report['status'],sources=len(before),cases=14,backward_calls=42,prefix_rollbacks=150,negative_controls=len(controls),actual_help=len(helps))),flush=True)
if __name__=='__main__':main()
