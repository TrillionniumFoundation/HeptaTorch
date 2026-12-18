#!/usr/bin/env python3
"""Verify frozen source, exact original inverses and literal inputs without either backend."""
import argparse,ast,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),"ordinary source input")
    raw=p.read_bytes();after=p.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source")
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def literals(text,names):
    result={}
    for n in ast.parse(text).body:
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name) and t.id in names:result[t.id]=ast.literal_eval(n.value)
    need(set(result)==set(names),"all original literal gate constants");return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules,"source-only isolated process")
    manifest_raw=read(HERE/"source-manifest.json");manifest=json.loads(manifest_raw)
    observed={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(observed==set(manifest["files"])|{"source-manifest.json"},"entire frozen physical source population")
    raw={}
    for name,want in manifest["files"].items():
        data=read(HERE/name);need(pin(data)==want,"whole source "+name);raw[name]=data
        if name.endswith(".py"):compile(data,str(HERE/name),"exec")
    successor=manifest["successor"]
    evidence=HERE.parent/"evidence/reader-source-v1"
    parent_raw=read(evidence/"basis-source-manifest.json")
    need(pin(parent_raw)==successor["predecessor_manifest"]==dict(bytes=4651,sha256="df3cf9b17e77f3690c5761a686d1421df53ec89907543f836ef1393ab3ac6408"),
         "entire frozen thirty-file predecessor source manifest")
    parent=json.loads(parent_raw);replaced=successor["predecessor_replacements"]
    need(set(parent["files"])==set(raw),"same complete source-file population")
    for name,want in parent["files"].items():
        original=read(evidence/replaced[name]) if name in replaced else raw[name]
        need(pin(original)==want,"complete predecessor source file recovered: "+name)
        if name.startswith("reference/") or name in ("cases.json","native/cases.json","make_cases.py","basis-e2e-cases.json"):
            need(raw[name]==original,"unchanged entire literal matrix and fixed-reference producer")
    successor_inverses=[]
    for item in successor["derivations"]:
        record_raw=read(evidence/item["record"]);need(pin(record_raw)==item["identity"],"whole successor derivation record")
        record=json.loads(record_raw);path=record["label"];basis=read(evidence/replaced[path])
        need(pin(basis)==record["original"] and pin(raw[path])==record["derived"],"exact predecessor and successor source bodies")
        forward=basis.decode()
        for change in record["changes"]:
            need(forward.count(change["before"])==change["count"],"whole successor replacement occurrences")
            forward=forward.replace(change["before"],change["after"])
        need(forward.encode()==raw[path],"whole successor forward source derivation")
        inverse=forward
        for change in reversed(record["changes"]):
            need(inverse.count(change["after"])==change["count"],"whole successor inverse occurrences")
            inverse=inverse.replace(change["after"],change["before"])
        need(inverse.encode()==basis,"whole successor source inverse")
        successor_inverses.append(dict(path=path,original=record["original"],derived=record["derived"],complete_inverse=True))
    need({item["path"] for item in successor_inverses}=={"compare.py","source_check.py","native/native.py"},
         "all three actual code successor inverses")
    old_comparison=ast.parse(read(evidence/"basis-compare.py"));new_comparison=ast.parse(raw["compare.py"])
    def comparison_functions(tree):
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
        return {n.name:ast.dump(n,include_attributes=False) for n in main.body if isinstance(n,ast.FunctionDef) and n.name in ("tensor","group","phase")}
    need(comparison_functions(old_comparison)==comparison_functions(new_comparison) and len(comparison_functions(new_comparison))==3,
         "entire original numerical, metadata and phase comparison expressions unchanged")
    inverses=[]
    for directory,name,basis in (("native","public_wire","basis-public-wire"),("native","native","basis-native"),("native","run_native","basis-run-native"),("reference","collect","basis-collect"),("reference","run","basis-run")):
        path=directory+"/"+name+".py";old=raw[directory+"/"+basis+".py"];record=json.loads(raw[directory+"/"+name+"-derivation.json"])
        need(pin(old)==record["original"] and pin(raw[path])==record["derived"],"complete original and successor input identities")
        forward=old.decode()
        for change in record["changes"]:
            need(forward.count(change["before"])==change["count"],"all full original replacement occurrences")
            forward=forward.replace(change["before"],change["after"])
        need(forward.encode()==raw[path],"entire forward source derivation")
        inverse=forward
        for change in reversed(record["changes"]):
            need(inverse.count(change["after"])==change["count"],"all full inverse occurrences")
            inverse=inverse.replace(change["after"],change["before"])
        need(inverse.encode()==old,"entire original source recovered")
        inverses.append(dict(path=path,original=pin(old),derived=pin(raw[path]),complete_original_inverse=True))
    constants=("RESOURCE","SUPERVISOR","LIMITS","BAD")
    need(literals(raw["native/run_native.py"],constants)==literals(raw["native/basis-run-native.py"],constants),"all original process and resource bounds unchanged")
    need(pin(raw["native/basis-resource.py"])==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"unchanged entire resource implementation")
    need(pin(raw["reference/observer.py"])==dict(bytes=6809,sha256="c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7"),"unchanged original fourteen-field reference observer")
    need(pin(raw["basis-e2e-cases.json"])==dict(bytes=24548,sha256="173918a537c3b44476612e75d909998361e8b897fef8751df1b78c73d56ab0bb"),"complete original twelve-case literal baseline")
    for directory,index in (("native","native-source-manifest.json"),("reference","source-index.json")):
        doc=json.loads(raw[directory+"/"+index]);children={p.name for p in (HERE/directory).iterdir()}
        need(children==set(doc["files"])|{index},"complete inner source population")
        for name,want in doc["files"].items():need(pin(raw[directory+"/"+name])==want,"complete inner source identity")
    need(raw["cases.json"]==raw["native/cases.json"]==raw["reference/cases.json"],"same literal bytes in native and fixed reference")
    plan=json.loads(raw["cases.json"]);G=module(HERE/"make_cases.py","independent_literal_matrix")
    need(G.make()==plan,"entire matrix reconstructed from original literal inputs")
    need(len(plan["cases"])==plan["expected_case_count"]==48 and plan["expected_cycle_count"]==384 and plan["expected_snapshot_count"]==3936,"complete independent matrix census")
    names=set();combos=set();graphs=updates=none=zero=0
    for c in plan["cases"]:
        need(c["name"] not in names,"unique case");names.add(c["name"])
        o=c["options"];combos.add((c["default_scalar_dtype"],o["centered"],bool(o["momentum"]),o["maximize"],c["reduction"]))
        need([x["action"] for x in c["cycles"]]==["none","ce","zero_grad","none","ce","zero_grad","none","ce"],"all unchanged training transitions")
        need([x["backward_opcode"] for x in c["cycles"] if x["action"]=="ce"]==[57,58,57],"ordinary and partial real backwards")
        need(c["expected_updates"]==5 and c["expected_snapshot_count"]==40+14*(2+int(o["centered"])+int(bool(o["momentum"]))),"snapshot and state census independent of measured output")
        for source in [c["parameter"],c["target"],c["weight"]]+[x["seed"] for x in c["cycles"] if x["action"]=="ce"]:
            width=4 if source["dtype"]==0 else 8
            need(source["dtype"] in (0,2) and len(bytes.fromhex(source["raw_hex"]))==math.prod(source["shape"])*width,"complete typed literal extent")
        graphs+=3;updates+=5;none+=3;zero+=2
    need(len(combos)==48 and (graphs,updates,none,zero)==(144,240,144,96),"all declared combinations and transitions")
    W=module(HERE/"native/public_wire.py","literal_public_factory_controls")
    class Capture:
        def issue(self,body,opcodes):
            self.body=body;need(opcodes==[97],"ordinary factory opcode");return [dict(value=1,payload=b"")]
    checks=0
    for description in (plan["cases"][0]["parameter"],plan["cases"][0]["target"],plan["cases"][0]["weight"]):
        obj=Capture();need(W.Session.create(obj,description)==1,"literal factory control")
        body=obj.body;cfg=struct.unpack_from("<8Q",body,96);record=struct.unpack_from("<8Q",body,32)
        need(record[:3]==(97,description["dtype"],96) and cfg[0]==len(description["shape"]) and cfg[1]==description["requires"] and cfg[6]==160 and body[160:].hex()==description["raw_hex"] and cfg[7]==len(body)-160,"all actual literal packet bytes");checks+=1
    invalid=dict(plan["cases"][0]["target"],requires=1)
    try:W.Session.create(Capture(),invalid)
    except ValueError:checks+=1
    else:raise AssertionError("integer requires_grad was accepted by literal producer")
    for name,data in raw.items():need(read(HERE/name)==data,"all source inputs unchanged")
    need(read(HERE/"source-manifest.json")==manifest_raw,"whole manifest unchanged")
    report=dict(schema="heptatorch.weighted-ce-rmsprop-saved-geometry.source-admission.v2",status="PASS_FROZEN_SOURCE_AND_LITERAL_APPLICATION_MATRIX",files=len(raw),source_manifest=pin(manifest_raw),cases=48,cycles=384,snapshots=3936,complete_source_inverses=inverses,successor_source_inverses=successor_inverses,complete_thirty_file_predecessor_inverse=True,original_numerical_comparison_unchanged=True,public_literal_controls=checks,original_resource_limits_unchanged=True,original_eleven_fixed_reference_predicates_preserved=True,native_executed=False,Torch_executed=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
    with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
