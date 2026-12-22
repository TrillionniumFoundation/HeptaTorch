"""Thin exact custody adapter. Original physical and process readers remain unchanged."""
import hashlib
import json
import sys
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CONTRACT=ROOT/"tools/public_tensor_f64_sub_v1/diagnostic.json"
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

def declaration(d):
    need(d["schema"]=="heptatorch.f64-sub.actual-diagnostic.v1"
         and d["status"]=="BOUND_SOURCE_NOT_EXECUTED" and d["pending_image"] is False
         and d["actual_native_qualification"] is None and d["actual_Torch_qualification"] is None
         and d["population"]==12 and d["comparisons"]==24 and d["processes"]==4
         and d["original126_replaced"] is False,"bound independent diagnostic, never a pending image")
    need(d["timeouts"]==dict(source=600,native=600,reference=600),
         "unchanged source/native/reference process ceilings")
    need(d["native_contract"]["path"]!=d["native_template"]["path"]
         and all(d["native_contract"]["path"] not in d[group] for group in ("production_files","basis_files")),
         "mutable current native contract is never an immutable SOURCE input")
    function_successor_declaration(d)

ORIGINAL_SUB_COMPONENT={"path":"tools/current_runtime/main3908_f64_sub_ad_v1/component.json","blob_sha":"cd1cb0e33b6ac898bd43c072846ae65db486b068","bytes":186106,"sha256":"ec1117f567c5b7f28b7864bbdfdf16befcfd173257741bca951d908c7e8fe633"}
ONE_SIDED_SUB_SUCCESSOR={"path":"tools/current_runtime/main3908_f64_sub_one_sided_v1/component.json","blob_sha":"fb303923f73a38ce1d8b566a8cbd8b3c2711afa0","bytes":237355,"sha256":"6f7b28ec1f982cc3a21ba62e2c6b7736d5255a6f0ec793f5ac6689817d65ab0b"}
SUB_FUNCTION_NAMES=("binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward")
SUB_SUCCESSOR_NAMES=("binary","f64binaryad_node_valid","f64binaryad_backward")

def function_successor_declaration(d):
    need(d.get("component")==ORIGINAL_SUB_COMPONENT
         and d.get("function_successor")==ONE_SIDED_SUB_SUCCESSOR,
         "the original four functions and exact independent successor are separately fixed")
    need(d.get("function_bridge")==dict(schema="heptatorch.f64-sub.original-function-bridge.v1",
        original_functions=4,successor_functions=3,literal_edits=7,unchanged_saved_check=True),
         "complete four-function obligations with exactly three successors and seven edits")

def function_source_identity(text):
    need(type(text) is str and text.isascii(),"complete ASCII HIA function text")
    raw=text.encode("ascii")
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                **identity(raw))

def sub12_function_bridge(component,successor):
    need(type(component) is dict
         and component.get("schema")=="heptatorch.f64-sub.complete-component.v1"
         and type(component.get("added_functions")) is int and component["added_functions"]==0,
         "complete original zero-addition subtraction component")
    old_rows=component.get("complete_replacements")
    need(type(old_rows) is list and [row.get("name") for row in old_rows]==list(SUB_FUNCTION_NAMES),
         "all four original subtraction functions in their fixed order")
    need(type(successor) is dict
         and successor.get("schema")=="heptatorch.f64-sub-one-sided.complete-function-component.v1"
         and successor.get("added_functions")==[]
         and successor.get("changed_functions")==list(SUB_SUCCESSOR_NAMES),
         "only the three independently fixed one-sided successors and no added function")
    new_rows=successor.get("complete_replacements")
    need(type(new_rows) is list and [row.get("name") for row in new_rows]==list(SUB_SUCCESSOR_NAMES),
         "complete unique successor function order")
    old={row["name"]:row for row in old_rows}
    newer={row["name"]:row for row in new_rows}
    current=[];total_edits=0
    for name in SUB_FUNCTION_NAMES:
        original=old[name];before=original["complete_after"]
        need(before.startswith("fn "+name+"(") and before.endswith("\nend\n")
             and function_source_identity(before)==original["after_identity"],
             "entire original subtraction obligation "+name)
        if name not in newer:
            saved=successor["unchanged_saved_check"]
            need(name=="f64binaryad_saved_check"
                 and saved["complete_body"]==before and saved["identity"]==original["after_identity"],
                 "the fourth Saved checker remains completely unchanged")
            after=before;after_identity=original["after_identity"]
        else:
            row=newer[name]
            need(row["complete_before"]==row["complete_inverse"]==before
                 and row["before_identity"]==original["after_identity"],
                 "whole successor beforeimage and inverse equal the original obligation "+name)
            after=row["complete_after"];after_identity=row["after_identity"]
            need(after.startswith("fn "+name+"(") and after.endswith("\nend\n")
                 and function_source_identity(after)==after_identity,
                 "whole current successor function and exact identity "+name)
            edits=row["literal_edits"]
            need(type(edits) is list and len(edits)=={"binary":2,"f64binaryad_node_valid":2,
                 "f64binaryad_backward":3}[name],"exact per-function successor edit population "+name)
            forward=before
            for edit in edits:
                left,right=edit["before"],edit["after"]
                need(type(left) is str and type(right) is str and left and right
                     and forward.count(left)==1,"unique complete forward edit "+name)
                forward=forward.replace(left,right,1)
            need(forward==after,"all complete ordered edits produce the actual current body "+name)
            inverse=after
            for edit in reversed(edits):
                need(inverse.count(edit["after"])==1,"unique complete inverse edit "+name)
                inverse=inverse.replace(edit["after"],edit["before"],1)
            need(inverse==row["complete_inverse"]==before,
                 "all ordered inverse edits restore the entire original body "+name)
            total_edits+=len(edits)
        current.append(dict(name=name,complete_current=after,current_identity=after_identity,
                            original_identity=original["after_identity"]))
    need(total_edits==7,"exactly seven complete successor edits across three original functions")
    return current


def sources(diagnostic_sha,reference=False):
    environment(torch=reference)
    inputs=Inputs();draw=inputs.read(CONTRACT)
    need(identity(draw)["sha256"]==diagnostic_sha,"entire explicit sub12 diagnostic identity")
    d=decode(draw)
    declaration(d)
    for group in ("production_files","basis_files"):
        for path,pin in d[group].items():
            inputs.read(relative(ROOT,path),pin)
    pin=d["typed_gate_contract"];raw=inputs.read(relative(ROOT,pin["path"]),pin);c=decode(raw)
    need(c["schema"]=="heptatorch.cumsum-typed3997.gate-source-contract.v1"
         and c["actual_native_qualification"] is None and c["actual_Torch_qualification"] is None
         and c["current_image_binding"] is None and c["old_image_qualification_transferred"] is False
         and c["population"]==dict(legacy30=30,typed92=92,F64_new=80,F32_new=12,expected_refusals=4),
         "unchanged typed126 SOURCE contract is a dependency, not this population")
    for group in ("production_files","basis_files"):
        for path,pin in c[group].items():
            inputs.read(relative(ROOT,path),pin)
    need(d["timeouts"]==c["timeouts"]==dict(source=600,native=600,reference=600),
         "all original process ceilings remain exactly600 seconds")
    for role in ("public_installation_contract","source_contract","native_template","image_binding"):
        pin=d[role];value=decode(inputs.read(relative(ROOT,pin["path"]),pin))
        if role=="public_installation_contract":
            public=value
        elif role=="source_contract":
            source=value
        elif role=="native_template":
            native=value
        else:
            binding=value
    need(public["candidate_source"]==source["source"]==native["candidate_source"]==d["candidate_source"],
         "same exact source for public, source and immutable native template")
    need(binding["public_contract"]==d["public_installation_contract"]
         and binding["source_contract"]==d["source_contract"]
         and binding["native_contract"]==d["native_contract"]
         and c["required_current_image"]["source_contract"]==d["source_contract"]
         and c["required_current_image"]["native_contract"]==d["native_contract"],
         "original typed image binding agrees with this diagnostic's exact image")
    need(d["native_template"]==public["native_template"]
         and public["native_contract"]==d["native_contract"],
         "mutable active contract is excluded from immutable SOURCE reads")
    component=decode(inputs.read(relative(ROOT,d["component"]["path"]),d["component"]))
    successor=decode(inputs.read(relative(ROOT,d["function_successor"]["path"]),d["function_successor"]))
    bridge=sub12_function_bridge(component,successor)
    changed=component["complete_replacements"]
    need(len(changed)==4 and len(d["required_functions"])==4
         and {x["name"] for x in changed}=={x["name"] for x in d["required_functions"]}
         and component["added_functions"]==0,"exact original four sub functions")
    for row in d["required_functions"]:
        pin=row["unit"];body=inputs.read(relative(ROOT,pin["path"]),pin)
        need(any(item==pin for item in source["complete_units"]),"complete current physical unit binding")
        piece=body[row["start"]:row["end"]]
        need(identity(piece)=={k:row["function"][k] for k in ("bytes","sha256")},
             "entire actual function range and bytes")
        wanted=next(x for x in bridge if x["name"]==row["name"])
        current=piece.decode("utf-8","strict")
        need(current==wanted["complete_current"]
             and function_source_identity(current)==row["function"]==wanted["current_identity"]
             and row["original_function"]==wanted["original_identity"],
             "complete actual subtraction body and its whole original function obligation")
    need(inputs.read(ROOT/BASE_PATH,BASE_PIN)==(ROOT/BASE_PATH).read_bytes()
         and inputs.read(ROOT/PROCESS_PATH,PROCESS_PIN)==(ROOT/PROCESS_PATH).read_bytes(),
         "both complete unchanged custody programs participate")
    return dict(producer=ROOT,inputs=inputs,config=c,contract=identity(raw),
        contract_sha256=d["typed_gate_contract"]["sha256"],diagnostic=d,
        diagnostic_identity=identity(draw),diagnostic_sha256=diagnostic_sha,G=B)

def diagnostic_modules(env):
    result=dependencies(env)
    for name in ("sub","readback"):
        pin=env["diagnostic"]["module_roles"][name]
        result[name]=module(env,ROOT/pin["path"],"independent_f64_sub_"+name)
    return result

def admit(env,M,installation):
    d=env["diagnostic"];pin=d["image_binding"]
    image=M["image"].load(sys.modules[__name__],env,ROOT/pin["path"],pin["sha256"],installation)
    need(image["candidate_source"]==d["candidate_source"]
         and image["installation"]["source_contract"]=={k:d["public_installation_contract"][k] for k in ("bytes","sha256")},
         "unchanged original image admission binds this public installation")
    return image

def module_source_pins(env):
    pins={}
    for origin in ("config","diagnostic"):
        for group in ("basis_files","production_files"):
            source_map=env[origin][group]
            need(type(source_map) is dict,"complete module source map")
            for source_path,pin in source_map.items():
                need(type(source_path) is str and source_path,"explicit module source path")
                relative(ROOT,source_path)
                need(type(pin) is dict and type(pin.get("bytes")) is int
                     and pin["bytes"]>=0,"complete nonnegative module source size")
                for field,width in (("sha256",64),("blob_sha",40)):
                    if field=="sha256" or field in pin:
                        value=pin.get(field)
                        need(type(value) is str and len(value)==width
                             and all(char in "0123456789abcdef" for char in value),
                             "complete module source "+field)
                need("path" not in pin or pin["path"]==source_path,
                     "module source pin path equals its map key")
                if "name" in pin:
                    need(type(pin["name"]) is str and pin["name"],
                         "explicit module source name")
                candidate=dict(pin,path=source_path)
                if source_path in pins:
                    previous=pins[source_path]
                    for field,value in candidate.items():
                        need(field not in previous
                             or (type(previous[field]) is type(value) and previous[field]==value),
                             "no conflicting independent source identity: "+source_path+" "+field)
                    previous.update(candidate)
                else:
                    pins[source_path]=candidate
    return pins

def module(env,path,name):
    requested_path=Path(path).absolute()
    role=requested_path.relative_to(ROOT).as_posix()
    pins=module_source_pins(env)
    need(role in pins,"only a complete source-bound module may load: "+role)
    prior=sys.modules.get("common")
    # Existing private_reference explicitly imports its C adapter; no original function is rewritten.
    sys.modules["common"]=sys.modules[__name__]
    try:
        return env["inputs"].module(requested_path,pins[role],name)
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
