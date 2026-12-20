"""Complete-source helpers for the separate public scalar97 regression."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SOURCE={"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
APP="tests/main3908_exp_public48_v1"
APP_COMMON={"bytes":3791,"sha256":"b47734b600809793c12d5ce3ad1c6b8ba8192d870572d37a32eff812f0bf5cec"}

def need(value,reason):
    if not value:raise ValueError(reason)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def bootstrap(path,pin,name):
    path=path.absolute()
    need(path.resolve(strict=True)==path,"canonical fixed helper source")
    raw=path.read_bytes();need(identity(raw)==pin,"complete fixed helper source")
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"fixed helper unchanged through import")
    return value

def environment():
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
         "CPython3.12 -I -S -B with assertions")

def load(producer,contract_sha256,active=False):
    environment();producer=Path(producer).absolute()
    need(producer.resolve(strict=True)==producer,"canonical producer workspace")
    app=producer/APP
    G=bootstrap(app/"common.py",APP_COMMON,"exp_scalar_original_complete_common")
    raw,_=G.read(HERE/"contract.json")
    need(identity(raw)["sha256"]==contract_sha256,"whole externally pinned scalar contract")
    config=G.decode(raw)
    need(config["schema"]=="heptatorch.exp.public-scalar97-contract.v1"
         and config["source"]==SOURCE==G.SOURCE and config["case_count"]==97
         and config["native_image"] is None and config["all17site_qualification"] is False,
         "fixed separate scalar scope, never an inherited image or all-site qualification")
    inputs=G.Inputs();inputs.read(HERE/"contract.json",identity(raw))
    for name,pin in config["local_inputs"].items():inputs.read(G.relative(HERE,name),pin)
    app_raw=inputs.read(app/"contract.json",config["application_contract"])
    app_config=G.decode(app_raw)
    native_root=G.relative(producer,config["native_namespace"])
    native_raw=inputs.read(native_root/"contract.json",config["native_contract"])
    native=G.decode(native_raw)
    need(app_config["source"]==native["candidate"]==SOURCE
         and app_config["native_producer"]["contract"]==config["native_contract"]
         and app_config["native_producer"]["namespace"]==config["native_namespace"],
         "complete current application and native contracts meet at the same new source")
    need(native["functions"]==3908 and native["units"]==64 and native["cold_builds"]==2
         and native["expected_application_compiler_linker_children"]==130
         and native["current_fresh_linker_native_children"]==8,
         "all original complete-source and distinct compiler/linker populations")
    if active:
        need(config["execution_enabled"] is True and app_config["execution_enabled"] is True
             and native["native_execution_enabled"] is True,
             "separately reviewed scalar/application/native activation is mandatory")
    S=G.module(HERE/"scalar.py","exp_scalar_complete_saved_reader",config["local_inputs"]["scalar.py"])
    W=G.module(app/"original16/public_wire.py","exp_scalar_original_public_wire",config["public_wire"])
    fixture_raw=inputs.read(HERE/"scalar-fixtures.json",config["local_inputs"]["scalar-fixtures.json"])
    fixture=G.decode(fixture_raw);S.fixtures(fixture)
    need(S.SOURCE==fixture["source"]==SOURCE,"same complete current scalar fixture and reader")
    return {"producer":producer,"app":app,"G":G,"config":config,"config_raw":raw,
        "inputs":inputs,"app_config":app_config,"native":native,"native_root":native_root,
        "S":S,"W":W,"fixture":fixture,"fixture_raw":fixture_raw}

def save(G,path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(G.read(path)[0]==raw,"complete new evidence readback")
    return identity(raw)

def binding(env,base,upstream,gate,context):
    G=env["G"];c=env["config"]
    A=G.module(env["app"]/"build_admission.py","exp_scalar_original_build_admission",
               c["application_admission"])
    result=A.admit(env["producer"],gate,base,upstream,context,env["app_config"])
    need(result["schema"]=="heptatorch.main3908.exp.same-workspace-application-image-binding.v1"
         and result["status"]=="PASS_CURRENT3908_EXP_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"
         and result["source"]==SOURCE and result["native_producer_contract"]==c["native_contract"],
         "original complete64-object/source/Owner/ELF/stack/double-cold admission")
    need(result["runtime_compiler_linker_children"]==130 and result["fresh_linker_children"]==8
         and result["actual_ELF_relocation_rows_bound_per_cold"]==32729
         and result["strict_global_relocation_limit"]==32768
         and result["units_per_cold"]==64 and result["Owner_imports"]==21,
         "unchanged complete build limits before separate scalar regression")
    return result

def image(env,bound,side):
    G=env["G"];row=bound["images"][side]
    raw,fact=G.read(Path(row["path"]),row["identity"])
    need(fact["physical"]==row["physical"],"entire current image physical identity")
    return row,raw,fact
