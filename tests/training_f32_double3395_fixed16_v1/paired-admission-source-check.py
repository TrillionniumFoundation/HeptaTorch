"""Source-only checks. Never execute admit(), a producer, compiler, or native."""
import hashlib,json,sys
from pathlib import Path
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def run(source,path,cold_root,outer):
    scope=dict(__name__="double3395_admission_source_only",__file__=str(path))
    exec(compile(source,str(path),"exec",dont_inherit=True,optimize=0),scope)
    cold={name:(cold_root/name).read_bytes() for name in scope["COLD_FILES"]}
    for name,raw in cold.items():need(pin(raw)==scope["COLD_FILES"][name],"whole fixed cold source "+name)
    inverse=scope["_controller_inverse"](cold,pin,need)
    original=json.loads((outer/"report.json").read_bytes())
    build=json.loads((outer/"build/native-first/build.json").read_bytes())
    scope["_process"](original["process"],need,"actual outer",pid=True)
    for receipt in build["processes"]:scope["_process"](receipt,need,"actual native")
    need(build["limits"]==scope["LIMITS"] and build["units_planned"]==len(build["units"])==29 and len(build["processes"])==30,"all actual original limits and population")
    need([x["name"] for x in build["units"]]==["rng03"]+["doublef323395_"+str(i).zfill(2) for i in range(27)]+["owners"],"actual original unit order")
    old=json.loads(scope["OLD_CONFIG"].read_bytes())
    want=dict(old)
    want.update(output=str(outer/"build"),double_source_root="/tmp/HeptaTorch-f32-double3395-source-H-v1",double_completion_report="/tmp/HeptaTorch-f32-double3395-source-completion-H-v1/report.json",parent_native="/tmp/HeptaTorch-portable-f32-tanh-vjp-native-H-v1/native/build/native-first/heptatorch")
    need(want==json.loads((outer/"config.json").read_bytes()),"complete actual config inverse")
    start=json.loads((outer/"resource-start.json").read_bytes())
    need(start["profile"]==scope["RESOURCE_LIMITS"],"all original actual resource limits")
    controls=[]
    for key,value in [("started",False),("exit_code",1),("stdout_EOF",False),("stderr_EOF",False),("stderr_bytes",1),("pid",0),("forced_cleanup",True),("running_descendants_after_cleanup",[{"pid":1}])]:
        bad=dict(original["process"]);bad[key]=value
        try:scope["_process"](bad,need,"intentional corruption",pid=True)
        except ValueError:controls.append(dict(name=key,status="PASS_EXPECTED_REJECTION"))
        else:raise ValueError("accepted corruption "+key)
    bad=dict(cold)
    bad["run.py"]=bad["run.py"].replace(b"'--prefix','doublef323395'",b"'--prefix','doublef323396'",1)
    try:scope["_controller_inverse"](bad,pin,need)
    except ValueError:controls.append(dict(name="whole-controller-one-byte-drift",status="PASS_EXPECTED_REJECTION"))
    else:raise ValueError("accepted controller drift")
    return dict(schema="heptatorch.f32-double3395.paired-reader-source-check.v1",
        status="PASS_COMPLETE_SYNTAX_INVERSE_AND_ACTUAL_RECEIPT_SCHEMA",source=pin(source),
        full_original_controller_inverse=inverse,original_source_files_checked=9,
        actual_native_process_receipts_checked=30,actual_outer_process_checked=True,
        actual_all_limits_and_unit_order_checked=True,actual_config_whole_inverse_checked=True,
        corruption_controls=controls,actual_full_paired_admission_executed=False,
        producer_compiler_native_or_Torch_executed=False)
if __name__=="__main__":
    payload=json.load(sys.stdin)
    out=Path("/tmp/HeptaTorch-double3395-paired-admission-source-v1")
    out.mkdir(exist_ok=False)
    source=payload["source"].encode()
    need(pin(source)==payload["source_pin"],"whole requested reader")
    path=out/"paired_admission.py"
    with path.open("xb") as f:f.write(source)
    result=run(source,path,Path("/tmp/HeptaTorch-f32-double3395-native-H-v1/controller"),Path("/tmp/HeptaTorch-f32-double3395-native-H-v1"))
    raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    with (out/"report.json").open("xb") as f:f.write(raw)
    print(json.dumps(dict(status=result["status"],report=pin(raw),source=pin(source),controls=len(result["corruption_controls"]))))
