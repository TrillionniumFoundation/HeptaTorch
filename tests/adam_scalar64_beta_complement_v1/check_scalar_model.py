"""Execute the finite scalar HIA subset in an independent bounded semantic model.

This is a source-semantics test, not native execution or HIA Core admission.
It has no memory operations, host eval, source-derived expected answers or Torch.
"""
import argparse,hashlib,json,re
from pathlib import Path
MASK=2**64-1
SOURCE_SHA="56ca8ac5f92400941903804959d843b197fa368a1a535d4d9dca1f9b709e2402"
WORK_SHA="1a4e384cf1d1704eb4ca7ce19da89c4ae0473b45c8f0d0ea3d3b2622577393c7"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def params(text):
    if not text:return []
    out=[tuple(s.split(":")) for s in text.split(",")]
    need(all(len(p)==2 and re.fullmatch(r"[A-Za-z_]\w*",p[0]) and p[1] in ("u64","bool") for p in out),"typed scalar parameters")
    need(len({n for n,t in out})==len(out),"unique block parameters")
    return out
def names(text):return text.split(",") if text else []
def typed(value,kind):
    need((type(value) is int and 0<=value<=MASK) if kind=="u64" else type(value) is bool,"exact scalar result type")
    return value
def parse(raw):
    lines=raw.decode("ascii").splitlines()
    need(lines[0]=="hia-asm.v1 hepta.hia.program.v8 adam_scalar64_beta_complement_v1","entire source envelope")
    need(lines[1].startswith("exports(") and lines[1].endswith(")"),"explicit source exports")
    exports=lines[1][8:-1].split(",");functions={};current=None;block=None
    for line in lines[2:]:
        f=re.fullmatch(r"fn (\w+)\((.*)\) -> \((u64)\) effects\((.*)\) entry\((\w+)\)",line)
        if f:
            need(current is None and f[1] not in functions,"unique complete function")
            current={"params":params(f[2]),"result":f[3],"entry":f[5],"blocks":{}}
            functions[f[1]]=current;block=None;continue
        b=re.fullmatch(r"block (\w+)\((.*)\)",line)
        if b:
            need(current is not None and b[1] not in current["blocks"],"unique complete block")
            block={"params":params(b[2]),"body":[]};current["blocks"][b[1]]=block;continue
        if line=="end":
            need(current is not None and current["entry"] in current["blocks"],"complete function entry")
            need(current["params"]==current["blocks"][current["entry"]]["params"],"entry arguments")
            current=None;block=None;continue
        need(line.startswith("  ") and block is not None,"whole parsed instruction")
        block["body"].append(line.strip())
    need(current is None and len(functions)==10 and len(exports)==4 and set(exports)<=set(functions),"whole ten-function closure")
    return functions,exports
class Machine:
    def __init__(self,functions):
        self.functions=functions;self.steps=0;self.calls=0
    def tick(self):
        self.steps+=1;need(self.steps<=100000,"finite original per-case semantic budget")
    def run(self,name,arguments,depth=0):
        need(depth<64 and name in self.functions,"bounded complete call target")
        self.calls+=1;fn=self.functions[name]
        need(len(arguments)==len(fn["params"]),"complete typed argument count")
        values=[typed(v,k) for v,(n,k) in zip(arguments,fn["params"])]
        target=fn["entry"]
        while True:
            self.tick();need(target in fn["blocks"],"declared successor block")
            block=fn["blocks"][target];need(len(values)==len(block["params"]),"successor arity")
            env={n:typed(v,k) for v,(n,k) in zip(values,block["params"])}
            kinds={n:k for n,k in block["params"]}
            def get(ns):
                need(all(n in env for n in ns),"all operands defined in current block")
                return [env[n] for n in ns]
            jumped=False
            for line in block["body"]:
                self.tick()
                m=re.fullmatch(r"(\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
                if m:
                    dest,kind,op=m[1],m[2],m[3];ns=names(m[4]);a=get(ns);attrs=json.loads(m[5]) if m[5] else {}
                    need(dest not in env,"no SSA reassignment")
                    if op=="const":need(not a and set(attrs)=={"value"},"literal shape");v=attrs["value"]
                    elif op=="call":need(set(attrs)=={"function"},"exact call target");v=self.run(attrs["function"],a,depth+1)
                    else:
                        need(not attrs,"no undeclared opcode attributes")
                        if op=="select":
                            need(len(a)==3 and type(a[0]) is bool and kinds[ns[1]]==kinds[ns[2]],"typed selection")
                            v=a[1] if a[0] else a[2]
                        elif op in ("bool.and","bool.or"):
                            need(len(a)==2 and all(type(x) is bool for x in a),"typed Boolean operation")
                            v=(a[0] and a[1]) if op=="bool.and" else (a[0] or a[1])
                        elif op.startswith("compare."):
                            need(len(a)==2 and kinds[ns[0]]==kinds[ns[1]],"same-type comparison")
                            v={"compare.eq":lambda:a[0]==a[1],"compare.ne":lambda:a[0]!=a[1],
                               "compare.lt":lambda:a[0]<a[1],"compare.le":lambda:a[0]<=a[1],
                               "compare.gt":lambda:a[0]>a[1],"compare.ge":lambda:a[0]>=a[1]}[op]()
                        else:
                            need(len(a)==2 and all(type(x) is int and 0<=x<=MASK for x in a),"typed u64 operation")
                            if op=="bit.and":v=a[0]&a[1]
                            elif op=="bit.or":v=a[0]|a[1]
                            elif op=="bit.xor":v=a[0]^a[1]
                            elif op=="int.add.wrap":v=(a[0]+a[1])&MASK
                            elif op=="int.sub.wrap":v=(a[0]-a[1])&MASK
                            elif op=="int.shl.checked":
                                need(a[1]<64,"checked shift range");v=(a[0]<<a[1])&MASK
                            elif op=="int.shr.checked":
                                need(a[1]<64,"checked shift range");v=a[0]>>a[1]
                            else:raise ValueError("unsupported scalar opcode "+op)
                    env[dest]=typed(v,kind);kinds[dest]=kind;continue
                ret=re.fullmatch(r"ret\((\w+)\)",line)
                if ret:return typed(get([ret[1]])[0],fn["result"])
                jump=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
                if jump:target=jump[1];values=get(names(jump[2]));jumped=True;break
                branch=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
                need(branch is not None,"supported complete scalar terminator")
                test=get([branch[1]])[0];need(type(test) is bool,"Boolean branch condition")
                target=branch[2] if test else branch[4]
                values=get(names(branch[3] if test else branch[5]));jumped=True;break
            need(jumped,"all paths terminate or explicitly branch")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--workload",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source=a.source.read_bytes();work=a.workload.read_bytes()
    need(pin(source)=={"bytes":16397,"sha256":SOURCE_SHA} and pin(work)=={"bytes":41083,"sha256":WORK_SHA},"whole frozen source and independent oracle")
    functions,exports=parse(source);cases=json.loads(work)["cases"];need(len(cases)==290,"all fixed cases")
    rows=[]
    for i,case in enumerate(cases):
        vm=Machine(functions);observed=vm.run(case["function"],case["arguments"])
        expected=case["expected"]["values"][0]
        rows.append({"index":i,"function":case["function"],"arguments_hex":[format(v,"016x") for v in case["arguments"]],
                     "expected_hex":format(expected,"016x"),"observed_hex":format(observed,"016x"),
                     "matches":observed==expected,"instructions":vm.steps,"calls":vm.calls})
    bad=[r["index"] for r in rows if not r["matches"]]
    need(a.source.read_bytes()==source and a.workload.read_bytes()==work,"complete inputs unchanged")
    report={"schema":"heptatorch.adam.beta-complement.scalar-semantic-model.v1",
            "status":"PASS_ALL290_SOURCE_SEMANTIC_CASES" if not bad else "FAIL_SOURCE_SEMANTIC_CASES",
            "source":pin(source),"workload":pin(work),"functions":10,"cases":290,"failed_indices":bad,
            "max_instructions":max(r["instructions"] for r in rows),"all_rows":rows,
            "HIA_native_executed":False,"Core_admission_granted":False,"Torch_executed":False,
            "full_optimizer_qualified":False,"source_derived_expected_values":False}
    raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    with a.output.open("xb") as f:f.write(raw)
    print(json.dumps({"status":report["status"],"failed_indices":bad,"report":pin(raw)}))
    return int(bool(bad))
if __name__=="__main__":raise SystemExit(main())
