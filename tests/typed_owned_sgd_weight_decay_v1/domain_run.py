#!/usr/bin/env python3
"""Observe alpha overflow boundaries without hiding Torch error-state side effects."""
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

def make_domain_case(implementation,base):
    Parent=implementation.make_case(base)
    class DomainCase(Parent):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.namespace_differences=[]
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
                need(state["value"]==int(has_state)
                    and words(state["payload"])==[pn[40],int(has_state),mn[40] if has_state else 0,self.tokens.get("momentum",0)],
                    "actual lazy state presence, key, incarnation and public identity")
                if state["value"] != int(rel["state_entry_exists"]):
                    self.namespace_differences.append(dict(event=label,
                        field="optimizer.state.parameter_entry_exists",
                        actual_native=bool(state["value"]),expected_actual_torch=rel["state_entry_exists"],
                        observed_torch_state_fields=rel["state_fields"],
                        native_entire_frame_rolled_back=True))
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

        def execute(self):
            self.setup();self.audit("initial");self.controls()
            self.none_step("initial-none-step");self.audit("initial-none-step")
            self.install_gradient(0);self.audit("bound-0")
            outcome=self.reference["step"]["status"]
            bad=(229,1,99,self.tokens["parameter"],0,0,0,0)
            self.call([self.sgd(),bad],"first-attempt-late-rollback",error=7)
            if outcome=="succeeded":
                self.ack([self.sgd()],"first-attempt")
                self.updates+=1;self.publish_buffer()
            else:
                need(outcome=="raised" and self.reference["step"]["type"]=="RuntimeError",
                    "actual domain exception is an observed Torch RuntimeError")
                self.call([self.sgd()],"first-attempt",error=7)
            self.audit("after-first-attempt")
            self.clear("cleanup-clear");self.drop_optimizer();self.reclaim()
            self.session.finish();self.closed=True
            self.save()
            need(len(self.events)==4 and self.none_steps==1 and self.updates==int(outcome=="succeeded"),
                "complete domain schedule and outcome")
            return dict(id=self.sample["id"],frames=self.session.frames,
                observed_torch_step=self.reference["step"],native_status=0 if outcome=="succeeded" else 7,
                parameter_updates=self.updates,none_gradient_steps=self.none_steps,
                reference_mismatches=len(self.mismatches),
                error_state_differences=self.namespace_differences,
                exact_owner_refusals=self.refusals,owner_observations=len(self.owners),
                complete_reclamation=True,
                status="OBSERVED_DOMAIN_WITH_OPEN_ERROR_STATE_DIFFERENCE" if self.namespace_differences
                       else "PASS_ACTUAL_TORCH_AND_NATIVE_DOMAIN_CASE")
        def save(self):
            super().save()
            dump(self.output/"namespace-differences.json",self.namespace_differences)
    return DomainCase

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root,binary,output=args.repository.absolute(),args.binary.absolute(),args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.typed-owned-sgd-weight-decay.domain-native.v1",status="RUNNING",
        binary=identity(binary),cases=[],complete24=False,full_pytorch_rewrite_complete=False,
        actual_torch_executed_this_run=False,original_actual_reference_changed=False)
    current=None
    try:
        implementation=load(HERE/"run.py","wd_domain_implementation")
        fixtures=load(HERE/"cases.py","wd_domain_fixtures")
        _,_,binding=implementation.read_reference(args.reference,fixtures)
        samples=fixtures.domain_cases()
        rows=[json.loads(line) for line in gzip.decompress((args.reference/"domain-observations.jsonl.gz").read_bytes()).splitlines()]
        need(all(row["constructor"]["status"]=="succeeded" for row in rows),"all actual finite-F32 constructors admitted")
        report["actual_reference"]=binding
        base_path=root/"tests/typed_sgd_v1/run.py"
        branch_path=root/"tests/typed_backward_branching_v1/run.py"
        cas_path=root/"tests/rankn_views/owner_cas.py"
        for p,pin in ((base_path,BASE_SHA),(branch_path,BRANCH_SHA),(cas_path,CAS_SHA)):
            need(identity(p)["sha256"]==pin,"unchanged independent helper")
        base=load(base_path,"wd_domain_base")
        borrowed=load(branch_path,"wd_domain_reader")
        wire,observer,dependencies=borrowed.dependencies(root)
        casmodule=load(cas_path,"wd_domain_cas")
        cas=casmodule.Writer(output/"owner-cas")
        sources=[HERE/name for name in ("cases.py","reference.py","run.py","domain_run.py")]
        sources += [base_path,branch_path,cas_path,root/"tests/typed_backward_branching_v1/scenarios.py"]
        pins={str(p):identity(p) for p in sources}
        report.update(producer_files=pins,dependencies=dependencies)
        (output/"producer").mkdir()
        for index,p in enumerate(sources):
            (output/"producer"/f"{index:02d}-{p.name}").write_bytes(p.read_bytes())
        DomainCase=make_domain_case(implementation,base)
        for sample,reference in zip(samples,rows):
            need(sample==reference["input"] and fixtures.digest(sample)==reference["input_sha256"],"exact domain input")
            current=DomainCase(sample,reference,binary,output/sample["id"],wire,observer,borrowed,cas)
            result=current.execute();current=None
            report["cases"].append(result)
            dump(output/"report.json",report)
            print(json.dumps(result,sort_keys=True),flush=True)
        need(identity(binary)==report["binary"] and all(identity(p)==pin for p,pin in pins.items()),"all producer/image bytes unchanged")
        need(all(identity(pin["path"])==pin for pin in dependencies.values()),"all borrowed dependencies unchanged")
        need(implementation.read_reference(args.reference,fixtures)[2]==binding,"full actual reference unchanged")
        reader=casmodule.Reader(output/"owner-cas")
        observations=logical_bytes=0
        owner_inputs={}
        for case in report["cases"]:
            p=output/case["id"]/"owners.json"
            cpath=output/case["id"]/"calls.json"
            owner_inputs[str(p)]=identity(p);owner_inputs[str(cpath)]=identity(cpath)
            values=json.loads(p.read_text());calls=json.loads(cpath.read_text())
            expected=55 if case["observed_torch_step"]["status"]=="succeeded" else 57
            need(len(values)==case["owner_observations"]==expected,"all independently counted domain Owner observations")
            labels=[r["label"] for r in values]
            required=[event for event in ("initial","initial-none-step","bound-0","after-first-attempt","all-reclaimed")]
            for call in calls:
                if "whole_owner_unchanged" in call:
                    required += [call["label"]+"-before",call["label"]+"-after"]
            need(sorted(labels)==sorted(required),"every readonly/refusal before/after and whole checkpoint has a snapshot")
            previous=0
            for value in values:
                need(previous<=value["frame"]<=case["frames"],"ordered complete physical observations")
                raw=reader.get(value["sha256"],value["length"])
                need(len(raw)==value["length"] and sha(raw)==value["sha256"],"complete Owner SHA readback")
                previous=value["frame"];observations+=1;logical_bytes+=len(raw)
        owners=list((output/"owner-cas/owners").glob("*.json"))
        blocks=list((output/"owner-cas/blocks").glob("*.gz"))
        storage=cas.report()
        need({p.stem for p in owners}==reader.used_owners and {p.stem for p in blocks}==reader.used_blocks,"complete CAS member census")
        need(observations==storage["actual_observations"] and logical_bytes==storage["cumulative_raw_bytes"]
            and len(owners)==storage["unique_owners"] and len(blocks)==storage["unique_blocks"],"complete evidence denominators")
        need(all(identity(Path(p))==pin for p,pin in owner_inputs.items()),"all recorded Owners unchanged during readback")
        errors=sum(case["reference_mismatches"] for case in report["cases"])
        differences=sum(len(case["error_state_differences"]) for case in report["cases"])
        need(errors==0,"all original actual tensor images including raw NaN bits match")
        report.update(complete24=len(report["cases"])==24,cases_executed=len(report["cases"]),
            successful_steps=sum(c["parameter_updates"] for c in report["cases"]),
            rejected_overflow_steps=sum(c["native_status"]==7 for c in report["cases"]),
            reference_image_mismatches=errors,torch_error_state_namespace_differences=differences,
            full_actual_state_differential_passed=differences==0,
            native_transactional_refusal_contract_preserved=True,
            frames=sum(c["frames"] for c in report["cases"]),
            exact_owner_refusals=sum(c["exact_owner_refusals"] for c in report["cases"]),
            all_raw_owner_observations_read_back=observations,owner_storage=storage,
            exact_manifest_and_block_census=True,all_inputs_unchanged=True)
        report["status"]="OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE" if differences else "PASS_ACTUAL_TORCH_AND_NATIVE_WEIGHT_DECAY_DOMAIN"
        report["scope"]="Tensor values, metadata, step admission and native rollback match their declared contracts; exception-side optimizer state namespace differences remain explicit."
    except BaseException as error:
        if current is not None: current.abort()
        report.update(status="FAIL_WEIGHT_DECAY_DOMAIN_OBSERVATION",error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","complete24","cases_executed","successful_steps","rejected_overflow_steps","torch_error_state_namespace_differences","all_raw_owner_observations_read_back")},sort_keys=True))
    if not report["full_actual_state_differential_passed"]:
        raise SystemExit(2)

if __name__=="__main__": main()
