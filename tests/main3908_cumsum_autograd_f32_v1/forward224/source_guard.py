"""Bind complete current cumsum and Owner source functions to their actual cold-unit files."""
from pathlib import Path
import common as C

def validate(routes,expected):
    C.need(routes["schema"]=="heptatorch.main3908.public-cumsum224.complete-current-routes.v1"
           and routes["source"]==C.SOURCE and routes["public_opcode"]==193
           and routes["rankN_factory_query_read_release"]==147 and routes["metadata_opcode"]==96
           and routes["historical_tracked_input_status"]==7 and routes["autograd_qualified"] is False
           and routes["current_tracked_F32_domain"]==dict(ranks=[0,1,2,3,4],kind=63290,separate_AD_gate_required=True)
           and routes["source_association_only"] is True
           and routes["complete_function_names"]==expected
           and [row["name"] for row in routes["complete_bodies"]]==expected
           and len(expected)==len(set(expected))==24,"every complete selected current route")
    for row in routes["complete_bodies"]:
        raw=row["complete_body"].encode("ascii");unit=row["unit"];name=Path(unit["path"]).name
        C.need(unit["path"]=="units/"+name and name.endswith(".hepta")
               and type(row["byte_offset"]) is int and row["byte_offset"]==row["character_offset"]>=0
               and row["byte_offset"]+len(raw)<=unit["bytes"] and C.identity(raw)==row["body_identity"]
               and raw.startswith(("fn "+row["name"]+"(").encode()) and raw.endswith(b"end\n")
               and row["ABI_header"]==row["complete_body"].splitlines()[0],
               "complete original header, body, terminator and unit byte range")
    return routes

def read(env):
    raw=env["inputs"].bind(C.HERE/"source-routes.json",env["config"]["local_inputs"]["source-routes.json"])
    routes=validate(C.decode(raw),env["config"]["complete_route_names"])
    return routes,C.identity(raw)

def check(C,env,bound,side):
    routes,pin=read(env);root=Path(bound["images"][side]["path"]).parent;units={}
    for row in routes["complete_bodies"]:
        unit=row["unit"];name=Path(unit["path"]).name
        if name not in units:
            units[name]=env["inputs"].bind(root/name,{k:unit[k] for k in ("bytes","sha256")})
        data=units[name];body=row["complete_body"].encode("ascii");at=row["byte_offset"]
        C.need(data[at:at+len(body)]==body,"whole actual cold-unit source body/ABI unchanged")
    return dict(schema="heptatorch.main3908.public-cumsum224.actual-source-association.v1",
        source=C.SOURCE,side=side,image=bound["images"][side],routes=pin,
        complete_bodies=routes["complete_function_names"],complete_actual_unit_sources={k:C.identity(v) for k,v in units.items()},
        source_association_only=True,actual_branch_instrumentation=False,autograd_qualified=False)
