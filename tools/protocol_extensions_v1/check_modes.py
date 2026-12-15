#!/usr/bin/env python3
"""Check the explicitly registered kind-3 opcode-72 captured request mode."""
import argparse,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw,whole=False):
    matches=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(result),"complete unique HIA functions")
    need((HEADER if whole else b"")+b"".join(result.values())==raw,"complete HIA extent")
    return result
def arguments(body):
    match=re.match(rb"fn \w+\(([^\n]*)\) ->",body);need(match is not None,"complete function signature")
    return [part.split(b":")[0] for part in match[1].split(b",")]
def selector(body):
    args=arguments(body);need(len(args)==6,"six-argument mode router")
    constants={};offsets={args[3]:0};words={};predicates={};choices=[]
    for line in body.splitlines():
        m=re.fullmatch(rb'  (\w+):u64 = const\(\) \{"value":(\d+)\}',line)
        if m:constants[m[1]]=int(m[2])
        m=re.fullmatch(rb'  (\w+):u64 = int.add.wrap\((\w+),(\w+)\)',line)
        if m:
            for pointer,amount in ((m[2],m[3]),(m[3],m[2])):
                if pointer in offsets and amount in constants:offsets[m[1]]=offsets[pointer]+constants[amount]
        m=re.fullmatch(rb'  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"getr"\}',line)
        if m and m[2]==args[0] and m[3] in offsets:words[m[1]]=offsets[m[3]]
        m=re.fullmatch(rb'  (\w+):bool = compare.eq\((\w+),(\w+)\)',line)
        if m:
            for word,value in ((m[2],m[3]),(m[3],m[2])):
                if word in words and value in constants:predicates[m[1]]={(words[word],constants[value])}
        m=re.fullmatch(rb'  (\w+):bool = bool.and\((\w+),(\w+)\)',line)
        if m and m[2] in predicates and m[3] in predicates:predicates[m[1]]=predicates[m[2]]|predicates[m[3]]
        m=re.fullmatch(rb'  branch (\w+) (\w+)\([^)]*\) (\w+)\([^)]*\)',line)
        if m and m[1] in predicates:choices.append((predicates[m[1]],m[2],m[3]))
    return choices
def response_opcode(body):
    args=arguments(body);need(len(args)==5,"five-argument response emitter")
    constants={};offsets={args[2]:0};writes=[]
    for line in body.splitlines():
        m=re.fullmatch(rb'  (\w+):u64 = const\(\) \{"value":(\d+)\}',line)
        if m:constants[m[1]]=int(m[2])
        m=re.fullmatch(rb'  (\w+):u64 = int.add.wrap\((\w+),(\w+)\)',line)
        if m:
            for pointer,amount in ((m[2],m[3]),(m[3],m[2])):
                if pointer in offsets and amount in constants:offsets[m[1]]=offsets[pointer]+constants[amount]
        m=re.fullmatch(rb'  (\w+):u64 = call\((\w+),(\w+),(\w+)\) \{"function":"putw"\}',line)
        if m and m[2]==args[1] and offsets.get(m[3])==0:writes.append(constants.get(m[4]))
    need(writes==[72],"exact opcode 72 response header")

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--registry",type=Path,default=HERE/"request-modes.json")
    p.add_argument("--runtime",type=Path);p.add_argument("--require",action="store_true")
    p.add_argument("--output",type=Path);a=p.parse_args()
    rr=a.registry.read_bytes();registry=json.loads(rr)
    need(registry["schema"]=="heptatorch.request-modes.registry.v1","mode registry schema")
    need(registry["scope"]==[{"opcode":72,"optimizer_kind":3,"mode":1}],"explicit partial mode scope")
    need(len(registry["entries"])==1 and registry["new_opcode_allocations"]==[],"one mode, no new opcode")
    e=registry["entries"][0]
    need((e["opcode"],e["optimizer_kind"],e["word_index"],e["mode"])==(72,3,2,1),"unique mode selector")
    inputs={};bodies={}
    for item in e["functions"]:
        raw=(a.root/item["path"]).read_bytes();inputs[item["path"]]=identity(raw)
        body=functions(raw)[item["function"]]
        need(identity(body)==item["body"],"whole registered function "+item["function"])
        bodies[item["function"]]=body
    need(len(e["functions"])==len(bodies)==6 and set(bodies)=={
        "tosgd_command","tosgd_state_inventory","tosgd_publish","tosgd_try_command",
        "tosgd_try_payload","tosgd_try_emit_response"},"complete registered mode-support census")
    for key in ("contract","client"):
        item=e[key];raw=(a.root/item["path"]).read_bytes();inputs[item["path"]]=identity(raw)
        need(identity(raw)==item["body"],"whole registered "+key)
    protocol=json.loads((a.root/e["contract"]["path"]).read_bytes())
    need((protocol["opcode"],protocol["optimizer_kind"],protocol["request_mode"],protocol["payload_words"],protocol["version"])==(72,3,1,8,1),
         "exact 64-byte version-1 contract")
    choices=selector(bodies["tosgd_command"])
    need(len(choices)==1 and choices[0][0]=={(0,72),(16,1)},"joint opcode and mode selector")
    router=bodies["tosgd_command"]
    need(b'"function":"tosgd_try_command"' in router and b'"function":"tosgd_try_previous_command"' in router,
         "captured handler and old-command delegation")
    response_opcode(bodies["tosgd_try_emit_response"])
    need(not a.require or a.runtime is not None,"--require needs --runtime")
    report=dict(schema="heptatorch.request-modes.check.v1",status="PASS_REGISTERED_REQUEST_MODE_SOURCE",
        registry=identity(rr),scope=registry["scope"],inputs=inputs,unlisted_modes_audited=False,
        global_router_reachability_qualified=False,native_executed=False,actual_torch_executed=False,runtime_qualified=False)
    if a.runtime:
        raw=a.runtime.read_bytes();runtime=functions(raw,True)
        markers={"tosgd_try_command","tosgd_try_payload","tosgd_try_emit_response"}
        present=bool(markers & set(runtime))
        if present:
            for name,body in bodies.items():need(runtime.get(name)==body,"whole current mode function "+name)
            fallback=e["fallback"]
            need(fallback["function"] in runtime and identity(runtime[fallback["function"]])==fallback["body"],
                 "complete old command alias retained unchanged")
            gate=e["kind_dispatch"]
            need(gate["function"] in runtime and identity(runtime[gate["function"]])==gate["body"],
                 "complete inherited kind dispatcher retained unchanged")
            for alias in e["additional_aliases"]:
                need(alias["function"] in runtime and identity(runtime[alias["function"]])==alias["body"],
                     "complete inherited positive-node publication retained")
        else:need(runtime.get("tosgd_command")!=bodies["tosgd_command"],"mode router requires handler")
        need(not a.require or present,"required registered mode is present")
        report["runtime"]=dict(source=identity(raw),functions=len(runtime),present=present)
        report["status"]="PASS_REGISTERED_REQUEST_MODE_RUNTIME_SOURCE"
    for path,row in inputs.items():need(identity((a.root/path).read_bytes())==row,"input unchanged "+path)
    need(a.registry.read_bytes()==rr,"registry unchanged")
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open("x") as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
