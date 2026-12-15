#!/usr/bin/env python3
"""Exercise real empty gradient lifetimes; keep the original negative cases unchanged."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BORROWED = {
    "tests/typed_backward_branching_v1/run.py": "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58",
    "tests/typed_backward_branching_v1/scenarios.py": "0350ff3a08fdcff70af093e5c5391523df548b0625cd77282b104bdc8cad6db1",
    "tests/typed_backward_original_finite_v1/run.py": "da94e5a653865e8ff5dd4fdb2423db57574fb035c777f445587a7be2a1f7a3a6",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True)+"\n")


def make_leaf_type(B):
    class EmptyLeaf(B.Case):
        def __init__(self, dtype, rank, wire, observer, binary, output):
            shape = [0] + [1]*(rank-1)
            base = B.S.descriptor(dtype, shape, [])
            seed = B.S.descriptor(dtype, shape, [4], offset=1, step=[2]+[1]*(rank-1))
            bad = B.S.descriptor(dtype, [1,0]+[1]*(rank-2), [])
            spec = dict(name=f"empty220-d{dtype}-r{rank}", dtype=dtype, rank=rank,
                        base=base, views={}, seeds=dict(seed=seed, bad=bad))
            super().__init__(spec, wire, observer, binary, output)
            self.public, self.owned, self.active = set(), set(), None
            self.descriptors = dict(base=base, seed=seed, bad=bad)
            self.versions = {}
            self.backwards = 0

        def audit_empty(self, label):
            commands, names = [], sorted(self.public)
            for name in names:
                op, query, read = (220,4,5) if name.startswith("grad") else (211,2,3) if name in ("base","view") else (147,2,3)
                commands += [(op,1,query,self.tokens[name],0,0,0,0),(op,1,read,self.tokens[name],0,0,0,0)]
            replies = self.call(commands,label+"-read",readonly=True) if commands else []
            owner = self.session.owner();self.retain_owner(label,owner)
            memory = self.observer.Memory(owner["bytes"])
            owned = {name:B.decode(memory,self.tokens[name],name in self.public,self.observer) for name in self.owned}
            need(memory.live_tensor_count()==len(owned),"all empty lifecycle Tensor objects accounted")
            need(memory.geometry_holds()=={x["descriptor"][13]:x["node"] for x in owned.values()},"all exact geometry Holds")
            for name,value in owned.items():
                n=value["descriptor"];image=value["image"];desc=self.descriptors[name]
                need(image["numel"]==0 and image["logical_hex"]=="" and image["shape"]==desc["shape"]
                     and image["strides"]==desc["strides"] and image["storage_offset_elements"]==desc["offset"],
                     (label,name,"complete empty geometry"))
                need(value["data"]==B.S.quarter_bytes(desc["data"],desc["dtype"]),"whole physical data, including seed prefix")
                strong=sum(x["descriptor"][27]==n[27] for x in owned.values())
                versions=sum(x["descriptor"][28]==n[28] for x in owned.values())
                need(value["storage"][5:8]==(strong,1,0) and value["version"][3]==versions,"all Storage/Version reference counts")
                need(image["version"]==self.versions.get(name,0),"exact unchanged empty object Version")
                if name=="base":
                    views=int("view" in owned)
                    need(n[5]==0 and n[11]==n[75]==views and n[26]==2*views,"exact retained empty leaf edges")
                    need(n[45]==int(self.active is not None) and n[48]==(owned[self.active]["node"] if self.active else 0)
                         and n[49]==(owned[self.active]["descriptor"][40] if self.active else 0),"real defined gradient binding/incarnation")
                elif name=="view":
                    base=owned["base"];bn=base["descriptor"]
                    need(n[5]==44 and n[6]==base["node"] and n[9]==n[51]==n[83]==1 and n[34]==0
                         and n[80:83]==(base["node"],bn[40],0) and n[27:29]==bn[27:29],"real retained identity view")
                elif name.startswith("grad"):
                    bound=int(name==self.active)
                    need(n[4]==n[5]==n[51]==n[83]==0 and n[26]==n[50]==bound,"empty gradient ownership, not None")
                    if "base" in owned:
                        bn=owned["base"]["descriptor"]
                        need(n[27]!=bn[27] and n[28]!=bn[28],"independent empty gradient Storage and Version")
                else:
                    need(n[4]==n[5]==n[26]==n[51]==n[83]==0,"noAD empty seed stays independent")
            for i,name in enumerate(names):
                value=owned[name];n=value["descriptor"];im=value["image"];query,read=replies[2*i:2*i+2]
                words=struct.unpack("<"+"Q"*(len(query["payload"])//8),query["payload"])
                expected=(1,im["dtype"],len(im["shape"]),0,im["storage_offset_elements"],im["storage_elements"],
                          n[27],n[28],im["version"],n[4],n[51],n[83],n[13],n[14],*im["shape"],*im["strides"])
                result=self.tokens[name] if query["opcode"] in (147,211) else 1
                need(words==expected and query["value"]==read["value"]==result and not read["payload"],
                     (label,name,"complete public metadata and defined zero-byte raw reply",words,expected,query["value"],read["value"],result))
            arena=self.observer.arena.inspect(memory,reclaimed=not owned)
            holds={x["descriptor"][13] for x in owned.values()}|{x["hold_token"] for x in arena["descriptor_pages"]}
            storage={x["descriptor"][27] for x in owned.values()}|{memory.row(6,h)[2] for h in holds}
            tables=self.observer.arena.live_tables(memory)
            expected={"1":{self.tokens[n] for n in self.owned},"2":storage,"3":{x["descriptor"][28] for x in owned.values()},
                      "4":set(),"5":set(),"6":holds,"7":set(),"8":set()}
            need(all(set(tables[k])==v for k,v in expected.items()),"complete eight-table ownership population")
            self.events.append(dict(label=label,public=names,owned=sorted(self.owned),binding=self.active,
                                    versions={name:x["image"]["version"] for name,x in owned.items()}))

        def execute_empty(self):
            for name in ("base","seed","bad"):
                self.construct(name,self.descriptors[name]);self.public.add(name);self.owned.add(name)
            row,=self.call([(202,1,1,self.tokens["base"],0,0,0,0)],"enable-empty-leaf")
            need(row["value"]==self.tokens["base"],"real empty requires-grad leaf")
            geo=B.geometry(self.spec["base"])
            row,=self.call([(211,1,1,self.tokens["base"],self.wire.Payload(geo),len(geo),0,0)],"identity-view")
            need(row["value"] and row["value"] not in self.tokens.values(),"real distinct empty identity view")
            self.tokens["view"]=row["value"];self.public.add("view");self.owned.add("view")
            self.descriptors["view"]=self.spec["base"]
            command=(220,1,1,self.tokens["view"],self.tokens["seed"],1,0,0)
            self.audit_empty("initial")
            self.call([(220,1,1,self.tokens["view"],self.tokens["bad"],1,0,0)],"zero-count-shape-mismatch",error=2)
            self.call([(220,1,1,self.tokens["base"],self.tokens["seed"],1,0,0)],"empty-root-is-still-not-view",error=2)
            self.call([(*command[:5],0,0,0)],"retain-false",error=7)
            self.call([command,(220,1,99,0,0,0,0,0)],"empty-first-backward-late-rollback",error=7)
            for label,name in [("first","grad0"),("accumulate","grad0"),("rebind","grad1"),("private-leaf","grad1")]:
                if label=="rebind":
                    self.ack([(220,1,3,self.tokens["base"],0,0,0,0)],"clear-real-empty-binding")
                    self.active=None
                    row,=self.call([(220,1,2,self.tokens["base"],0,0,0,0)],"None-after-clear",readonly=True)
                    need(row["value"]==0 and not row["payload"],"None differs from a defined zero-byte gradient")
                    self.audit_empty("old-empty-gradient-retained")
                if label=="private-leaf":
                    self.ack([(211,1,4,self.tokens["base"],0,0,0,0)],"drop-leaf-public-handle")
                    self.public.remove("base")
                    self.audit_empty("private-empty-leaf")
                self.ack([command],label+"-backward")
                self.backwards+=1
                self.active=name;self.versions[name]=self.versions.get(name,0)+1
                if "base" in self.public:
                    row,=self.call([(220,1,2,self.tokens["base"],0,0,0,0)],label+"-publish")
                    need(row["value"] and not row["payload"],"empty grad is a nonzero actual handle")
                    if name in self.tokens:need(row["value"]==self.tokens[name],"accumulation preserves empty gradient identity")
                    else:
                        need(row["value"] not in self.tokens.values(),"clear and rebind allocates distinct empty gradient")
                        self.tokens[name]=row["value"];self.public.add(name);self.owned.add(name)
                        self.descriptors[name]=self.spec["base"]
                    again,=self.call([(220,1,2,self.tokens["base"],0,0,0,0)],label+"-republish",readonly=True)
                    need(again==row,"published empty gradient getter is idempotent")
                self.audit_empty(label)
            self.ack([(211,1,4,self.tokens["view"],0,0,0,0)],"drop-final-view")
            self.public.remove("view");self.owned.remove("view");self.owned.remove("base");self.active=None
            self.audit_empty("private-leaf-and-binding-reclaimed")
            for name in ("seed","bad","grad0","grad1"):
                op,action=(220,6) if name.startswith("grad") else (147,5)
                self.ack([(op,1,action,self.tokens[name],0,0,0,0)],"release-"+name)
                self.public.remove(name);self.owned.remove(name)
            self.audit_empty("all-eight-tables-reclaimed")
            need(self.backwards==4 and self.refusals==4,"complete empty220 update/refusal denominator")
            self.session.finish();self.save()
            return dict(name=self.spec["name"],status="PASS_NATIVE_EMPTY220_LIFECYCLE",backwards=self.backwards,
                        rejected_frames=self.refusals,frames=self.session.frames,real_gradient_objects=2,
                        private_leaf_backward=True,final_eight_tables_reclaimed=True)

    return EmptyLeaf


def chain_specs(S):
    for dtype in (5,6):
        for rank in (5,17,64):
            for shared in (False,True):
                shape=[0]+[1]*(rank-1)
                base=S.descriptor(dtype,shape,[])
                views={}
                if shared:views["stem"]=S.descriptor(dtype,shape,[],parent="base")
                parent="stem" if shared else "base"
                for name,ancestor in [("left_parent",parent),("right_parent",parent),
                                      ("left","left_parent"),("right","right_parent")]:
                    views[name]=S.descriptor(dtype,shape,[],parent=ancestor)
                seeds=dict(seed_left=S.descriptor(dtype,shape,[4],step=[2]+[1]*(rank-1),offset=1),
                           seed_right=S.descriptor(dtype,shape,[]),
                           seed_bad=S.descriptor(dtype,[1,0]+[1]*(rank-2),[]))
                yield dict(name=f"empty221-d{dtype}-r{rank}-"+("shared" if shared else "siblings"),
                           dtype=dtype,rank=rank,shared=shared,base=base,views=views,seeds=seeds)


def make_chain_type(B):
    class EmptyModel(B.S.Model):
        def apply(self, action):
            if action[0]!="backward":
                return super().apply(action)
            _,name,seed=action
            need(B.S.logical_values(self.descriptors[seed])==[],"independent empty contribution has no values")
            need(self.descriptors[name]["shape"]==self.spec["base"]["shape"],"fixed empty identity branch")
            if self.active is None:
                self.active="grad"+str(len(self.gradients))
                self.gradients[self.active]=[]
                self.versions[self.active]=0
                self.public[self.active]=None
            self.versions[self.active]+=1
            self.descriptors[self.active]=B.S.descriptor(self.spec["dtype"],self.spec["base"]["shape"],[])

    class EmptyChain(B.Case):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.model=EmptyModel(self.spec)

    return EmptyChain


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use native observer Python -I -S -B")
    root=args.repository.resolve(strict=True);binary=args.binary.resolve(strict=True)
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    inputs={str(root/path):identity(root/path) for path in BORROWED}
    for path,pin in BORROWED.items():need(inputs[str(root/path)]["sha256"]==pin,"complete original borrowed producer: "+path)
    inputs[str(HERE/"run.py")]=identity(HERE/"run.py")
    B=load(root/"tests/typed_backward_branching_v1/run.py","empty_borrowed")
    wire,observer,dependencies=B.dependencies(root)
    report=dict(schema="heptatorch.typed-empty-backward.native-lifecycle.v1",status="RUNNING",
                binary=identity(binary),inputs=inputs,dependencies=dependencies,cases=[],
                actual_torch_executed=False,actual_torch_comparison=False,
                original_branching_inputs_or_math_replayed=False,original_finite284_replayed=False,
                mathematical_empty_contribution_model=True,full_pytorch_rewrite_complete=False)
    current=None
    try:
        Leaf=make_leaf_type(B)
        for dtype in (5,6):
            for rank in (5,64):
                current=Leaf(dtype,rank,wire,observer,binary,output/f"leaf-d{dtype}-r{rank}")
                row=current.execute_empty();current=None;report["cases"].append(row)
                print(json.dumps(row,sort_keys=True),flush=True)
        Chain=make_chain_type(B)
        for spec in chain_specs(B.S):
            current=Chain(spec,wire,observer,binary,output/spec["name"])
            row=current.execute();current=None
            row["status"]="PASS_NATIVE_EMPTY221_BRANCHING_LIFECYCLE"
            row["backwards"]=7
            row["empty_gradient_objects"]=2
            row["original_structural_lifetime_and_rollback_predicates_unchanged"]=True
            report["cases"].append(row)
            print(json.dumps({k:row[k] for k in ("name","status","frames","backwards","rollbacks")},sort_keys=True),flush=True)
        command=[sys.executable,"-I","-S","-B",str(root/"tests/typed_backward_original_finite_v1/run.py"),
                 "--binary",str(binary),"--output",str(output/"original-empty-view-refusals"),
                 "--repository",str(root),"--case","leaf:123","--case","leaf:131"]
        process=subprocess.run(command,capture_output=True,timeout=120)
        (output/"original-refusals.stdout").write_bytes(process.stdout)
        (output/"original-refusals.stderr").write_bytes(process.stderr)
        report["original_refusals_process"]=dict(argv=command,exit_code=process.returncode,
            stdout=identity(output/"original-refusals.stdout"),stderr=identity(output/"original-refusals.stderr"))
        need(process.returncode==0,"unchanged original empty-view refusal producer succeeds")
        path=output/"original-empty-view-refusals/report.json";negative=json.loads(path.read_bytes())
        need(negative["cases_executed"]==2 and not negative["complete284"]
             and {r["index"] for r in negative["cases"]}=={123,131}
             and all(r["status"]=="PASS_NATIVE_RETAINED_REFUSAL" and r["original_refusal"]=="empty_view"
                     and not r["original_expected_result_changed"] and r["final_eight_tables_reclaimed"]
                     for r in negative["cases"]),"both unchanged original refusals and their entire Owner predicates")
        need(len(report["cases"])==16 and sum(r["backwards"] for r in report["cases"])==100,
             "complete 4 leaf plus 12 branching empty lifecycle population")
        need(identity(binary)==report["binary"],"executed native identity unchanged")
        need(all(identity(Path(p))==v for p,v in inputs.items()),"every complete producer unchanged")
        report.update(status="PASS_NATIVE_EMPTY_GRADIENT_LIFECYCLES_AND_ORIGINAL_REFUSALS",
            leaf_cases=4,chain_cases=12,backwards=100,original_negative_cases=2,
            original_negative_report=identity(path),all_eight_table_reclamation_checks_passed=True,
            empty_gradient_never_substituted_with_none=True)
    except BaseException as error:
        report.update(status="FAIL_NATIVE_EMPTY_GRADIENT_LIFECYCLES",error=repr(error),traceback=traceback.format_exc())
        if current is not None:current.abort()
        raise
    finally:
        dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","leaf_cases","chain_cases","backwards","original_negative_cases")},sort_keys=True))


if __name__=="__main__":
    main()
