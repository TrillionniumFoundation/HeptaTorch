#!/usr/bin/env python3
"""Exact actual-Torch weight decay with full typed state and lifetime comparison."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE_SHA="7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42"
BRANCH_SHA="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA="7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"

def need(ok,message):
    if not ok: raise AssertionError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(path):
    p=Path(path).absolute();raw=p.read_bytes()
    return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result
def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def words(raw):
    need(len(raw)%8==0,"complete word payload")
    return list(struct.unpack("<"+"Q"*(len(raw)//8),raw))
def packed(values): return struct.pack("<"+"Q"*len(values),*values)

def read_reference(directory,fixtures):
    report=json.loads((directory/"report.json").read_text())
    need(report["schema"]=="heptatorch.typed-owned-sgd-weight-decay.actual-reference.v1"
        and report["status"]=="PASS_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY_REFERENCE"
        and report["actual_torch_executed"] and not report["arithmetic_model_executed"]
        and report["cases"]==216,"complete actual reference mandatory")
    need(report["maximize_values"]==[False,True] and report["actual_negative_gradient_stages"]
        and not report["negative_lr_substitution"] and report["actual_weight_decay_out_of_place_stages"],
        "actual weight decay and maximize use observed independent stages")
    need(report["torch_version"]=="2.15.0+cpu"
        and report["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        and report["cpu_capability"]=="AVX2"
        and not report["foreach"] and not report["fused"] and not report["differentiable"],
        "fixed actual Torch execution")
    need(report["exact_official_wheel_and_installed_members_verified"]
        and report["immutable_members_before_after_equal"] and report["immutable_installed_members"]==12567,
        "complete immutable official members")
    need((directory/"installed-before.json").read_bytes()==(directory/"installed-after.json").read_bytes(),
        "unchanged complete official-member records")
    for name in ("cases.py","reference.py"):
        need(report["source_files"][name]==sha((HERE/name).read_bytes()),"exact actual producer "+name)
    raw=(directory/"observations.jsonl.gz").read_bytes()
    need(dict(bytes=len(raw),sha256=sha(raw))==report["observations"],"complete original observations")
    rows=[json.loads(line) for line in gzip.decompress(raw).splitlines()]
    samples=fixtures.cases()
    need(len(rows)==len(samples)==216 and fixtures.digest(samples)==fixtures.FROZEN_SHA256==report["population_sha256"],
        "whole independent population")
    for sample,row in zip(samples,rows):
        need(row["input"]==sample and row["input_sha256"]==fixtures.digest(sample)
            and row["actual_torch_executed"] and row["status"]=="OBSERVED_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY"
            and [e["label"] for e in row["events"]]==fixtures.LABELS,"complete unmodified actual schedule")
    domain_raw=(directory/"domain-observations.jsonl.gz").read_bytes()
    need(dict(bytes=len(domain_raw),sha256=sha(domain_raw))==report["domain_observations"],"complete separate actual domain observations")
    domain_rows=[json.loads(line) for line in gzip.decompress(domain_raw).splitlines()]
    domains=fixtures.domain_cases()
    need(len(domain_rows)==len(domains)==24 and fixtures.digest(domains)==fixtures.DOMAIN_SHA256==report["domain_population_sha256"],
        "independent narrowing-overflow domain population")
    need(all(row["input"]==sample and row["input_sha256"]==fixtures.digest(sample) and row["actual_torch_executed"]
        for sample,row in zip(domains,domain_rows)),"unmodified actual domain inputs")
    return samples,rows,dict(report=identity(directory/"report.json"),
        observations=identity(directory/"observations.jsonl.gz"),population_sha256=fixtures.FROZEN_SHA256)

def make_case(base):
    class Case(base.Case):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.optimizer=None
            self.mismatches=[]
            self.zero_false=0
            self.group_inventory=[]
            self.state_inventory=[]

        def config(self):
            return [self.sample[k] for k in ("lr_f32_bits","momentum_f32_bits","dampening_f32_bits","weight_decay_f32_bits")]+[int(self.sample["nesterov"]),int(self.sample["maximize"])]

        def construct_optimizer(self,config=None,parameter=None):
            cfg=self.config() if config is None else config
            param=self.tokens["parameter"] if parameter is None else parameter
            group=[1,1,0,0,0,0,0,0,0,param]
            return (71,3,self.wire.Payload(packed(cfg)),self.wire.Payload(packed(group)),0,0,0,0)

        def setup(self):
            super().setup()
            row,=self.call([self.construct_optimizer()],"create-owned-optimizer")
            need((row["value"]>>24)&255==8 and words(row["payload"])==[1,1,1,0],
                "one real kind3 owned optimizer and exact group inventory")
            self.optimizer=row["value"]

        def sgd(self): return (72,self.optimizer)
        def controls(self):
            config=self.config()
            wrong=[]
            for label,index,value in (("negative-lr",0,0xbf800000),("nan-lr",0,0x7fc00000),
                ("upper-lr-bits",0,config[0]|(1<<32)),("negative-momentum",1,0xbf800000),
                ("infinite-momentum",1,0x7f800000),("nan-momentum",1,0x7fc00000),
                ("invalid-boolean",4,2),("negative-weight-decay",3,0xbf800000),
                ("nan-weight-decay",3,0x7fc00000),("infinite-weight-decay",3,0x7f800000),
                ("upper-weight-decay-bits",3,config[3]|(1<<32))):
                changed=list(config);changed[index]=value
                wrong.append((label,self.construct_optimizer(changed)))
            wrong.append(("nonleaf-parameter",self.construct_optimizer(parameter=self.tokens["alias"])))
            for label,command in wrong:
                self.call([command],"invalid-"+label,error=7)

        def clear(self,label):
            bad=(229,1,99,self.tokens["parameter"],0,0,0,0)
            self.call([(73,self.optimizer,1),bad],label+"-late-rollback",error=7)
            self.ack([(73,self.optimizer,1)],label)
            self.active=None
            row,=self.call([(220,1,2,self.tokens["parameter"],0,0,0,0)],label+"-none",readonly=True)
            need(row["value"]==0 and not row["payload"],"real gradient unbound")

        def none_step(self,label):
            rows=self.call([self.sgd()],label,readonly=True)
            need(all(r["value"]==1 and not r["payload"] for r in rows),"exact readonly owned step acknowledgment")
            self.none_steps+=1

        def publish_buffer(self):
            if not self.sample["momentum_f32_bits"] or "momentum" in self.tokens: return
            row,=self.call([(77,self.optimizer,0,0,0)],"publish-real-momentum")
            need(row["value"] and not row["payload"] and row["value"] not in self.tokens.values(),"distinct real state Tensor")
            self.tokens["momentum"]=row["value"]
            # Only an identity permutation is used here. Its complete geometry,
            # _base, view flags and storage/version identity must match the
            # frozen actual identity-as_strided observation exactly.
            axes=packed(list(range(self.sample["rank"])))
            alias,=self.call([(159,1,2,row["value"],self.wire.Payload(axes),self.sample["rank"],0,0)],
                "retain-momentum-identity-view")
            need(alias["value"] and not alias["payload"] and alias["value"] not in self.tokens.values(),"distinct real state view")
            self.tokens["momentum-alias"]=alias["value"]

        def update(self,label):
            bad=(229,1,99,self.tokens["parameter"],0,0,0,0)
            self.call([self.sgd(),bad],label+"-late-rollback",error=7)
            self.ack([self.sgd()],label)
            self.updates+=1
            self.publish_buffer()

        def compare_images(self,label,actual,expected):
            if actual==expected: return
            def compare(path,a,b):
                if type(a)!=type(b):
                    self.mismatches.append(dict(event=label,field=path,actual=a,expected=b));return
                if isinstance(a,dict):
                    need(set(a)==set(b),("image field inventory",path))
                    for key in a: compare(path+"."+key,a[key],b[key])
                elif isinstance(a,list):
                    if len(a)!=len(b):
                        self.mismatches.append(dict(event=label,field=path,actual=a,expected=b))
                    else:
                        for i,(left,right) in enumerate(zip(a,b)): compare(path+"["+str(i)+"]",left,right)
                elif a!=b: self.mismatches.append(dict(event=label,field=path,actual=a,expected=b))
            compare("images",actual,expected)

        def audit(self,label):
            expected,=[e for e in self.reference["events"] if e["label"]==label]
            names=["parameter","alias",*self.gradients]
            if "momentum" in self.tokens: names+=["momentum","momentum-alias"]
            commands=[]
            for name in names:
                op,query,read=(220,4,5) if name.startswith("gradient-") else (147,2,3) if name.startswith("momentum") else (211,2,3)
                commands.extend([(op,1,query,self.tokens[name],0,0,0,0),(op,1,read,self.tokens[name],0,0,0,0)])
            replies=self.call(commands,label+"-public-read",readonly=True)
            if self.optimizer is not None:
                group,state,publish=self.call([(74,self.optimizer,0),(76,self.optimizer,0,0),(77,self.optimizer,0,0,0)],
                    label+"-optimizer-read",readonly=True)
                self.group_inventory.append(dict(label=label,words=words(group["payload"])))
                self.state_inventory.append(dict(label=label,words=words(state["payload"])))
            memory=self.observer.Memory(self.owner(label)["bytes"])
            physical={name:self.borrowed.decode(memory,self.tokens[name],True,self.observer) for name in names}
            images={name:self.image(value) for name,value in physical.items()}
            actual=dict(parameter=images["parameter"],alias=images["alias"],
                gradient=None if self.active is None else images[self.active],
                retained_gradients=[images[name] for name in self.gradients],
                momentum_buffer=images.get("momentum"),momentum_alias=images.get("momentum-alias"))
            self.compare_images(label,actual,expected["images"])
            parameter,alias=physical["parameter"],physical["alias"]
            pn,an=parameter["descriptor"],alias["descriptor"]
            has_state="momentum" in self.tokens
            owned_refs=(1+int(has_state)) if self.optimizer is not None else 0
            need(pn[39]==owned_refs and pn[26]==2+owned_refs and pn[11]==pn[75]==1,
                "all exact parameter graph and optimizer owner references")
            need(an[27:29]==pn[27:29] and an[5]==44 and an[80:83]==(parameter["node"],pn[40],0),
                "parameter alias retains original saved Version and shared storage")
            need(pn[45]==int(self.active is not None)
                and pn[48]==(physical[self.active]["node"] if self.active else 0)
                and pn[49]==(physical[self.active]["descriptor"][40] if self.active else 0),"exact gradient binding")
            for name,value in physical.items():
                n=value["descriptor"]
                strong=sum(other["descriptor"][27]==n[27] for other in physical.values())
                versions=sum(other["descriptor"][28]==n[28] for other in physical.values())
                need(value["storage"][5:8]==(strong,1,0) and value["version"][3]==versions,
                    "every exact Storage and Version owner counted")
                if name.startswith("gradient-"):
                    need(n[26]==n[50]==int(name==self.active) and n[39]==0,"retained and bound gradient lifetimes")
                if name=="momentum":
                    need(n[39]==int(self.optimizer is not None) and n[75]==1
                        and n[26]==n[39]+n[75] and n[50]==0,
                        "real optimizer and real view retain independent references to momentum")
                    need(n[27]!=pn[27] and n[28]!=pn[28]
                        and all(n[27]!=physical[g]["descriptor"][27] for g in self.gradients),
                        "state is independent of parameter and all gradients")
                if name=="momentum-alias":
                    root=physical["momentum"]
                    need(n[51]==n[83]==1 and n[5]==n[4]==0
                        and n[80:83]==(root["node"],root["descriptor"][40],0)
                        and n[27:29]==root["descriptor"][27:29],"complete true noAD momentum view and original saved Version")
            for index,name in enumerate(names):
                value,n=physical[name]["image"],physical[name]["descriptor"]
                query,read=replies[2*index:2*index+2]
                required=[1,value["dtype"],self.sample["rank"],value["numel"],value["storage_offset_elements"],
                    value["storage_elements"],n[27],n[28],value["version"],n[4],n[51],
                    (self.tokens["momentum"] if name=="momentum-alias" else 0) if query["opcode"]==147 else n[83],n[13],n[14],
                    *value["shape"],*value["strides"]]
                need(words(query["payload"])==required and read["payload"].hex()==value["logical_hex"],
                    "complete native public metadata agrees with complete physical Owner")
                result=1 if query["opcode"]==220 else self.tokens[name]
                need(query["value"]==read["value"]==result,"exact public result identity")
            optimizer_holds=set()
            if self.optimizer is not None:
                rel=expected["relationships"]
                need(group["value"]==1 and words(group["payload"])==[0,1,*self.config(),pn[40],self.tokens["parameter"]],
                    "ordered public group inventory and original F32 configuration")
                mn=physical["momentum"]["descriptor"] if has_state else None
                need(state["value"]==int(rel["state_entry_exists"])==int(has_state)
                    and words(state["payload"])==[pn[40],int(has_state),mn[40] if has_state else 0,self.tokens.get("momentum",0)],
                    "actual lazy state presence, key, incarnation and public identity")
                need(publish["value"]==self.tokens.get("momentum",0) and not publish["payload"],
                    "repeated publication is idempotent without a retain")
                opt=memory.row(8,self.optimizer);optimizer_holds.add(opt[2])
                need(opt[3:]==(1,1,1,0,3),"exact optimizer kind and occurrence inventory")
                _,raw=memory.storage(memory.row(6,opt[2])[2])
                mnode=physical["momentum"]["node"] if has_state else 0
                need(words(raw)==[1,1,*self.config(),*self.config(),0,1,parameter["node"],pn[40],0,int(has_state),mnode,mn[40] if has_state else 0],
                    "entire optimizer allocation: defaults, group, parameter key and lazy state")
            need(memory.live_tensor_count()==len(names),"all live tensors accounted")
            need(memory.geometry_holds()=={p["descriptor"][13]:p["node"] for p in physical.values()},"all geometry holds accounted")
            arena=self.observer.arena.inspect(memory)
            holds={p["descriptor"][13] for p in physical.values()}|{p["hold_token"] for p in arena["descriptor_pages"]}|optimizer_holds
            storages={p["descriptor"][27] for p in physical.values()}|{memory.row(6,h)[2] for h in holds}
            tables=self.observer.arena.live_tables(memory)
            wanted={"1":set(self.tokens.values()),"2":storages,"3":{p["descriptor"][28] for p in physical.values()},
                "4":set(),"5":set(),"6":holds,"7":set(),"8":set() if self.optimizer is None else {self.optimizer}}
            need(all(set(tables[k])==v for k,v in wanted.items()),"complete eight-table ownership census")
            self.events.append(dict(label=label,actual_torch_images_equal=actual==expected["images"],
                parameter_version=actual["parameter"]["version"],momentum_version=None if not has_state else actual["momentum_buffer"]["version"],
                live_tensors=len(names),optimizer_alive=self.optimizer is not None))
        def zero_values(self):
            bad=(229,1,99,self.tokens["parameter"],0,0,0,0)
            self.call([(73,self.optimizer,0),bad],"zero-false-late-rollback",error=7)
            self.ack([(73,self.optimizer,0)],"zero-false")
            self.zero_false+=1

        def drop_optimizer(self):
            old=self.optimizer
            self.ack([(78,old)],"drop-owned-optimizer")
            self.optimizer=None
            self.call([(72,old)],"stale-optimizer",error=1)

        def reclaim(self):
            if "momentum" in self.tokens:
                self.ack([(147,1,5,self.tokens.pop("momentum-alias"),0,0,0,0),
                    (147,1,5,self.tokens.pop("momentum"),0,0,0,0)],"release-retained-state-and-view")
            super().reclaim()

        def execute(self):
            self.setup();self.audit("initial");self.controls()
            self.none_step("initial-none-step");self.audit("initial-none-step")
            self.install_gradient(0);self.audit("bound-0")
            self.update("update-0");self.audit("update-0")
            self.zero_values();self.audit("zero-false")
            self.update("zero-step");self.audit("zero-step")
            self.clear("middle-clear");self.audit("middle-clear")
            self.none_step("middle-none-step");self.audit("middle-none-step")
            for index in (1,2,3):
                if index>1:
                    self.clear(f"clear-{index}");self.audit(f"clear-{index}")
                self.install_gradient(index);self.audit(f"bound-{index}")
                self.update(f"update-{index}");self.audit(f"update-{index}")
            self.clear("final-clear");self.audit("final-clear")
            self.none_step("final-none-step");self.audit("final-none-step")
            self.drop_optimizer();self.audit("optimizer-dropped")
            self.reclaim();self.session.finish();self.closed=True
            need(self.updates==5 and self.none_steps==3 and self.zero_false==1 and self.refusals==23
                and len(self.events)==19,"all exact per-case schedule denominators")
            self.save()
            return dict(id=self.sample["id"],status="PASS_NATIVE_TYPED_OWNED_SGD_WEIGHT_DECAY_CASE" if not self.mismatches else "FAIL_ACTUAL_REFERENCE_MISMATCH",
                frames=self.session.frames,parameter_updates=self.updates,none_gradient_steps=self.none_steps,
                zero_false_steps=self.zero_false,exact_owner_refusals=self.refusals,actual_torch_events_compared=len(self.events),
                reference_mismatches=len(self.mismatches),owner_observations=len(self.owners),complete_reclamation=True)

        def save(self):
            super().save()
            dump(self.output/"reference-mismatches.json",self.mismatches)
            dump(self.output/"optimizer-inventories.json",dict(groups=self.group_inventory,states=self.state_inventory))
    return Case

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--case",action="append")
    parser.add_argument("--keep-going",action="store_true",help="Continue independent cases after a reference mismatch; final status remains FAIL.")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root,binary,output=args.repository.resolve(),args.binary.resolve(strict=True),args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    report=dict(schema="heptatorch.typed-owned-sgd-weight-decay.native.v1",status="RUNNING",binary=identity(binary),cases=[],
        complete216=False,actual_torch_executed_this_run=False,full_pytorch_rewrite_complete=False,
        state_view_operation="159 identity permutation; exact frozen identity-as_strided geometry only")
    current=None
    try:
        fixtures=load(HERE/"cases.py","typed_owned_native_fixtures")
        sources=[HERE/name for name in ("cases.py","reference.py","run.py")]
        base_path=root/"tests/typed_sgd_v1/run.py"
        branch_path=root/"tests/typed_backward_branching_v1/run.py"
        cas_path=root/"tests/rankn_views/owner_cas.py"
        for path,pin in ((base_path,BASE_SHA),(branch_path,BRANCH_SHA),(cas_path,CAS_SHA)):
            need(sha(path.read_bytes())==pin,"unchanged independent transport/reader "+str(path))
        base=load(base_path,"typed_owned_transport")
        borrowed=load(branch_path,"typed_owned_reader")
        wire,observer,dependencies=borrowed.dependencies(root)
        cas=load(cas_path,"typed_owned_cas").Writer(output/"owner-cas")
        sources.extend([base_path,branch_path,cas_path,root/"tests/typed_backward_branching_v1/scenarios.py"])
        pins={str(p):identity(p) for p in sources}
        report.update(producer_files=pins,dependencies=dependencies)
        (output/"producer").mkdir()
        for index,p in enumerate(sources):
            (output/"producer"/f"{index:02d}-{p.name}").write_bytes(p.read_bytes())
        samples,rows,binding=read_reference(args.reference,fixtures)
        report["actual_reference"]=binding
        chosen=list(range(len(samples)))
        if args.case:
            need(set(args.case)<={s["id"] for s in samples},"every selected case exists")
            chosen=[i for i in chosen if samples[i]["id"] in args.case]
        need(chosen,"nonempty case population")
        report.update(selected_case_ids=[samples[i]["id"] for i in chosen],
            unexecuted_case_ids=[samples[i]["id"] for i in range(len(samples)) if i not in chosen])
        Case=make_case(base)
        for index in chosen:
            current=Case(samples[index],rows[index],binary,output/samples[index]["id"],wire,observer,borrowed,cas)
            row=current.execute()
            report["cases"].append(row);current=None
            dump(output/"report.json",report);print(json.dumps(row,sort_keys=True),flush=True)
            if row["reference_mismatches"] and not args.keep_going:
                raise AssertionError("Actual reference mismatch: "+row["id"])
        need(identity(binary)==report["binary"] and all(identity(p)==pin for p,pin in pins.items()),"all image and producers unchanged")
        need(all(identity(pin["path"])==pin for pin in dependencies.values()),"all pinned borrowed dependencies unchanged")
        need(read_reference(args.reference,fixtures)[2]==binding,"complete actual reference unchanged")
        report.update(cases_executed=len(report["cases"]),complete216=len(chosen)==216,
            all_selected_cases_executed=True,all_inputs_unchanged=True,
            parameter_updates=sum(r["parameter_updates"] for r in report["cases"]),
            none_gradient_steps=sum(r["none_gradient_steps"] for r in report["cases"]),
            exact_owner_refusals=sum(r["exact_owner_refusals"] for r in report["cases"]),
            reference_mismatches=sum(r["reference_mismatches"] for r in report["cases"]),
            frames=sum(r["frames"] for r in report["cases"]),owner_storage=cas.report(),
            actual_reference_compared=True,all_selected_cases_reclaimed=True)
        report["status"]="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD_WEIGHT_DECAY" if not report["reference_mismatches"] else "FAIL_ACTUAL_REFERENCE_MISMATCH"
    except BaseException as error:
        if current is not None: current.abort()
        report.update(status="FAIL_TYPED_OWNED_SGD",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"]=time.monotonic()-started
        dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases_executed","complete216","reference_mismatches","frames")},sort_keys=True))
    if report["status"]!="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD_WEIGHT_DECAY": raise SystemExit(1)

if __name__=="__main__": main()
