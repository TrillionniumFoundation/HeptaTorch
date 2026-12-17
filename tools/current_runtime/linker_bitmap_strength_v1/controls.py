#!/usr/bin/env python3
"""Read both complete changed HIA blocks and compare their ordered effects."""
import argparse, importlib.util, json, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
U64=(1<<64)-1
BASE=13260800
def need(ok,why):
    if not ok:raise ValueError(why)

def block(raw,name):
    m=re.search(r"^block "+name+r"\(([^)\n]*)\)\n([\s\S]*?)(?=^block |^end$)",raw.decode(),re.M)
    need(m is not None,"complete original block")
    args=[tuple(x.split(":")) for x in m[1].split(",")]
    ops=[]
    for line in m[2].splitlines():
        line=line.strip()
        if line.startswith("branch "):
            q=re.fullmatch(r"branch (v\d+) (b\d+)\(([^)]*)\) (b\d+)\(([^)]*)\)",line)
            need(q is not None,"original branch grammar")
            ops.append(("branch",q[1],q[2],q[3].split(","),q[4],q[5].split(",")))
        else:
            q=re.fullmatch(r"(?:(v\d+):(\w+)|_) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
            need(q is not None,"complete operation grammar")
            ops.append(("op",q[1],q[2],q[3],q[4].split(",") if q[4] else [],json.loads(q[5]) if q[5] else {}))
    need(ops[-1][0]=="branch","original terminal branch")
    return args,ops

def evaluate(parsed,name,value,size,salt,kind):
    args,ops=parsed
    env={v:("read" if t=="readbuf" else "write" if t=="mutbuf" else (int(v[1:])*37)&U64) for v,t in args}
    env["v148" if name=="b8" else "v339"]=value
    if name=="b8":env["v151"]=kind
    memory={};trace=[]
    def fault(why):return ("fault",why),tuple(trace),tuple(sorted(memory.items()))
    for row in ops:
        if row[0]=="branch":
            _,cond,yes,ys,no,ns=row
            target,values=(yes,ys) if env[cond] else (no,ns)
            return ("branch",target,tuple(env[v] for v in values)),tuple(trace),tuple(sorted(memory.items()))
        _,dest,typ,op,names,attributes=row
        x=[env[v] for v in names]
        if op=="const":out=attributes["value"]
        elif op in ("int.div.checked","int.rem.checked"):
            if x[1]==0:return fault("division by zero")
            out=x[0]//x[1] if op=="int.div.checked" else x[0]%x[1]
        elif op in ("int.shr.checked","int.shl.checked"):
            if not 0<=x[1]<64:return fault("invalid u64 shift")
            out=x[0]>>x[1] if op=="int.shr.checked" else (x[0]<<x[1])&U64
        elif op=="int.add.wrap":out=(x[0]+x[1])&U64
        elif op=="int.cast":out=x[0]&(255 if typ=="u8" else U64)
        elif op=="bit.or":out=x[0]|x[1]
        elif op=="bit.and":out=x[0]&x[1]
        elif op=="compare.eq":out=x[0]==x[1]
        elif op=="buffer.load":
            need(x[0]=="write","original bitmap buffer")
            if not 0<=x[1]<size:
                trace.append(("load-fault",x[1]));return fault("load bounds")
            out=memory.get(x[1],(x[1]*17+salt)&255);trace.append(("load",x[1],out))
        elif op=="buffer.store":
            need(x[0]=="write","original bitmap buffer")
            if not 0<=x[1]<size:
                trace.append(("store-fault",x[1],x[2]));return fault("store bounds")
            memory[x[1]]=x[2];trace.append(("store",x[1],x[2]));out=None
        else:raise ValueError("unmodelled original operation "+op)
        if dest:env[dest]=out
    raise ValueError("missing branch")

def main():
    p=argparse.ArgumentParser();p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source controls")
    spec=importlib.util.spec_from_file_location("bitmap_source",HERE/"source.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    parent=a.parent.read_bytes();candidate,proof=module.transform(parent);basis,replacement=module.helpers()
    old={n:block(basis,n) for n in ("b8","b18")};new={n:block(replacement,n) for n in old}
    values=set(range(33))
    for k in range(64):
        for d in (-2,-1,0,1,2):
            v=(1<<k)+d
            if 0<=v<=U64:values.add(v)
    state=0x18a6385d21c4e897
    for _ in range(128):
        state=(state*6364136223846793005+1442695040888963407)&U64;values.add(state)
    values.update((U64-1,U64))
    cases=faults=branches=0
    for name in old:
        for value in sorted(values):
            for size in (0,BASE,BASE+1,BASE+65536):
                for salt in (0,93):
                    for kind in (1,4):
                        before=evaluate(old[name],name,value,size,salt,kind)
                        after=evaluate(new[name],name,value,size,salt,kind)
                        need(before==after,"complete branch/bounds/ordered memory effects")
                        cases+=1
                        if before[0][0]=="fault":faults+=1
                        else:branches+=1
    for value in range(65536):
        need(value//8==value>>3 and value%8==value&7,"finite exhaustive arithmetic")
    mutants=(
      ("wrong-mask",replacement.replace(b'v419:u64 = const() {"value":7}',b'v419:u64 = const() {"value":6}',1),"b8"),
      ("wrong-shift",replacement.replace(b'v342:u64 = const() {"value":3}',b'v342:u64 = const() {"value":2}',1),"b18"),
      ("wrong-direction",replacement.replace(b'int.shr.checked(v148,v167)',b'int.shl.checked(v148,v167)',1),"b8"))
    rejected=[]
    for label,mutant,name in mutants:
        altered=block(mutant,name);counterexample=None
        for value in range(65):
            if evaluate(old[name],name,value,BASE+65536,93,1)!=evaluate(altered,name,value,BASE+65536,93,1):
                counterexample=value;break
        need(counterexample is not None,"meaningful changed operation must be detected")
        rejected.append({"name":label,"input_u64":counterexample,"complete_effect_mismatch":True})
    need(a.parent.read_bytes()==parent and module.helpers()==(basis,replacement),"complete sources unchanged")
    report={"schema":"heptatorch.linker-bitmap-strength.block-effects-controls.v1","status":"PASS_BOTH_CHANGED_BLOCKS_AND_THREE_EFFECT_MUTATIONS","complete_actual_blocks":["b8","b18"],"unsigned_inputs":len(values),"full_effect_comparisons":cases,"matched_bounds_faults":faults,"matched_branches":branches,"finite_exhaustive_arithmetic_values":65536,"negative_controls":rejected,"whole_candidate_source":module.ident(candidate),"complete_source_inverse":proof["complete_source_inverse"],"native_executed":False,"performance_measured":False,"model_scope":"const/cast/u64 arithmetic, ordered bitmap loads/stores, bounds faults and original branch arguments in the two changed blocks","full_pytorch_rewrite_complete":False}
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
