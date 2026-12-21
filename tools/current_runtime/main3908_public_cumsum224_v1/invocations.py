"""Exact argv and prior-process joins for the new complete224 workflow."""
from pathlib import Path
import sys
import common as C

SCHEMA="heptatorch.main3908.public-cumsum224.current64-invocation.v1"
BASE_ENVIRONMENT={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}

def core():
    return [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B"]

def read(env,records):
    records=Path(records).absolute()
    C.need(records.resolve(strict=True)==records,"canonical whole cumsum224 attempt directory")
    raw=env["inputs"].bind(records/"invocation.json");value=C.decode(raw)
    C.need(value["schema"]==SCHEMA and value["source"]==C.SOURCE
           and value["contract_sha256"]==C.identity(env["inputs"].bind(C.HERE/"contract.json"))["sha256"]
           and value["paths"]["producer"]==str(env["producer"]) and value["paths"]["output"]==str(records)
           and value["new_independent_current64_attempt"] is True
           and value["historical_numeric_result_reused"] is False,"exact distinct cumsum224 invocation")
    paths=value["paths"]
    C.need(set(paths)=={"producer","gate","base","upstream","reference_preparation","output"},
           "all complete invocation path roles")
    for role,path in paths.items():
        p=Path(path)
        C.need(p.is_absolute() and p.resolve(strict=True)==p,"canonical cumsum224 prerequisite "+role)
    C.need(type(value["context"]) is dict,"entire original outer context")
    return value,C.identity(raw)

def source_argv(env,records):
    return core()+[str(C.HERE/"check_source.py"),"--producer-root",str(env["producer"]),
        "--contract-sha256",C.identity(env["inputs"].bind(C.HERE/"contract.json"))["sha256"],
        "--output",str(Path(records)/"source-check")]

def reference_argv(env,records,private):
    return [private["python"],"-I","-B",str(C.HERE/"reference.py"),
        "--producer-root",str(env["producer"]),"--source-report",str(Path(records)/"source-check/report.json"),
        "--output",str(Path(records)/"reference"),"--contract-sha256",
        C.identity(env["inputs"].bind(C.HERE/"contract.json"))["sha256"]]

def native_argv(env,records,side):
    C.need(side in ("a","b"),"exact current cold side")
    return core()+[str(C.HERE/"native.py"),"--producer-root",str(env["producer"]),
        "--attempt-root",str(records),"--side",side,"--contract-sha256",
        C.identity(env["inputs"].bind(C.HERE/"contract.json"))["sha256"]]

def read_argv(env,records):
    return core()+[str(C.HERE/"read.py"),"--producer-root",str(env["producer"]),
        "--records",str(records),"--output",str(Path(records)/"complete-readback"),"--contract-sha256",
        C.identity(env["inputs"].bind(C.HERE/"contract.json"))["sha256"]]

def receipt(env,records,name,argv,timeout):
    directory=Path(records)/"processes"/name
    row=C.decode(env["inputs"].bind(directory/"runner.json"))
    C.check_process(env,directory,row,argv,timeout,env["producer"])
    intent=C.decode(env["inputs"].bind(directory/"intent.json"))
    return dict(name=name,intent=intent,receipt=row)
