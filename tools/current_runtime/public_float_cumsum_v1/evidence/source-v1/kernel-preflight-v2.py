import importlib.util,json,hashlib,time
from pathlib import Path
root=Path("/tmp/HeptaTorch-public-float-cumsum3604-source-v1/repository/tools/current_runtime/public_float_cumsum_v1")
start=time.monotonic()
for p in root.rglob("*.py"):
    compile(p.read_bytes(),str(p),"exec")
spec=importlib.util.spec_from_file_location("cumsum_compose",root/"compose.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
inputs=m.source_inputs()
C=m.module("basis-call-checker.py");S=m.module("basis-source-checker.py");A=m.module("basis-ssa-slot-checker.py");B=m.module("basis-dense-builder.py")
raw=inputs["kernels.hepta"]
funcs=C.functions(raw.decode())
envelope=b"hia-asm.v1 hepta.hia.program.v8 cumsum_source_check\n"+raw
dense=B.parse_source(envelope)
assert set(funcs)==m.NEW|{m.TARGET} and len(funcs)==dense["functions"]==10
assert {name:body.decode() for name,body in dense["definitions"].items()}==funcs
highest=0
for name,body in funcs.items():
    S.check_function(name,body.encode())
    slot=A.highest_slot(body.encode());assert slot<=2047;highest=max(highest,slot)
report={"schema":"heptatorch.public-float-cumsum3604.kernel-source.v1","status":"PASS_TEN_KERNEL_SOURCE_ONLY","functions":10,"highest_SSA_slot":highest,"strict_original_parser":True,"parser_test_envelope":"hia-asm.v1 hepta.hia.program.v8 cumsum_source_check\\n","raw_kernel_source_unchanged":True,"whole_parent_composition_executed":False,"native_compilation_executed":False,"numerical_tests_executed":False,"elapsed_seconds":time.monotonic()-start,"inputs":{n:m.pin(v) for n,v in inputs.items()}}
out=root/"evidence/actual-Primary-kernel-source-v2";out.mkdir(parents=True,exist_ok=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k!="inputs"},sort_keys=True))
