"""Thin exact custody adapter. Original physical and process readers remain unchanged."""
import hashlib
import json
import sys
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CONTRACT=ROOT/"tools/public_tensor_cumsum_typed_training3997_v1/contract.json"
BASE_PATH="tests/public_tensor_training_main3908_v1/common.py"
BASE_PIN={"bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"}
PROCESS_PATH="tests/main3908_cumsum_autograd_f32_v1/forward224/common.py"
PROCESS_PIN={"bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"}

def boot(relative,pin,label):
    path=ROOT/relative;raw=path.read_bytes()
    if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=pin:
        raise ValueError("complete fixed original custody source "+relative)
    value=types.ModuleType(label);value.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    if path.read_bytes()!=raw:
        raise ValueError("original custody source changed during import")
    return value

B=boot(BASE_PATH,BASE_PIN,"typed_cumsum_original_physical_custody")
F=boot(PROCESS_PATH,PROCESS_PIN,"typed_cumsum_original_process_custody")
need,identity,encode,decode,whole,relative,FIELDS,error=(
    B.need,B.identity,B.encode,B.decode,B.whole,B.relative,B.FIELDS,B.error)
canonical,environment,check_process=F.canonical,F.environment,F.check_process

class Inputs(B.Inputs):
    def read(self,path,expected=None):
        if type(expected) is str:
            raw=super().read(path)
            need(identity(raw)["sha256"]==expected,"whole original input SHA256")
            return raw
        return super().read(path,expected)
    bind=read
    def finish(self):
        return self.recheck()

def write(path,value):
    raw=encode(value)
    need(len(raw)<=1<<24,"complete new record retains original16MiB member cap")
    return B.write_bytes(path,raw)

def save(path,value):
    return write(path,value)

def bounded_save(env,path,value):
    return write(path,value)

def sources(contract_sha,reference=False):
    environment(torch=reference)
    inputs=Inputs();raw=inputs.read(CONTRACT)
    need(identity(raw)["sha256"]==contract_sha,"exact new finite SOURCE contract")
    c=decode(raw)
    need(c["schema"]=="heptatorch.cumsum-typed3997.gate-source-contract.v1"
         and c["actual_native_qualification"] is None and c["actual_Torch_qualification"] is None
         and c["current_image_binding"] is None and c["old_image_qualification_transferred"] is False
         and c["population"]==dict(legacy30=30,typed92=92,F64_new=80,F32_new=12,expected_refusals=4),
         "SOURCE contract does not invent an image or an actual result")
    for group in ("production_files","basis_files"):
        for path,pin in c[group].items():
            inputs.read(relative(ROOT,path),pin)
    need(inputs.read(ROOT/BASE_PATH,BASE_PIN)==(ROOT/BASE_PATH).read_bytes()
         and inputs.read(ROOT/PROCESS_PATH,PROCESS_PIN)==(ROOT/PROCESS_PATH).read_bytes(),
         "both complete unchanged custody programs participate")
    return dict(producer=ROOT,inputs=inputs,config=c,contract=identity(raw),
                contract_sha256=contract_sha,G=B)

def module(env,path,name):
    path=Path(path).absolute()
    role=path.relative_to(ROOT).as_posix()
    pins=dict(env["config"]["basis_files"],**env["config"]["production_files"])
    need(role in pins,"only a complete source-bound module may load: "+role)
    prior=sys.modules.get("common")
    # Existing private_reference explicitly imports its C adapter; no original function is rewritten.
    sys.modules["common"]=sys.modules[__name__]
    try:
        return env["inputs"].module(path,pins[role],name)
    finally:
        if prior is None:
            del sys.modules["common"]
        else:
            sys.modules["common"]=prior

def dependencies(env):
    c=env["config"];result={}
    for name,pin in c["module_roles"].items():
        if name=="old_actions":
            continue
        result[name]=module(env,ROOT/pin["path"],"typed_cumsum_"+name)
    need("population" not in sys.modules,"old action dependency has one explicit source scope")
    sys.modules["population"]=result["old_population"]
    try:
        pin=c["module_roles"]["old_actions"]
        result["old_actions"]=module(env,ROOT/pin["path"],"typed_cumsum_old_actions")
    finally:
        del sys.modules["population"]
    return result

def process_intent(env,directory,argv,timeout):
    return write(Path(directory)/"intent.json",dict(argv=list(map(str,argv)),
        cwd=str(ROOT),timeout_seconds=timeout,
        environment={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}))

def recorded_inputs(env,rows):
    need(type(rows) is dict and rows,"complete original input custody")
    for path,fact in rows.items():
        need(whole(path,fact["identity"])[1]==fact,"all seven original physical input fields")
        env["inputs"].read(path,fact["identity"])
