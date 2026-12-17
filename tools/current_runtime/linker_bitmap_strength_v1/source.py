"""Strength-reduce only the two unsigned bitmap quotient/remainder pairs in f41."""
import argparse, hashlib, json, re, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
PARENT=(307808,"10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c")
SOURCE=(307858,"08378601db48ce557533578c89dbd879117124fa61bc4520aec690973c46049f")
BASIS=(6086,"ba2b6e8aa028d408e5f876a445f1b3e47d8464a28b9269bdb74c8731191e97fb")
REPLACEMENT=(6136,"5a0f8828f441a60fcde5e52f9e085f63b24f90622da13043a062b17de5fa0676")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)

def need(ok,why):
    if not ok:raise ValueError(why)
def ident(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def fixed(raw,pin,why):
    need((len(raw),hashlib.sha256(raw).hexdigest())==pin,why);return raw
def inventory(raw):
    rows=list(FUNCTION.finditer(raw)); names=[r[1].decode("ascii") for r in rows]
    need(len(rows)==len(set(names))==len(re.findall(rb"^fn ",raw,re.M)),"whole unique function population")
    return dict(zip(names,(r[0] for r in rows)))
def helpers():
    a=fixed((HERE/"basis-f41.hepta").read_bytes(),BASIS,"whole original f41")
    b=fixed((HERE/"strength-f41.hepta").read_bytes(),REPLACEMENT,"whole replacement f41")
    return a,b

def transform(parent):
    fixed(parent,PARENT,"complete fixed lookup-hoisted parent")
    before=inventory(parent);need(list(before)==["f"+str(i) for i in range(44)],"all 44 original functions and order")
    basis,replacement=helpers()
    need(before["f41"]==basis and list(inventory(replacement))==["f41"],"one complete matching function")
    need(parent.count(basis)==1,"one original occurrence")
    changes=(
      (b'  v167:u64 = const() {"value":8}\n',b'  v167:u64 = const() {"value":3}\n'),
      (b'  v168:u64 = int.div.checked(v148,v167)\n',b'  v168:u64 = int.shr.checked(v148,v167)\n'),
      (b'  v174:u64 = int.rem.checked(v148,v167)\n',b'  v419:u64 = const() {"value":7}\n  v174:u64 = bit.and(v148,v419)\n'),
      (b'  v342:u64 = const() {"value":8}\n',b'  v342:u64 = const() {"value":3}\n'),
      (b'  v343:u64 = int.div.checked(v339,v342)\n',b'  v343:u64 = int.shr.checked(v339,v342)\n'),
      (b'  v349:u64 = int.rem.checked(v339,v342)\n',b'  v420:u64 = const() {"value":7}\n  v349:u64 = bit.and(v339,v420)\n'))
    current=basis
    for a,b in changes:
        need(current.count(a)==1 and b not in current,"one exact instruction change")
        current=current.replace(a,b,1)
    need(current==replacement,"complete declared six textual edits")
    need(not re.search(rb"\bv(?:419|420)\b",basis),"two fresh SSA values")
    source=fixed(parent.replace(basis,replacement,1),SOURCE,"whole resulting HIA identity")
    after=inventory(source)
    changed=[n for n in before if before[n]!=after[n]]
    need(list(after)==list(before) and changed==["f41"],"only f41 changed")
    need(all(before[n]==after[n] for n in before if n!="f41"),"all other 43 bodies identical")
    recovered=replacement
    for a,b in reversed(changes):
        need(recovered.count(b)==1,"one exact inverse change")
        recovered=recovered.replace(b,a,1)
    need(recovered==basis and source.count(replacement)==1 and source.replace(replacement,basis,1)==parent,"whole original bytes including header/order restored")
    need(helpers()==(basis,replacement),"whole helper files unchanged")
    report={"schema":"heptatorch.linker-bitmap-strength.source.v1","status":"PASS_COMPLETE_SOURCE_INVERSE_ONLY","parent":ident(parent),"source":ident(source),"functions":44,"changed_functions":changed,"unchanged_complete_functions":43,"complete_source_inverse":True,"textual_edits":6,"replaced_u64_div_rem_operations":4,"new_SSA_constants":["v419","v420"],"function_inventory":[{"name":n,"parent":ident(before[n]),"candidate":ident(after[n]),"unchanged":before[n]==after[n]} for n in before],"semantic_identity":{"domain":"all u64 values","quotient":"floor(x/8) == x >> 3","remainder":"x % 8 == x & 7","original_divisor_nonzero":True,"replacement_shift_below_64":True,"load_store_and_branch_order_unchanged":True,"other_integer_operations_unchanged":True},"native_executed":False,"performance_measured":False,"full_pytorch_rewrite_complete":False}
    return source,report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled source run")
    original=a.parent.read_bytes();raw,report=transform(original)
    a.output.mkdir(parents=True,exist_ok=False);path=a.output/"linker.hepta";path.write_bytes(raw)
    need(path.read_bytes()==raw and a.parent.read_bytes()==original,"complete output and parent readback")
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="function_inventory"},sort_keys=True))
if __name__=="__main__":main()
