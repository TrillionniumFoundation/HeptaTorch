"""Current64 admission for every original public-cumsum224 specification."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
NS="tests/main3908_cumsum_autograd_f32_v1/forward224"
APP="tests/main3908_exp_public48_v1"
SOURCE={"bytes":12854953,"sha256":"27a929976c4eebd2a1d07f437c145411bd76b477b642164515b6039fe9640791"}
APP_COMMON={"bytes":3791,"sha256":"b47734b600809793c12d5ce3ad1c6b8ba8192d870572d37a32eff812f0bf5cec"}

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def decode(raw):
    def pairs(items):
        out={}
        for key,value in items:
            need(key not in out,"duplicate JSON field")
            out[key]=value
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda token:(_ for _ in ()).throw(ValueError(token)))

def write(path,raw):
    need(isinstance(raw,bytes),"whole immutable bytes")
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,"entire output readback")
    return identity(raw)

def save(path,value):
    return write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

def bootstrap(path,pin,name):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path,"canonical complete module path")
    raw=path.read_bytes();need(identity(raw)==pin,"fixed bootstrap module")
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"module unchanged through compile")
    return value

def environment(torch=False):
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"original isolated CPython3.12 -B with assertions")
    need(bool(sys.flags.no_site) is (not torch),"explicit original native/source versus private Torch interpreter")

class Inputs:
    def __init__(self,G):
        self.G=G;self.inner=G.Inputs();self.rows=self.inner.facts
    def bind(self,path,pin=None):
        raw=self.inner.read(Path(path),pin if isinstance(pin,dict) else None)
        if isinstance(pin,str):need(identity(raw)["sha256"]==pin,"complete original input SHA")
        return raw
    read=bind
    def finish(self):return self.inner.finish()
    recheck=finish

def enabled(config):
    need(config["execution_enabled"] is True,"exact current cumsum224 execution contract required")

def load(producer,contract_sha256,active=False,torch=False):
    environment(torch);producer=Path(producer).absolute()
    need(producer.resolve(strict=True)==producer and HERE==producer/NS,"canonical independent candidate-forward224 namespace")
    G=bootstrap(producer/APP/"common.py",APP_COMMON,"cumsum_ad_forward224_original_physical_common")
    inputs=Inputs(G);raw=inputs.bind(HERE/"contract.json",contract_sha256);c=decode(raw)
    need(c["schema"]=="heptatorch.main3908.cumsum-autograd-f32.forward224-contract.v1"
         and c["source"]==SOURCE and G.SOURCE==c["parent_source"]
         and c["population_counts"]==dict(cases=224,cumsum_calls=224,accepted=212,axis_errors=12,
            input_elements=2364,reference_snapshots=660)
         and c["historical_population_identity_recreated"] is False
         and c["historical_reference_result_reused_for_current_values"] is False
         and c["current_native_image"] is None
         and c["comparison"]==dict(exact_logical_words=True,all_public_metadata=True,
             input_and_RNG_unchanged=True,fresh_Tensor_Storage_Version=True,
             result_survives_input_release=True,axis_errors=12),
         "all original224 cases, exact numerical/Owner predicates, explicit candidate source")
    for role,pin in c["local_inputs"].items():inputs.bind(G.relative(HERE,role),pin)
    for role,pin in c["original_inputs"].items():inputs.bind(G.relative(producer,role),pin)
    for role,pin in c["recovered_inputs"].items():inputs.bind(G.relative(producer,role),pin)
    app=decode(inputs.bind(producer/APP/"contract.json",c["application_contract"]))
    native_root=G.relative(producer,c["native_namespace"])
    native=decode(inputs.bind(native_root/"contract.json",c["native_contract"]))
    need(app["source"]==c["parent_source"] and native["candidate"]==SOURCE
         and native["units"]==64 and native["functions"]==3912
         and native["expected_application_compiler_linker_children"]==130
         and native["original_parent_fresh_linker_children"]==8
         and native["predicted_external_calls"]==32760
         and native["probe64"]["external_calls"]==32767
         and native["strict_external_limit"]==native["probe64"]["strict_external_limit"]==32768,
         "candidate64 main and probe source/tool/ELF/stack boundary; original physical helper stays parent-owned")
    need(c["native_gate_activation"]["native_contract"]==c["native_contract"]
         and c["native_gate_activation"]["same_job_complete_cumsum224_SOURCE_required"] is True
         and c["native_gate_activation"]["candidate_full_build_admission_required"] is True
         and c["native_gate_activation"]["historical_numerical_qualification_inherited"] is False,
         "mandatory fresh original224 source and complete candidate admission")
    if active:
        enabled(c)
        need(native["native_execution_enabled"] is True,"exact candidate activation, no alternative bool accepted")
    return dict(producer=producer,G=G,inputs=inputs,config=c,app_config=app,native=native)

def module(env,path,name):
    path=Path(path)
    if path.is_relative_to(HERE):pin=env["config"]["local_inputs"][path.relative_to(HERE).as_posix()]
    else:pin=env["config"]["original_inputs"][path.relative_to(env["producer"]).as_posix()]
    env["inputs"].bind(path,pin)
    return env["G"].module(path,name,pin)

def binding(env,gate,base,upstream,context):
    path=env["producer"]/env["config"]["native_namespace"]/"read.py"
    reader=module(env,path,"cumsum_ad_forward224_complete_candidate_reader")
    raw=reader.verify_completed(env["producer"],Path(gate),env["config"]["native_contract"])
    need(raw["status"]=="PASS_COMPLETE_CANDIDATE_SOURCE_TOOL_ELF_STACK_DOUBLE_COLD_ONLY"
         and raw["source"]==SOURCE and raw["whole_cold_products_compared"]==132
         and raw["fresh_runtime_children"]==130 and raw["parent_fresh_linker_children"]==8
         and raw["additional_probe_compiler_children"]==2
         and raw["actual_ELF_relocation_rows_per_cold"]==32760
         and raw["actual_probe_ELF_rows_per_side"]==32767
         and raw["original_strict_global_relocation_limit"]==32768
         and raw["all_source_call_sites"]==43627 and raw["numeric_qualified"] is False
         and raw["complete_result"]["context"]==context
         and raw["complete_result"]["paths"]["base"]==str(base)
         and raw["complete_result"]["paths"]["upstream"]==str(upstream)
         and raw["complete_result"]["paths"]["output"]==str(gate),
         "whole candidate both-cold ELF/stack/tool/process proof and exact actual context")
    images={}
    for side,item in raw["images"].items():
        fact=item["physical"]
        need({k:fact[k] for k in ("bytes","sha256")}==item["identity"],"complete flat image identity")
        images[side]=dict(path=item["path"],identity=item["identity"],physical=fact["stat"],
                          complete_original_fact=fact)
    need(set(images)=={"a","b"},"both complete candidate cold images")
    return dict(schema="heptatorch.main3908.cumsum-autograd-f32.forward224-image-binding.v1",
        status="PASS_CANDIDATE_COMPLETE_SOURCE_TOOL_ELF_STACK_BINDING_ONLY",
        source=SOURCE,native=raw["native"],images=images,complete_candidate_admission=raw,
        native_producer_contract=env["config"]["native_contract"],units_per_cold=64,
        runtime_compiler_linker_children=130,fresh_linker_children=8,
        actual_ELF_relocation_rows_bound_per_cold=32760,actual_probe_ELF_rows_per_side=32767,
        strict_global_relocation_limit=32768,current_numeric_qualification=False)


def check_process(env,directory,row,argv,timeout,cwd):
    raw=env["inputs"].bind(directory/"runner.json");saved=decode(raw)
    intent=decode(env["inputs"].bind(directory/"intent.json"))
    need(intent["argv"]==list(map(str,argv)) and intent["cwd"]==str(cwd)
         and intent["timeout_seconds"]==timeout and intent["environment"]==
         {"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"},"complete original pre-spawn intent")
    need(canonical(saved)==canonical(row) and saved["argv"]==list(map(str,argv))
         and saved["timeout_seconds"]==timeout
         and saved["started"] is True and saved["exit_code"]==0
         and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
         and not saved["forced_cleanup"] and not saved.get("timed_out")
         and not saved.get("execution_error") and not saved.get("error")
         and saved["cleanup_errors"]==[] and saved["running_descendants_after_cleanup"]==[]
         and saved["terminated_process_groups"]==[],"complete original normal process/EOF/cleanup")
    for channel in ("stdout","stderr"):
        data=env["inputs"].bind(directory/("runner."+channel),
            dict(bytes=saved[channel+"_bytes"],sha256=saved[channel+"_sha256"]))
        if channel=="stderr":need(data==b"","complete strict empty stderr")
    return saved

def error(error):
    import traceback
    return dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
