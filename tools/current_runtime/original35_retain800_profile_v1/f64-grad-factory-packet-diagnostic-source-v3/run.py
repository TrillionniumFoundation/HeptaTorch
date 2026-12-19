"""Execute and replay the entire old19 control session on one explicit successor.

This diagnostic consumes the already complete failed execution's strict
references. It does not claim the full1124/1175 qualification. The actual
new packet function is loaded whole from the separately admitted C3 source.
All common observer implementations are full-byte equal in C2 and C3.
"""
import argparse,ast,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v2/candidate')
NEW=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
FAILED=Path('/tmp/HeptaTorch-original35-retain800-ai395-original-F64-execution-v1/actual-v1')
GATE=Path('/tmp/HeptaTorch-original35-ai395-f64-grad-factory-integration-source-v1/actual-v1/original33/report.json')
SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def dump(p,v):
 with p.open('x')as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--expected-source-lock-sha256',required=True);parser.add_argument('--expected-constructor-reference-sha256',required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'exact original isolated CPython3.12.16')
 lockraw=(HERE/'source-lock.json').read_bytes();need(sha(lockraw)==args.expected_source_lock_sha256,'whole diagnostic source lock')
 lock=json.loads(lockraw);need({p.name for p in HERE.iterdir()if p.is_file()}==set(lock['files'])|{'source-lock.json'},'whole declared diagnostic source population')
 for rel,want in lock['files'].items():
  p=HERE/rel;b=p.read_bytes();need(len(b)==want['bytes']and sha(b)==want['sha256']and stat.S_IMODE(p.stat().st_mode)==want['mode'],'whole source byte and mode')
 oldraw=(OLD/'tests/f64_view/run.py').read_bytes();need(oldraw==(HERE/'basis-run.py').read_bytes()and sha(oldraw)=='5fdea1144a95fb057684c5bc636b3f3330278bb46aba952b36195f048f63e0ce','whole original executor and references reader')
 sys.path.insert(0,str(OLD/'tests'))
 previous=load(OLD/'tests/f64_view/run.py',oldraw,'packet_original_executor')
 need(Path(previous.native.__file__).resolve()==OLD/'tests/f64_view/native.py','original common observer module, not a namespace substitution')
 inputs=previous.Inputs()
 for p in sorted(HERE.iterdir()):
  if p.is_file():inputs.bind(p)
 inputs.bind(OLD/'tests/f64_view/run.py',sha(oldraw))
 failedraw=inputs.bind(FAILED/'native/report.json','192766e921645ed3f7a8523564c3a93596ded655e408d5d331d870f7b7544d3f');failed=json.loads(failedraw)
 need(failed['cases']==1124 and failed['native_sessions']==1175 and failed['failures']==['packet-controls']and failed['status']=='FAIL','whole original actual failure, with no inherited native qualification')
 gate=json.loads(inputs.bind(GATE,'76fa560287cbb47466654c8f1502f5782f9ac400112906c7b92df2a3bcada92b'))
 need(gate['status']=='PASS_SOURCE_ADMISSION_ONLY'and gate['failures']==[]and len(gate['stages'])==33 and gate['source_sha256']==SOURCE and gate['native_sha256']==IMAGE,'all original source gates on the actual new candidate')
 original,families,plans=previous.references(FAILED/'native/reference',FAILED/'native/reference-execution',inputs)
 oldplan=next(p for p in plans if p[0]=='packet-controls')
 need(len(plans)==1175 and oldplan[1]is previous.native.packet_controls and len(oldplan[2])==1 and oldplan[3]is original,'one exact unchanged original packet case and entire old reference plan census')
 need(inputs.bind(OLD/'tests/f64_view/native.py')==(HERE/'basis-native.py').read_bytes(),'complete original previous packet observer')
 sys.path.append(str(NEW/'tests'))
 # The two immutable references were produced in different physical roots.
 # Keep the old reader's original custody module bound to its original root.
 # Future imports for the new namespace get the complete identical C3 module,
 # so its __file__ identity is the real helper recorded by the new producer.
 old_custody=sys.modules['pinned_reference_custody']
 old_custody_path=Path(old_custody.__file__).resolve()
 new_custody_path=NEW/'tests/pinned_reference_custody.py'
 old_custody_raw=inputs.bind(old_custody_path)
 new_custody_raw=inputs.bind(new_custody_path)
 need(old_custody_path==OLD/'tests/pinned_reference_custody.py'and old_custody_raw==new_custody_raw and sha(new_custody_raw)=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e','entire original custody implementation byte-identical in both actual physical roots')
 sys.modules['pinned_reference_custody']=load(new_custody_path,new_custody_raw,'pinned_reference_custody')
 constructor_reader=previous.module(NEW/'tests/f64_grad_factory_control/reader.py','packet_new_constructor_reference',inputs.bind)
 constructor_helper=previous.module(NEW/'tests/f64_grad_factory_control/native.py','packet_new_constructor_helper',inputs.bind)
 constructor=constructor_reader.read_locator(NEW,inputs)
 need(constructor['report_sha256']==args.expected_constructor_reference_sha256,'same complete independent actual new Torch reference')
 sourceproof=constructor_helper.admit(inputs)
 reference=dict(original,f64_grad_factory_reference=constructor,f64_grad_factory_source_admission=sourceproof,f64_grad_factory_helper=constructor_helper)
 currentraw=inputs.bind(NEW/'tests/f64_view/native.py')
 need(currentraw==(HERE/'current-native.py').read_bytes()and sha(currentraw)=='a7dc46b110fae32971ea6ed23d944fb17d3700b78798684da97ddc92cc313fd9','the exact complete separately frozen new packet body')
 current=previous.module(NEW/'tests/f64_view/native.py','f64_view.packet_entire_current_native',inputs.bind)
 shared={}
 for name,mod in tuple(sys.modules.items()):
  spelling=getattr(mod,'__file__',None)
  if not spelling:continue
  p=Path(spelling).resolve()
  try:relative=p.relative_to(OLD)
  except ValueError:continue
  if p.suffix!='.py' or not p.is_file():continue
  b=inputs.bind(p);other=inputs.bind(NEW/relative)
  if relative.as_posix()=='tests/f64_view/native.py':
   need(b==(HERE/'basis-native.py').read_bytes()and other==currentraw,'original common native primitives, new complete packet function loaded separately')
   a=next(x for x in ast.parse(b).body if isinstance(x,ast.ClassDef)and x.name=='OwnerModel')
   z=next(x for x in ast.parse(other).body if isinstance(x,ast.ClassDef)and x.name=='OwnerModel')
   need(b''.join(b.splitlines(keepends=True)[a.lineno-1:a.end_lineno])==b''.join(other.splitlines(keepends=True)[z.lineno-1:z.end_lineno]),'whole common original owner class identical')
  else:need(b==other,'every actually imported common observer byte identical in both frozen candidates: '+str(relative))
  shared[name]=dict(path=str(p),candidate_path=str(NEW/relative),bytes=len(b),sha256=sha(b),current_sha256=sha(other))
 runtimepath=NEW/'tools/current_runtime/successor_admission/runtime.py';runtime=previous.module(runtimepath,'packet_actual_new_source_runtime',inputs.bind)
 profile=runtime.profile(inputs.bind);build=Path(profile['build_directory']);runtime.bind_actual_build(build,inputs)
 need(profile['source_sha256']==SOURCE and profile['native_sha256']==IMAGE,'complete admitted same retained800 native image')
 wire=previous.native.load_wire(OLD,inputs.bind)
 out=args.output.absolute();need(out.resolve()==out and not out.exists(),'fresh independent native packet output');out.mkdir(parents=True)
 plan=('packet-controls',current.packet_controls,oldplan[2],reference)
 saved=previous.execute_plan(build,out,plan,wire,inputs,False)
 replay=previous.execute_plan(build,out,plan,wire,inputs,True)
 passed=saved['status']=='PASS'and replay==saved
 if passed:
  need(saved['result']['controls']==19 and saved['result']['retained_original_refusals']==14 and saved['result']['explicit_successful_F64_requires_grad_factory']==1,'all19 slots, including exactly one explicit constructor successor')
  need(saved['result']['half_control_successors']['census']==dict(frames=102,owner_reads=87,mapping_reads=4),'whole predeclared physical trace, including all later original assertions')
 inputs.recheck()
 report=dict(schema='heptatorch.original35.f64-grad-factory-packet-preflight.v1',status='PASS_COMPLETE19_PACKET_AND_RAW_REPLAY_ONLY'if passed else'FAIL_COMPLETE19_PACKET_PREFLIGHT',native=saved,replay=replay,complete_raw_physical_replay=replay==saved,original_failed_execution_sha256=sha(failedraw),source_gate_sha256='76fa560287cbb47466654c8f1502f5782f9ac400112906c7b92df2a3bcada92b',constructor_reference_sha256=constructor['report_sha256'],actual_source_admission=sourceproof,source_sha256=SOURCE,native_sha256=IMAGE,shared_complete_source_bindings=shared,complete_original_custody_roots=dict(previous=str(old_custody_path),current=str(new_custody_path),whole_implementation_sha256=sha(new_custody_raw),all_original_predicates_preserved=True),inputs=inputs.records,all_inputs_unchanged=True,native_executed=True,Torch_executed_here=False,original1124_and1175_numeric_qualification=False,old_status5_refusal_counted_as_pass=False,full_project_status='HOLD',full_pytorch_rewrite_complete=False)
 dump(out/'report.json',report);print(json.dumps(dict(status=report['status'],native_status=saved['status'],error=saved.get('error'),finish=saved.get('finish'),raw_replay=replay==saved)),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
