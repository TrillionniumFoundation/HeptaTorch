#!/usr/bin/env python3
"""Check complete prepared source bindings without compiling or running C++."""
import ast,hashlib,importlib.util,json,resource,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={"ORIGINAL_REFERENCE_CONTROLLER.py":{"bytes":32618,"sha256":"2a77273e45521ca2cc3c1e623519c08857e90bf88c12b7ff5cdc64f835e6badd"},"ORIGINAL_REFERENCE_REPORT.json":{"bytes":23353,"sha256":"fe0f2b745b632c7d98f96d1930762d41375a70a12ec78da07f3f4f0e6b19b0b3"},"ORIGINAL_COMPILER_INPUTS.json":{"bytes":4273,"sha256":"7d1cdc3bcc8b2375d731558382838510072bef05bad91bb4bc8bdcf9710d861f"},"ORIGINAL_CPP_MAPPED_IMAGES.json":{"bytes":4160,"sha256":"252ee14891cc4a54a5c4fae084ac6f3b4aa9bdf4128aedd0aa1b176601801af1"},"ORIGINAL_COMPILE_STDOUT.txt":{"bytes":1530,"sha256":"b376eaaccbaa93817f980cc8d7ed2c2b10a0de88bf1c9469186cb1930a173e05"},"SOURCE_INPUTS.json":{"bytes":123491,"sha256":"82ed3db264be1fee5d6323321b485fcf6e66bc03e0fdb26d2e30aa86bb927519"},"TYPEMETA_FAILED_DEFAULT_ORACLE.cpp":{"bytes":7095,"sha256":"9ea1be4a826171f0275fc64dc2baf7b18148f9cc60993700a6f00edaf021fbce"},"FIXED_INPUTS.json":{"bytes":8589,"sha256":"e73aa3d19cb8f3e40976b921a3c30a342bc4ce97ac47efbd668a0957fad38348"},"READ_COMPLETE_OBSERVATIONS.py":{"bytes":8420,"sha256":"d249e7136a0877f44bddf19a2a51f6ba61137468e39a2863e9693873262d928a"},"OBSERVE_FIXED_TYPEMETA_FAILURE.py":{"bytes":27435,"sha256":"0cc934060777295575e1e37dac6b30c4095f1c14e36c25ea4306f106c36a4d23"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start=time.monotonic()
raw={n:(ROOT/n).read_bytes()for n in PINS}
for n,w in PINS.items():need(pin(raw[n])==w,'complete prepared input '+n)
trees={n:ast.parse(b)for n,b in raw.items()if n.endswith('.py')}
reader=importlib.util.module_from_spec(importlib.util.spec_from_file_location('prepared_reader',ROOT/'READ_COMPLETE_OBSERVATIONS.py'))
exec(compile(raw['READ_COMPLETE_OBSERVATIONS.py'],str(ROOT/'READ_COMPLETE_OBSERVATIONS.py'),'exec'),reader.__dict__)
spec,sources,names,code=reader.definitions(raw['FIXED_INPUTS.json'],raw['SOURCE_INPUTS.json'])
need(len(sources)==13 and len(names)==48 and code['UInt64']==29,'complete actual fixed direct source population')
t=trees['OBSERVE_FIXED_TYPEMETA_FAILURE.py'];main=next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='main')
flags=next(ast.literal_eval(n.value)for n in ast.walk(main)if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id=='flags'for a in n.targets))
need(len(flags)==10,'all original compiler discovery roles')
overrides=[]
for n in ast.walk(t):
 if isinstance(n,ast.Assign):
  for a in n.targets:
   if isinstance(a,ast.Attribute)and isinstance(a.value,ast.Name)and a.value.id=='O':overrides.append(a.attr)
need(overrides==['OUT','START','DEADLINE','written','process_rows'],'only explicit process-support configuration, no predicate or process replacement')
need(not any(isinstance(n,(ast.Import,ast.ImportFrom))and 'torch'in ast.unparse(n).lower()for n in t.body),'no Python Torch import')
need(spec['limits']['child_seconds']==1500 and spec['limits']['outer_seconds']==1800 and spec['limits']['MemoryMax']==4294967296 and spec['limits']['nice']==19,'exact original stage envelope')
need(spec['new_population']['failed_setters']==48 and spec['new_population']['post_failure_pairs']==3888,'new population only')
report=dict(schema='heptatorch.typemeta-failed-default.prepared-closure-preflight.v1',status='PASS_PREPARED_SOURCE_BINDINGS_ONLY',input_pins=PINS,source_definitions=13,ScalarType_names=names,
 original_discovery_roles=flags,original_process_support_configuration_overrides=overrides,elapsed_seconds=time.monotonic()-start,
 fixed_H_inputs_reobserved=False,wheel_extraction_executed=False,compiler_executed=False,Cpp_executed=False,Torch_executed=False,native_HIA_executed=False,
 actual_Cpp_positive_or_negative_controls_executed=False,aggregate_resource_admission=False,runtime_qualified=False)
b=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(ROOT/'PREPARATION_REPORT.json').write_bytes(b);need((ROOT/'PREPARATION_REPORT.json').read_bytes()==b,'complete report')
for n,w in PINS.items():need(pin((ROOT/n).read_bytes())==w,'all complete inputs unchanged')
signal.alarm(0);print(json.dumps({'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],'report':pin(b)}),flush=True)
