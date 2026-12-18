import hashlib,json,sys,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=ROOT/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
out=ROOT/'actual-generator-functions-v1'
if out.exists():raise ValueError('fresh source-only output')
out.mkdir()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
files=[p for p in (ROOT/'repository').rglob('*') if p.is_file() and p.suffix in ('.py','.json')]
before={str(p):pin(p.read_bytes()) for p in files}
raw=(P/'derive.py').read_bytes()
m=types.ModuleType('actual_derived_materializer_generator');m.__file__=str(P/'derive.py')
exec(compile(raw,str(P/'derive.py'),'exec',dont_inherit=True,optimize=0),m.__dict__)
old=P/'basis/c755/repository/tools/current_runtime/f64_factory3485_original35_materializer_v1/prepare_execution.py'
current,proof=m.derive_prepare_execution(old.read_bytes())
if current!=(P/'prepare_execution.py').read_bytes():raise ValueError('actual full generator function output')
interface,interfaceproof=m.derive_profile_interface()
if interface!=(P/'profile_interface.py').read_bytes():raise ValueError('actual unchanged profile-interface generator')
generator,generatorproof=m.derive_generator_bridge()
if generator!=(P/'generator_bridge.py').read_bytes():raise ValueError('actual unchanged Generator bridge generator')
after={str(p):pin(p.read_bytes()) for p in files}
if after!=before:raise ValueError('entire projected source input byte population changed')
report=dict(status='PASS_ACTUAL_COMPLETE_MATERIALIZER_GENERATOR_FUNCTIONS_ONLY',
            python=sys.version,actual_complete_functions=['derive_prepare_execution','derive_profile_interface','derive_generator_bridge'],
            explicit_projection_file_count=len(before),all_projected_input_bytes_unchanged=True,
            inputs_before=before,inputs_after=after,
            complete_c755_to_current_materializer=proof,
            complete_unchanged_profile_interface=interfaceproof,
            complete_unchanged_generator_bridge=generatorproof,
            all475_dependency_gate_executed=False,all500_deployment_gate_executed=False,
            actual_cold_profile_admitted=False,original206_materialized=False,original221_inputs_materialized=False,
            original33_source_gates_passed=False,native_executed=False,Torch_executed=False,full_original35_qualified=False)
(out/'report.json').write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
(out/'prepare_execution.py').write_bytes(current)
print(json.dumps({'status':report['status'],'complete_generator_output':pin(current),'projected_files':len(before)},sort_keys=True),flush=True)
