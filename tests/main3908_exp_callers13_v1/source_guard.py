"""Bind every selected complete caller and original ABI to the current cold image's units."""
from pathlib import Path
import re

def check(C,env,bound,side):
    G=env["G"];inputs=env["inputs"];config=env["config"]
    raw=inputs.bind(C.HERE/"source-routes.json",config["local_inputs"]["source-routes.json"])
    routes=G.decode(raw)
    C.need(routes["source"]==C.SOURCE and routes["direct_site_count"]==13
           and len(routes["direct_caller_names"])==len(set(routes["direct_caller_names"]))==13,
           "complete fixed13 direct caller identities")
    root=Path(bound["images"][side]["path"]).parent
    units={};selected=[]
    for row in routes["complete_bodies"]:
        unit=row["unit"];name=Path(unit["path"]).name
        C.need(unit["path"]=="units/"+name and name.endswith(".hepta"),"exact complete native unit role")
        if name not in units:
            units[name]=inputs.bind(root/name,{k:unit[k] for k in ("bytes","sha256")})
        data=units[name];body=row["complete_body"].encode("utf-8");at=row["byte_offset"]
        C.need(C.identity(body)==row["body_identity"] and data[at:at+len(body)]==body,
               "entire actual cold-unit function, header, SSA, calls and terminator")
        C.need(body.startswith(("fn "+row["name"]+"(").encode()) and body.endswith(b"end\n"),
               "complete original function boundaries")
        if row["remaining13_direct_caller"]:
            C.need(row["same_complete_body_as_oldmap"] is True
                   and len(re.findall(rb'call\([^)]*\) \{"function":"expf"\}',body))==1,
                   "each unchanged production caller has its one original direct expf site")
            selected.append(row["name"])
    C.need(selected==routes["direct_caller_names"],"no missing or extra direct caller")
    return dict(schema="heptatorch.remaining13.actual-cold-source-association.v1",
        source=C.SOURCE,side=side,image=bound["images"][side],routes=C.identity(raw),
        complete_caller_count=13,complete_unit_sources={k:C.identity(v) for k,v in units.items()},
        actual_branch_instrumentation=False,source_association_only=True,
        native_values_inferred=False,all17site_qualification=False)
