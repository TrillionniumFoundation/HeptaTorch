"""Strict same-workspace inputs for complete Half and separate current F64 regressions."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
NS="tools/current_runtime/main3908_half_exhaustive_v1"
APP="tests/main3908_exp_public48_v1"
SOURCE={"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
APP_COMMON={"bytes":3791,"sha256":"b47734b600809793c12d5ce3ad1c6b8ba8192d870572d37a32eff812f0bf5cec"}
PARENT858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREDECESSOR861="9eb22be0b23ccd48b3c98a66982232111a5c2384182f870951b8fb1acd98f0ae"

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
    need(config["execution_enabled"] is True,"separate reviewed complete Half/current F64 activation required")

def load(producer,contract_sha256,active=False,torch=False):
    environment(torch);producer=Path(producer).absolute()
    need(producer.resolve(strict=True)==producer and HERE==producer/NS,"canonical standalone namespace")
    G=bootstrap(producer/APP/"common.py",APP_COMMON,"half_current_original_app_common")
    inputs=Inputs(G);raw=inputs.bind(HERE/"contract.json",contract_sha256);c=decode(raw)
    need(c["schema"]=="heptatorch.main3908.complete-half-current-f64.contract.v1"
         and c["source"]==SOURCE==G.SOURCE
         and c["historical_parent_source_sha256"]==PARENT858
         and c["historical_predecessor_source_sha256"]==PREDECESSOR861
         and c["historical_refusals_per_family"]==72
         and c["complete_encoding_population"]==65536
         and c["original_AD597_qualified"] is False
         and c["current_native_image"] is None,"separate declared historical and current scopes")
    for role,pin in c["local_inputs"].items():inputs.bind(G.relative(HERE,role),pin)
    for role,pin in c["original_inputs"].items():inputs.bind(G.relative(producer,role),pin)
    app_raw=inputs.bind(producer/APP/"contract.json",c["application_contract"]);app=decode(app_raw)
    native_root=G.relative(producer,c["native_namespace"])
    native=decode(inputs.bind(native_root/"contract.json",c["native_contract"]))
    need(app["source"]==native["candidate"]==SOURCE
         and app["native_producer"]["contract"]==c["native_contract"]
         and app["native_producer"]["namespace"]==c["native_namespace"]
         and native["units"]==64 and native["functions"]==3908
         and native["expected_application_compiler_linker_children"]==130
         and native["current_fresh_linker_native_children"]==8,"unaltered current complete producer contracts")
    if active:
        enabled(c)
        need(app["execution_enabled"] is True and native["native_execution_enabled"] is True,
             "original current native/application source receipts and activations")
    return dict(producer=producer,G=G,inputs=inputs,config=c,app_config=app,native=native)

def module(env,path,name):
    path=Path(path)
    if path.is_relative_to(HERE):pin=env["config"]["local_inputs"][path.relative_to(HERE).as_posix()]
    else:pin=env["config"]["original_inputs"][path.relative_to(env["producer"]).as_posix()]
    env["inputs"].bind(path,pin)
    return env["G"].module(path,name,pin)

def binding(env,gate,base,upstream,context):
    A=module(env,env["producer"]/APP/"build_admission.py","half_current_original64_admission")
    bound=A.admit(env["producer"],gate,base,upstream,context,env["app_config"])
    need(bound["schema"]=="heptatorch.main3908.exp.same-workspace-application-image-binding.v1"
         and bound["status"]=="PASS_CURRENT3908_EXP_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"
         and bound["source"]==SOURCE and bound["native_producer_contract"]==env["config"]["native_contract"]
         and bound["units_per_cold"]==64 and bound["Owner_imports"]==21
         and bound["actual_ELF_relocation_rows_bound_per_cold"]==32729
         and bound["strict_global_relocation_limit"]==32768
         and bound["runtime_compiler_linker_children"]==130 and bound["fresh_linker_children"]==8,
         "entire original current cold/source/tool/ELF/stack proof without old16 envelope")
    return bound

def current_provider(env,bound):
    builds={}
    for side in ("a","b"):
        image=bound["images"][side];directory=Path(image["path"]).parent
        raw,fact=env["G"].read(Path(image["path"]),image["identity"])
        need(fact["physical"]==image["physical"],"current admitted image physical identity")
        built=decode(env["inputs"].bind(directory/"build.json",image["complete_build_report"]))
        need(canonical(built)==canonical(bound["complete_build_reports"][side])
             and built["source_sha256"]==SOURCE["sha256"] and built["native_sha256"]==identity(raw)["sha256"]
             and len(built["units"])==64,"whole actual current build report")
        need(identity(env["inputs"].bind(directory/"runtime.hepta"))==SOURCE,"same whole current runtime")
        builds[directory]=built
    def admit(directory):
        need(Path(directory).resolve(strict=True) in builds,"only original admitted current A/B directories")
        root=Path(directory).resolve(strict=True);built=builds[root]
        need(canonical(decode(env["inputs"].bind(root/"build.json")))==canonical(built),
             "current build unchanged at the original observer boundary")
        return built,dict(complete_same_image_admission=bound,current_build_path=str(root))
    def source(parent,raw):
        need(identity(parent)["sha256"]==PARENT858 and identity(raw)==SOURCE,
             "historical parent and complete current source have distinct fixed identities")
        return dict(profile="current-exp3908",source=SOURCE,complete_same_image_admission=bound,
                    historical_parent_sha256=PARENT858,old16_build_admission_not_used=True)
    return source,admit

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
