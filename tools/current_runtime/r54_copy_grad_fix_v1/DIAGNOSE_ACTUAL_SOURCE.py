"""Run complete production validators on immutable actual captured Owners."""
import hashlib
import json
import re
import resource
import signal
import struct
import time
from pathlib import Path
from SOURCE_VM import VM

ROOT=Path(__file__).resolve().parent
RUNTIME=ROOT.parent/"precision-logical-not-v1/inputs/current110/source82/tools/current_runtime/source/runtime.hepta"


def main():
    resource.setrlimit(resource.RLIMIT_CPU,(55,55))
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    signal.alarm(60)
    raw=RUNTIME.read_bytes()
    assert len(raw)==15711275 and hashlib.sha256(raw).hexdigest()=="1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"
    fs={m[1].decode():m[0].decode() for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw,re.M|re.S)}
    assert len(fs)==4470
    rows=[]
    def execute(case,name,node):
        state=bytearray((ROOT/"actual-snapshots"/case/"owner.raw").read_bytes())
        before=bytes(state)
        vm=VM(fs)
        started=time.monotonic()
        try:result=vm.run(name,[state,node]);error=None
        except Exception as e:result=None;error={"type":type(e).__name__,"message":str(e),"stack":getattr(e,"hia_stack",[])}
        row={"case":case,"function":name,"argument":node,"result":result,"error":error,
             "elapsed":time.monotonic()-started,"steps":vm.steps,
             "calls":dict(vm.calls),"blocks":[[n,b,c] for (n,b),c in vm.blocks.items()],
             "returns":vm.returns,"stores":vm.stores,
             "changed_bytes":[[i,x,y] for i,(x,y) in enumerate(zip(before,state)) if x!=y],
             "whole_state_equal":before==state}
        rows.append(row)
        print(json.dumps({k:row[k] for k in ["case","function","result","error","steps","elapsed","whole_state_equal"]}),flush=True)
    for n,arg in [("rankn_descriptor_valid",2),("rankn_cast_ad_header_r46_v1",2),
                  ("normalization_cast_graph_r46_v1",2),("retained_enable",4311744514)]:
        execute("018",n,arg)
    for case in ["050","058"]:
        for n in ["scanad3845_leaf_strict","strided60015_leaf_structure","retainedlayout_leaf_valid",
                  "r45_ad_leaf_valid","stridedretain60025_parent_valid","stridedretain60025_refresh",
                  "r41_rankn_strided_header","r45_leaf_view_root_valid"]:
            execute(case,n,1)
    out={"schema":"r54.copy112.actual-owners-full-source-diagnosis.v1","runtime":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
         "external_cuts":[],"native_executed":False,"rows":rows}
    (ROOT/"ACTUAL_SOURCE_DIAGNOSIS.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")


if __name__=="__main__":main()
