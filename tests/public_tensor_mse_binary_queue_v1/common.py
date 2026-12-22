"""Thin exact custody adapter. Original physical and process readers remain unchanged."""
import hashlib
import json
import sys
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CONTRACT=ROOT/"tools/public_tensor_mse_binary_queue_v1/diagnostic.json"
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

COMPLETE_JSON_PARTS_SCHEMA="heptatorch.complete-json-physical-parts.v1"
COMPLETE_JSON_PARTS_RECEIPT="heptatorch.complete-json-physical-parts-receipt.v1"
COMPLETE_JSON_MEMBER_CAP=1<<24
COMPLETE_JSON_PART_BYTES=1<<20

def verify_complete_json_parts(path,receipt,raw):
    """Verify every original byte against bounded physical members, without a lossy projection."""
    path=Path(path).absolute()
    need(type(raw) is bytes and type(receipt) is dict
         and set(receipt)=={"schema","logical_identity","manifest"}
         and receipt["schema"]==COMPLETE_JSON_PARTS_RECEIPT
         and receipt["logical_identity"]==identity(raw),
         "complete logical JSON identity and exact parts receipt")
    fact=receipt["manifest"]
    need(type(fact) is dict and set(fact)=={"path","identity","physical"}
         and fact["path"]==str(path) and set(fact["physical"])==set(FIELDS)
         and type(fact["identity"].get("bytes")) is int
         and 0<fact["identity"]["bytes"]<=COMPLETE_JSON_MEMBER_CAP,
         "one complete bounded manifest and original physical fields")
    manifest_raw,actual=whole(path,fact["identity"])
    need(actual==fact and fact["physical"]["st_nlink"]==1,
         "complete manifest physical identity is unchanged")
    manifest=decode(manifest_raw)
    need(encode(manifest)==manifest_raw and type(manifest) is dict
         and set(manifest)=={"schema","logical_name","logical_identity","member_cap_bytes",
                            "part_bytes","parts"}
         and manifest["schema"]==COMPLETE_JSON_PARTS_SCHEMA
         and manifest["logical_name"]==path.name
         and manifest["logical_identity"]==identity(raw)
         and type(manifest["member_cap_bytes"]) is int
         and manifest["member_cap_bytes"]==COMPLETE_JSON_MEMBER_CAP
         and type(manifest["part_bytes"]) is int
         and manifest["part_bytes"]==COMPLETE_JSON_PART_BYTES,
         "entire exact JSON manifest, logical identity and unchanged member bound")
    rows=manifest["parts"]
    need(type(rows) is list and len(rows)==(len(raw)+COMPLETE_JSON_PART_BYTES-1)//COMPLETE_JSON_PART_BYTES
         and len(rows)>0,"all and only complete logical JSON parts")
    directory=path.with_name(path.name+".parts")
    need(directory.resolve(strict=True)==directory and directory.is_dir()
         and not directory.is_symlink(),"canonical separate complete parts directory")
    expected_names={"%06d.bin"%index for index in range(len(rows))}
    need({item.name for item in directory.iterdir()}==expected_names,
         "no missing or undeclared physical JSON part")
    offset=0
    for index,row in enumerate(rows):
        filename="%06d.bin"%index
        need(type(row) is dict and set(row)=={"ordinal","offset","file"}
             and type(row["ordinal"]) is int and row["ordinal"]==index
             and type(row["offset"]) is int and row["offset"]==offset,
             "ordered unique contiguous whole JSON parts")
        part=directory/filename;part_fact=row["file"]
        size=min(COMPLETE_JSON_PART_BYTES,len(raw)-offset)
        need(type(part_fact) is dict and set(part_fact)=={"path","identity","physical"}
             and part_fact["path"]==str(part) and set(part_fact["physical"])==set(FIELDS)
             and type(part_fact["identity"].get("bytes")) is int
             and part_fact["identity"]["bytes"]==size
             and 0<size<=COMPLETE_JSON_PART_BYTES<=COMPLETE_JSON_MEMBER_CAP,
             "one exact part path, byte extent and original member cap")
        piece,current=whole(part,part_fact["identity"])
        need(current==part_fact and part_fact["physical"]["st_nlink"]==1
             and piece==raw[offset:offset+size],
             "every original logical byte and all seven physical fields match")
        offset+=size
    need(offset==len(raw),"complete original JSON reaches its exact final byte")
    need(whole(path,fact["identity"])[1]==fact
         and {item.name for item in directory.iterdir()}==expected_names,
         "complete manifest and part population remain unchanged after readback")
    for row in rows:
        current=Path(row["file"]["path"]).lstat()
        need(all(getattr(current,key)==row["file"]["physical"][key] for key in FIELDS),
             "every complete part retains all original physical fields after readback")
    return receipt

def write_complete_json_parts(path,value,progress):
    """Keep the complete encoded value; the named JSON file is an explicit physical-parts manifest."""
    path=Path(path).absolute()
    need(type(progress) is dict and not progress,"fresh caller-retained complete-storage progress")
    progress.update(status="ENCODING_COMPLETE_ORIGINAL_JSON",logical_path=str(path),
                    complete_parts=[])
    raw=encode(value)
    progress.update(status="CREATING_COMPLETE_PARTS",logical_identity=identity(raw),
                    member_cap_bytes=COMPLETE_JSON_MEMBER_CAP,part_bytes=COMPLETE_JSON_PART_BYTES)
    need(path.resolve()==path and not path.exists() and not path.is_symlink(),
         "fresh canonical complete JSON manifest; no overwrite or resume")
    path.parent.mkdir(parents=True,exist_ok=True)
    directory=path.with_name(path.name+".parts")
    need(not directory.exists() and not directory.is_symlink(),
         "fresh independent complete JSON parts directory")
    directory.mkdir()
    rows=[]
    for index,offset in enumerate(range(0,len(raw),COMPLETE_JSON_PART_BYTES)):
        part=directory/("%06d.bin"%index)
        progress["pending_part"]=dict(ordinal=index,offset=offset,path=str(part))
        piece=raw[offset:offset+COMPLETE_JSON_PART_BYTES]
        need(0<len(piece)<=COMPLETE_JSON_PART_BYTES<=COMPLETE_JSON_MEMBER_CAP,
             "every complete physical member retains the original16MiB cap")
        fact=B.write_bytes(part,piece)
        need(fact["physical"]["st_nlink"]==1,"new complete part has one physical link")
        row=dict(ordinal=index,offset=offset,file=fact)
        rows.append(row);progress["complete_parts"].append(row)
        del progress["pending_part"]
    manifest=dict(schema=COMPLETE_JSON_PARTS_SCHEMA,logical_name=path.name,
        logical_identity=identity(raw),member_cap_bytes=COMPLETE_JSON_MEMBER_CAP,
        part_bytes=COMPLETE_JSON_PART_BYTES,parts=rows)
    progress["status"]="WRITING_COMPLETE_MANIFEST"
    manifest_fact=write(path,manifest)
    progress["complete_manifest"]=manifest_fact
    receipt=dict(schema=COMPLETE_JSON_PARTS_RECEIPT,logical_identity=identity(raw),
                 manifest=manifest_fact)
    verify_complete_json_parts(path,receipt,raw)
    progress["status"]="COMPLETE_EXACT_JSON_PARTS_READ_BACK"
    return receipt

def declaration(d):
    need(d["schema"]=="heptatorch.mse-binary-queue.actual-diagnostic.v1"
         and d["status"]=="BOUND_SOURCE_NOT_EXECUTED" and d["pending_image"] is False
         and d["actual_native_qualification"] is None and d["actual_Torch_qualification"] is None
         and d["population"]==20 and d["comparisons"]==40 and d["processes"]==4
         and d["original126_replaced"] is False and d["original_sub12_replaced"] is False
         and d["original_sub18_replaced"] is False,"bound independent diagnostic, never a pending image")
    need(d["timeouts"]==dict(source=600,native=600,reference=600),
         "unchanged source/native/reference process ceilings")
    need(d["native_contract"]["path"]!=d["native_template"]["path"]
         and all(d["native_contract"]["path"] not in d[group] for group in ("production_files","basis_files")),
         "mutable current native contract is never an immutable SOURCE input")

def sources(diagnostic_sha,reference=False):
    environment(torch=reference)
    inputs=Inputs();draw=inputs.read(CONTRACT)
    need(identity(draw)["sha256"]==diagnostic_sha,"entire explicit MSE binary20 diagnostic identity")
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
    components={}
    need(type(d["function_components"]) is list and len(d["function_components"])==2,
         "two independent complete actual function components")
    for pin in d["function_components"]:
        component=decode(inputs.read(relative(ROOT,pin["path"]),pin))
        need(pin["path"] not in components,"distinct finite function component paths")
        components[pin["path"]]=component
    queue_path="tools/current_runtime/main3908_mse_binary_queue_v1/component-inline.json"
    sub_path="tools/current_runtime/main3908_f64_sub_one_sided_v1/component.json"
    need(set(components)=={queue_path,sub_path},"only the two frozen MSE/binary components")
    queue,sub=components[queue_path],components[sub_path]
    need(queue["schema"]=="heptatorch.mse-f64-binary-queue.complete-inline-function-component.v1"
         and len(queue["replacements"])==4 and queue["additions"]==[]
         and sub["schema"]=="heptatorch.f64-sub-one-sided.complete-function-component.v1"
         and len(sub["complete_replacements"])==3 and sub["added_functions"]==[],
         "seven existing functions, with no new numerical backend")
    expected={row["name"]:(queue_path,row) for row in queue["replacements"]}
    for row in sub["complete_replacements"]:
        need(row["name"] not in expected,"distinct actual finite operator functions")
        expected[row["name"]]=(sub_path,row)
    need(len(expected)==7 and len(d["required_functions"])==7
         and {row["name"] for row in d["required_functions"]}==set(expected),
         "all seven complete actual function obligations")
    for row in d["required_functions"]:
        pin=row["unit"];body=inputs.read(relative(ROOT,pin["path"]),pin)
        need(any(item==pin for item in source["complete_units"]),"complete current physical unit binding")
        piece=body[row["start"]:row["end"]]
        component_path,wanted=expected[row["name"]]
        need(row["component_path"]==component_path
             and identity(piece)=={k:row["function"][k] for k in ("bytes","sha256")}
             and piece.decode("utf-8","strict")==wanted["complete_after"],
             "entire actual function range and exact frozen component afterimage")
    row=d["unchanged_saved_check"];pin=row["unit"]
    body=inputs.read(relative(ROOT,pin["path"]),pin)
    piece=body[row["start"]:row["end"]]
    need(row["name"]=="f64binaryad_saved_check"
         and any(item==pin for item in source["complete_units"])
         and identity(piece)=={k:row["function"][k] for k in ("bytes","sha256")}
         and piece.decode("utf-8","strict")==sub["unchanged_saved_check"]["complete_body"],
         "entire unchanged actual Saved selector is separately bound")
    need(inputs.read(ROOT/BASE_PATH,BASE_PIN)==(ROOT/BASE_PATH).read_bytes()
         and inputs.read(ROOT/PROCESS_PATH,PROCESS_PIN)==(ROOT/PROCESS_PATH).read_bytes(),
         "both complete unchanged custody programs participate")
    return dict(producer=ROOT,inputs=inputs,config=c,contract=identity(raw),
        contract_sha256=d["typed_gate_contract"]["sha256"],diagnostic=d,
        diagnostic_identity=identity(draw),diagnostic_sha256=diagnostic_sha,G=B)

def diagnostic_modules(env):
    result=dependencies(env)
    for name in ("observer","readback","reference_profile"):
        pin=env["diagnostic"]["module_roles"][name]
        result[name]=module(env,ROOT/pin["path"],"independent_mse_binary_queue_"+name)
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
