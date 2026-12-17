#!/usr/bin/env python3
"""Exercise public gradient assignment, object identity, and complete native lifetime."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
O=load(HERE/"owner-counted.py","whole_rankn_owner_with_exact_public_reference_census")
need,pin,save=O.P.need,O.pin,O.P.save
def run_case(binary,out,spec):
    o=O.Observer(binary,out,O.wire,O.memory,O.life)
    row=dict(name=spec["name"],spec=spec,status="FAIL_NATIVE_GRAD_ASSIGNMENT",error=None,operations=[])
    tokens={};history={};public=[];leaves=[]
    O.set_public(public)
    def identity(token):
        m=O.memory.Memory(o.after["bytes"]);node=m.node(token)
        return (m.row(1,token)[6],node[40],node[27],node[28])
    def snapshot(names):
        return {name:o.tensor(tokens[name]) for name in names}
    def release(name):
        token=tokens.pop(name)
        o.release(token);public.remove(token)
    try:
        need(o.one((53,))["value"]==1,"complete original initial Owner")
        row["inputs"]={}
        for name,value in spec["inputs"].items():
            token,created=o.create(value);tokens[name]=token;history[name]=token;public.extend(created)
            if value["requires"]:leaves.append(token)
            row["inputs"][name]=o.tensor(token);O.P.literal(value,row["inputs"][name]);history[name]=identity(token)
        initial=O.life.capture(O.memory,o.after["bytes"]);row["initial_lifetime"]=initial
        for op in spec["operations"]:
            kind=op["kind"];event=dict(operation=op)
            row["operations"].append(event)
            if kind in ("assign","clear"):
                grad=0 if kind=="clear" else tokens[op["gradient"]]
                command=(92,tokens[op["target"]],grad,op.get("padding",0))
            elif kind=="get":command=(91,tokens[op["target"]])
            elif kind=="matmul":command=(32,tokens[op["a"]],tokens[op["b"]])
            elif kind=="backward":command=(57,tokens[op["target"]],tokens[op["seed"]],int(op["retain"]))
            elif kind=="release":command=(202,1,4,tokens[op["name"]])
            elif kind=="check":command=(53,)
            else:raise ValueError("unknown literal operation")
            status,records=o.issue(O.wire.packet([command]),kind)
            event["native_status"]=status
            event["complete_Owner_rollback_verified"]=bool(status)
            need(status==op.get("expect_status",0),"actual public operation status matches declared contract")
            if status==0:
                need(len(records)==1 and records[0]["opcode"]==command[0],"one complete public response")
                result=records[0]["value"]
                if kind in ("assign","clear","backward","check"):
                    need(result==1,"original successful public contract")
                if kind=="release":
                    token=tokens.pop(op["name"]);public.remove(token)
                elif kind in ("get","matmul"):
                    if kind=="get" and op.get("expect_none"):
                        need(result==0,"cleared gradient is absent");event["is_none"]=True
                    else:
                        need(result!=0,"actual owned public Tensor result")
                        tokens[op["name"]]=result;public.append(result);history[op["name"]]=identity(result)
                        if "same_as" in op:
                            event["same_object"]=result==tokens[op["same_as"]]
                            need(event["same_object"],"assignment keeps exact gradient Tensor identity")
                        if "same_as_history" in op:
                            event["same_object"]=identity(result)==history[op["same_as_history"]]
                            need(event["same_object"],"binding keeps Tensor identity after last external reference release")
            event["snapshots"]=snapshot(op.get("observe",[]))
            need(o.one((53,))["value"]==1,"unchanged full native Owner audit at each public boundary")
        for token in list(leaves):
            if token in public:
                need(o.one((92,token,0))["value"]==1,"clear remaining leaf before complete final release")
        for token in list(reversed(public)):
            o.release(token);public.remove(token)
        need(o.one((53,))["value"]==1,"full Owner after every external reference and binding release")
        row["final_lifetime"]=O.life.finish(O.memory,o.after["bytes"],initial)
        row["status"]="PASS_NATIVE_GRAD_ASSIGNMENT"
    except BaseException:
        row["error"]=traceback.format_exc()
    finally:
        for token in leaves:
            if token in public:
                try:o.one((92,token,0))
                except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc())
        for token in list(reversed(public)):
            try:o.release(token);public.remove(token)
            except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:o.finish()
        except BaseException:
            row["finish_error"]=traceback.format_exc();row["status"]="FAIL_NATIVE_GRAD_ASSIGNMENT"
        row.update(frames=len(o.frames),complete_Owner_endpoints=2*len(o.frames),
                   actual_pid=o.s.pid,native_exit_code=o.s.exit_code)
        if o.s.exit_code!=0:row["status"]="FAIL_NATIVE_GRAD_ASSIGNMENT"
        save(out/"report.json",row)
    return row
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated assertion-enabled native observer")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("build","output","identity"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--source-index-sha256",required=True);a=p.parse_args()
    index_raw=O.P.read(HERE/"source-index.json")
    need(pin(index_raw)["sha256"]==a.source_index_sha256,"whole frozen observer source index")
    index=json.loads(index_raw)
    need({p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},
         "whole observer source census")
    inputs={str(HERE/"source-index.json"):pin(index_raw)}
    for name,want in index["files"].items():
        need(pin(O.P.read(HERE/name))==want,"whole observer source "+name);inputs[str(HERE/name)]=want
    raw_identity=O.P.read(a.identity);identity=json.loads(raw_identity)
    source=O.P.read(a.build/"runtime.hepta");image=O.P.read(a.build/"heptatorch")
    raw_build=O.P.read(a.build/"build.json");build=json.loads(raw_build)
    contracts=json.loads(O.P.read(HERE/"native-public-count-contracts.json"))
    functions={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",source.decode(),re.M)}
    for name,body in contracts.items():
        need(functions[name]==body,"complete selected native public-count and identity contract "+name)
    need(pin(source)==identity["source"] and pin(image)==identity["native"],"exact complete selected native source and image")
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==pin(source)["sha256"]
         and build["native_sha256"]==pin(image)["sha256"] and not build["objects_reused"] and build["all_inputs_unchanged"],
         "actual cold build metadata without numerical transfer")
    for path,raw in ((a.identity,raw_identity),(a.build/"runtime.hepta",source),
                     (a.build/"heptatorch",image),(a.build/"build.json",raw_build)):inputs[str(path)]=pin(raw)
    plan_raw=O.P.read(HERE/"cases.json");plan=json.loads(plan_raw)
    need(len(plan["cases"])==16 and len(plan["native_controls"])==2,"complete literal population")
    a.output.mkdir(parents=True,exist_ok=False);rows=[]
    for i,spec in enumerate(plan["cases"]+plan["native_controls"]):
        row=run_case(a.build/"heptatorch",a.output/("%03d"%i),spec);rows.append(row)
        print(json.dumps(dict(index=i,name=row["name"],status=row["status"],
              statuses=[x.get("native_status") for x in row["operations"]],error=row["error"])),flush=True)
    for path,want in inputs.items():need(pin(O.P.read(path))==want,"every complete observer and build input unchanged")
    failures=[r["name"] for r in rows if r["status"]!="PASS_NATIVE_GRAD_ASSIGNMENT"]
    result=dict(schema="heptatorch.rankn-sharedgrad16.native.r128.v1",
        status="PASS_ALL16_SHARED_ASSIGNMENT_AND_TWO_PROTOCOL_CONTROLS" if not failures else "FAIL_NATIVE_GRAD_ASSIGNMENT",
        cases=16,native_controls=2,failed=failures,rows=rows,inputs=inputs,source=pin(source),native=pin(image),
        build=pin(raw_build),case_source=pin(plan_raw),original_observer_pins=O.PINS,
        original_observer_inverse=O.INVERSE,exact_public_count_observer_inverse=O.MEMORY_INVERSE,all_inputs_unchanged=True,
        frames=sum(r["frames"] for r in rows),complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),
        native_executed=True,Torch_executed=False,independent_numerical_reference_compared=False,
        full_pytorch_rewrite_complete=False)
    save(a.output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","cases","native_controls","failed","frames","complete_Owner_endpoints")}),flush=True)
    return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
