#!/usr/bin/env python3
"""Compile every new source and exercise real pure population/wire/comparison interfaces only."""
import argparse
import json
from pathlib import Path
import struct
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import population
import source_gate
import source_guard
import engine
import wire
import observations

def controls(cases,routes,names):
    rows=[]
    def accept(name,fn):
        value=fn();C.need(value is True,"positive SOURCE control "+name)
        rows.append(dict(name=name,pass_=True,returned=value))
    def reject(name,fn):
        try:fn()
        except (ValueError,AssertionError) as error:
            rows.append(dict(name=name,pass_=True,complete_error=C.error(error)));return
        raise ValueError("SOURCE refusal did not reject "+name)
    def change(field,value):
        candidate=list(cases);candidate[0]=dict(cases[0]);candidate[0][field]=value
        return candidate
    accept("all224-original-cases",lambda:population.validate(cases)==population.EXPECTED)
    reject("missing-original-case",lambda:population.validate(cases[:-1]))
    reject("duplicate-original-index",lambda:population.validate(cases[:-1]+[cases[0]]))
    reject("dtype-bool-is-not-F32",lambda:population.validate(change("dtype",False)))
    reject("unsupported-dtype",lambda:population.validate(change("dtype",5)))
    reject("tracked-input-not-qualified",lambda:population.validate(change("requires_grad",True)))
    reject("dimension-bool-is-not-integer",lambda:population.validate(change("dim",False)))
    reject("wrong-axis-error",lambda:population.validate(change("expected_error",True)))
    reject("missing-literal-byte",lambda:population.validate(change("storage_hex",cases[0]["storage_hex"][:-2])))
    reject("wrong-storage-size",lambda:population.validate(change("storage_elements",2)))
    reject("out-of-storage-view",lambda:population.validate(change("storage_offset",1)))
    reject("rank-over-cap",lambda:population.validate(change("shape",[1]*9)))
    reject("duplicate-json-key",lambda:C.decode(b'{"same":1,"same":2}'))
    reject("nonfinite-json-token",lambda:C.decode(b'{"same":NaN}'))
    exact=engine.Observer(None)
    accept("same-exact-logical-word",lambda:exact.check("NON_NATIVE exact word","00000080","00000080") is None)
    reject("opposite-signed-zero-word",lambda:exact.check("NON_NATIVE signed zero","00000080","00000000"))
    request=wire.packet([(193,1,1,123,(-1)&((1<<64)-1),0,0,0)])
    accept("original-public193-packet",lambda:len(request)==96 and struct.unpack_from("<8Q",request,32)==
           (193,1,1,123,(1<<64)-1,0,0,0))
    error=b"HTORSP03"+struct.pack("<3Q",3,0,2)
    accept("original-axis-error-frame",lambda:wire.parse(error)==(2,[]))
    reject("trailing-response-byte",lambda:wire.parse(error+b"\0"))
    reject("truncated-response",lambda:wire.parse(error[:-1]))
    reject("oversized-original-request",lambda:wire.packet([(193,wire.Payload(bytes(1<<20)))]))
    accept("complete-current-source-routes",lambda:source_guard.validate(routes,names) is routes)
    corrupt=dict(routes);corrupt["complete_bodies"]=routes["complete_bodies"][:-1]
    reject("missing-current-route",lambda:source_guard.validate(corrupt,names))
    full=dict(physical=(1,2,0o100600,1,9,1797685553986579978,1797685553986579979))
    accept("whole-physical-JSON-boundary",lambda:C.canonical(C.decode(C.canonical(full)))==C.canonical(full))
    for row in rows:row["pass"]=row.pop("pass_")
    return rows

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--producer-root",type=Path,required=True);p.add_argument("--contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    C.environment();output=a.output.absolute();C.need(not output.exists(),"fresh SOURCE output");output.mkdir(parents=True)
    forbidden=[]
    def audit(event,args):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"}:
            forbidden.append(event);raise RuntimeError("no process in cumsum224 SOURCE")
        if event.startswith(("socket.","ctypes.")):
            forbidden.append(event);raise RuntimeError("no network or FFI in cumsum224 SOURCE")
        if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
            forbidden.append(event);raise RuntimeError("no Torch in cumsum224 SOURCE")
    sys.addaudithook(audit)
    result=dict(schema="heptatorch.main3908.public-cumsum224.complete-source-check.v1",status="FAIL",
        native_executed=False,Torch_executed=False,historical_numerical_qualification_inherited=False)
    env=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=False);compiled=[]
        for name,pin in sorted(env["config"]["local_inputs"].items()):
            if not name.endswith(".py"):continue
            raw=env["inputs"].bind(HERE/name,pin);compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
            compiled.append(dict(path=name,identity=pin))
        fixed,binding=population.read(env);routes,route_pin=source_guard.read(env)
        for name,key in (("engine.py","original_engine"),("wire.py","original_wire"),("observer.py","original_observer")):
            C.need(C.identity(env["inputs"].bind(HERE/name))==env["config"][key],"whole unchanged original "+name)
        result["controls"]=controls(fixed,routes,env["config"]["complete_route_names"])
        C.need([r["name"] for r in result["controls"]]==env["config"]["source_control_names"],"all named actual SOURCE controls")
        env["inputs"].finish();C.need(not forbidden and "torch" not in sys.modules,"pure SOURCE boundaries")
        result.update(status=source_gate.STATUS,producer=str(env["producer"]),
            contract=C.identity(env["inputs"].bind(HERE/"contract.json")),compiled=compiled,population=binding,
            original_engine=env["config"]["original_engine"],original_wire=env["config"]["original_wire"],
            original_observer=env["config"]["original_observer"],comparison=env["config"]["comparison"],
            complete_current_source_routes=route_pin,original_population_file_recreated=False,
            complete_original_spec_census=population.EXPECTED)
    except BaseException as error:result["error"]=C.error(error)
    result["forbidden_attempts"]=forbidden
    if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(output/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","complete_original_spec_census","error")}),flush=True)
    return int(result["status"]!=source_gate.STATUS)

if __name__=="__main__":raise SystemExit(main())
