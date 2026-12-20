"""Complete-source helpers for the bounded remaining13 public regression."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SOURCE={"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
NS="tests/main3908_exp_callers13_v1"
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

def environment(reference=False):
    need(sys.version_info[:2]==(3,12) and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__,"CPython3.12 -B with assertions")
    if reference:
        need(not sys.flags.isolated and not sys.flags.no_site and not sys.flags.ignore_environment
             and not sys.flags.no_user_site,"original private-reference -B flags")
    else:
        need(sys.flags.isolated and sys.flags.no_site,"SOURCE/native reader -I -S -B flags")

class BoundInputs:
    def __init__(self,G):
        self.G=G;self.inner=G.Inputs();self.rows=self.inner.facts
    def bind(self,path,pin=None):
        raw=self.inner.read(path,pin if isinstance(pin,dict) else None)
        if isinstance(pin,str):
            need(identity(raw)["sha256"]==pin,"complete original SHA input "+str(path))
        return raw
    read=bind
    def finish(self):
        return self.inner.finish()

def enabled(config):
    need(config["execution_enabled"] is True,"separate reviewed remaining13 activation is required")

def write(path,raw):
    need(isinstance(raw,bytes),"whole original bytes for evidence copy")
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"complete immutable evidence byte readback")
    return identity(raw)

def decode(raw):
    return json.loads(raw)

def load(producer,contract_sha256,active=False,reference=False):
    environment(reference);producer=Path(producer).absolute()
    need(producer.resolve(strict=True)==producer and HERE==producer/NS,"canonical exact producer namespace")
    app=producer/APP
    G=bootstrap(app/"common.py",APP_COMMON,"remaining13_original_complete_common")
    raw,_=G.read(HERE/"contract.json")
    need(identity(raw)["sha256"]==contract_sha256,"whole externally pinned remaining13 contract")
    config=G.decode(raw)
    need(config["schema"]=="heptatorch.main3908.exp.remaining13-contract.v1"
         and config["source"]==SOURCE==G.SOURCE
         and config["lowrank_cases"]==108 and config["rankn_cases"]==16
         and config["remaining_direct_caller_sites"]==13
         and config["native_image"] is None and config["all17site_qualification"] is False,
         "separate bounded13 scope; no inherited image/full-suite qualification")
    inputs=BoundInputs(G);inputs.bind(HERE/"contract.json",identity(raw))
    for name,pin in config["local_inputs"].items():
        inputs.bind(G.relative(HERE,name),pin)
    for name,pin in config["original_inputs"].items():
        inputs.bind(G.relative(producer,name),pin)
    app_raw=inputs.bind(app/"contract.json",config["application_contract"]);app_config=G.decode(app_raw)
    native_root=G.relative(producer,config["native_namespace"])
    native_raw=inputs.bind(native_root/"contract.json",config["native_contract"]);native=G.decode(native_raw)
    need(app_config["source"]==native["candidate"]==SOURCE
         and app_config["native_producer"]["contract"]==config["native_contract"]
         and app_config["native_producer"]["namespace"]==config["native_namespace"],
         "complete application/native contracts meet at the same current source")
    need(native["functions"]==3908 and native["units"]==64 and native["cold_builds"]==2
         and native["expected_application_compiler_linker_children"]==130
         and native["current_fresh_linker_native_children"]==8,"original distinct build process populations")
    if active:
        enabled(config)
        need(app_config["execution_enabled"] is True and native["native_execution_enabled"] is True,
             "separately reviewed application/native activations remain mandatory")
    M=G.module(HERE/"model.py","remaining13_complete_literal_model",config["local_inputs"]["model.py"])
    fixture_raw=inputs.bind(HERE/"cases.json",config["local_inputs"]["cases.json"])
    fixture=G.decode(fixture_raw);M.cases(fixture)
    need(fixture["source"]==SOURCE,"exact current source in literal fixture")
    rankn_raw=inputs.bind(HERE/"rankn-native/cases.json",config["local_inputs"]["rankn-native/cases.json"])
    rankn=G.decode(rankn_raw)
    need(identity(rankn_raw)=={k:fixture["rankn_original16"][k] for k in ("bytes","sha256")}
         and rankn["schema"]=="heptatorch.rankn-nonleaf-f32.literal-probes.v1"
         and len(rankn["cases"])==16,"entire unchanged rank-N original16")
    need({(r["rank"],r["unary_operation"],r["order"],r["backward_opcode"]) for r in rankn["cases"]}==
         {(r,u,d,b) for r in (5,64) for u in (14,15) for d in ("prefix","suffix") for b in (57,58)},
         "all original rank-N combinations; eight sigmoid and eight tanh")
    return dict(producer=producer,app=app,G=G,config=config,config_raw=raw,inputs=inputs,
                app_config=app_config,native=native,native_root=native_root,
                M=M,fixture=fixture,fixture_raw=fixture_raw,rankn=rankn,rankn_raw=rankn_raw)

def save(G,path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(G.read(path)[0]==raw,"complete new evidence readback")
    return identity(raw)

def binding(env,base,upstream,gate,context):
    G=env["G"];c=env["config"]
    A=G.module(env["app"]/"build_admission.py","remaining13_original_build_admission",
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
         "unchanged complete build limits before bounded remaining13 regression")
    return result

def image(env,bound,side):
    G=env["G"];row=bound["images"][side]
    raw,fact=G.read(Path(row["path"]),row["identity"])
    need(fact["physical"]==row["physical"],"entire current image physical identity")
    return row,raw,fact
