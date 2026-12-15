#!/usr/bin/env python3
"""Execute all original options320 trajectories through the public owned step."""
import argparse,gzip,hashlib,importlib.util,json,struct,sys,time,traceback
from pathlib import Path
LOCAL=Path(__file__).resolve().parent
HERE=LOCAL.parent/"typed_owned_sgd_options_v1"
ROOT=HERE.parents[1]
CAPTURED_SHA="21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0"
BASE_SHA="7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42"
BRANCH_SHA="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA="7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
def need(ok,message):
    if not ok:raise AssertionError(message)
def identity(path):
    p=Path(path).absolute();h=hashlib.sha256();size=0
    with p.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1048576),b""):h.update(chunk);size+=len(chunk)
    return dict(path=str(p),bytes=size,sha256=h.hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def words(raw):
    need(len(raw)%8==0,"whole protocol words");return list(struct.unpack("<"+"Q"*(len(raw)//8),raw))
def observation_rows(directory):
    with gzip.open(directory/"observations.jsonl.gz","rt") as stream:
        for line in stream:yield json.loads(line)
def read_reference(directory,fixtures):
    report=json.loads((directory/"report.json").read_text())
    need(report["schema"]=="heptatorch.typed-owned-sgd-options.actual-reference.v1"
        and report["status"]=="PASS_ACTUAL_TORCH_TYPED_SGD_OPTIONS_REFERENCE320"
        and report["actual_torch_executed"] and not report["native_executed"]
        and not report["arithmetic_model_executed"] and report["cases"]==320,"whole separate actual Torch320")
    need(report["torch_version"]=="2.15.0+cpu" and report["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        and report["cpu_capability"]=="AVX2","fixed actual Torch build/CPU")
    need(report["exact_official_wheel_and_installed_members_verified"]
        and report["immutable_members_before_after_equal"] and report["immutable_installed_members"]==12567,
        "complete immutable official member custody")
    need((directory/"installed-before.json").read_bytes()==(directory/"installed-after.json").read_bytes(),
        "whole official before/after inventories")
    need(report["wheel"]==dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
        and report["all_inputs_rechecked"]["wheel_bytes"]==209530490,"whole pinned official wheel rechecked")
    for relative,pin in report["source_files"].items():need(identity(ROOT/relative)["sha256"]==pin,"unchanged actual producer "+relative)
    actual=identity(directory/"observations.jsonl.gz")
    need({k:actual[k] for k in ("bytes","sha256")}==report["observations"],"whole original actual observations")
    process=json.loads((directory/"capture-process.json").read_text())
    need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
        and not process["timed_out"],"real complete actual child process")
    source=identity(HERE/"reference.py")
    need(process["producer"]=={k:source[k] for k in ("bytes","sha256")},"actual child producer identity")
    for name in ("stdout","stderr"):
        data=identity(directory/("capture."+name))
        need(process[name]=={k:data[k] for k in ("bytes","sha256")},"whole actual child output")
    samples=fixtures.cases();count=0;witnesses=checks=exceptions=0
    need(fixtures.digest(samples)==fixtures.FROZEN_SHA256==report["population_sha256"],"frozen independent options320")
    for index,row in enumerate(observation_rows(directory)):
        need(index<len(samples),"no extra actual cases");sample=samples[index];count+=1
        need(row["input"]==sample and row["input_sha256"]==fixtures.digest(sample)
            and row["actual_torch_executed"] and not row["native_executed"] and not row["arithmetic_model_executed"]
            and row["status"]=="OBSERVED_ACTUAL_TORCH_TYPED_SGD_OPTIONS","exact actual case input")
        need([e["label"] for e in row["events"]]==fixtures.LABELS and len(row["steps"])==8,"whole actual event/step schedule")
        need(row["witness_comparison_failures"]==0 and not row["native_wire_projection_included"],"pure actual reference")
        checks+=row["witness_comparisons"];exceptions+=sum(s["error"] is not None for s in row["steps"])
        witnesses+=sum(s["single_parameter_stage_witness"] is not None for s in row["steps"])
    need(count==len(samples)==320 and witnesses==report["actual_single_parameter_stage_witnesses"]==1520
        and checks==report["witness_comparisons"]==10200 and exceptions==report["actual_exceptions"]==164,
        "complete frozen actual denominators")
    return samples,dict(report=identity(directory/"report.json"),observations=actual,
        process=identity(directory/"capture-process.json"),population_sha256=fixtures.FROZEN_SHA256)
def expected_wire(sample,step):
    if step["error"] is None:return dict(value=1,words=[1,0,0,0,0,0,0,0])
    witness=step["single_parameter_stage_witness"]
    if witness is not None:stage=witness["error"]["stage"];gi=oi=0;name=sample["parameters"][0]["name"]
    else:
        source=next(f["source"] for f in reversed(step["error"]["traceback"]) if f["function"]=="_single_tensor_sgd")
        if "alpha=1 - dampening" in source:stage="momentum-add"
        elif "alpha=momentum" in source:stage="nesterov-add"
        elif "alpha=weight_decay" in source:stage="weight-decay-add"
        elif "alpha=-lr" in source:stage="parameter-add"
        else:raise AssertionError(("unknown actual exception stage",source))
        gi=1;name="bad";oi=sample["groups"][gi]["parameters"].index(name)
    field,code={"weight-decay-add":("weight_decay",1),"parameter-add":("lr",2),
                "momentum-add":("dampening",3),"nesterov-add":("momentum",4)}[stage]
    dtype=next(p["dtype"] for p in sample["parameters"] if p["name"]==name)
    coefficient=sample["groups"][gi]["config"][field+"_f32_bits"]
    return dict(value=0,words=[1,1,1,code,gi,oi,dtype,coefficient])

def make_case(base,captured,client):
    frontend_path=ROOT/"tools/current_runtime/typed_owned_sgd_options_pytorch_v1/client.py"
    invoke_path=LOCAL/"public_step.py"
    need(identity(frontend_path)["sha256"]=="46c6664c1bf591e4e29aa99b70e0f8a47781c80a7062fa01289181a1645363eb", "complete public options frontend identity")
    need(identity(invoke_path)["sha256"]=="6c09123ef4e139346ebc253ee3cc22f4b12a1179ca3af512633090b43486480d", "complete actual public call observer identity")
    frontend=load(frontend_path,"options320_actual_public_frontend")
    public=load(invoke_path,"options320_actual_public_call")
    Parent=captured.make_case(base,client)
    class Case(Parent):
        def bind_round(self,index):
            label=f"bound-{index}"
            for name in self.sample["active_rounds"][index]:
                need(self.active[name] is None,"fresh real binding")
                spec=self.specs[name];raw=bytes.fromhex(spec["gradient_raw16"][index])
                data=bytearray(b"\x55\x35"*(2*spec["count"]+1))
                for at in range(spec["count"]):data[2*(1+2*at):2*(2+2*at)]=raw[2*at:2*at+2]
                self.tensor("seed:"+name,spec,bytes(data),[2]+[1]*(spec["rank"]-1),1)
                self.adview("backward:"+name,name)
                self.ack([(220,1,1,self.tokens["backward:"+name],self.tokens["seed:"+name],1,0,0)],label+"-backward-"+name)
                result,=self.call([(220,1,2,self.tokens["parameter:"+name],0,0,0,0)],label+"-publish-gradient-"+name)
                need(result["value"] and not result["payload"] and result["value"] not in self.tokens.values(),"distinct retained actual gradient")
                role="gradient:"+name+":"+str(self.serial[name]);self.serial[name]+=1
                self.tokens[role]=result["value"];self.gradients.append(role);self.active[name]=role
                self.ack([(211,1,4,self.tokens.pop("backward:"+name),0,0,0,0),
                    (147,1,5,self.tokens.pop("seed:"+name),0,0,0,0)],label+"-release-seed-view-"+name)
            self.audit(label)
        def step(self,label):
            expected,=[s for s in self.reference["steps"] if s["label"]==label]
            _,physical=self.physical(label+"-before")
            before=self.images(physical);before_states=json.loads(json.dumps(self.states));before_order=list(self.state_order)
            none=not any(self.active.values())
            if expected["status"]=="raised":
                self.call([(72,self.optimizer,0,0,0,0,0,0)],label+"-legacy-atomic-refusal",error=7)
            self.call([self.command(),self.bad()],label+"-caught-then-protocol-error",error=7)
            result,outcome,error=public.invoke(self,frontend,client,label,none)
            want=expected_wire(self.sample,expected)
            need(result["value"]==want["value"] and words(result["payload"])==want["words"],
                ("exact observed exception stage/location/coefficient",self.sample["id"],label,
                 words(result["payload"]),want))
            need((error is None)==outcome.success, "the actual public call returned or raised consistently")
            need(outcome.success==(expected["status"]=="succeeded"),"transport success differs from optimizer success")
            need(error==(None if expected["error"] is None else {k:expected["error"][k] for k in ("type","message")}),
                "exact actual RuntimeError class/message")
            self.publish_states(label+"-after")
            _,physical=self.physical(label+"-after-images");after=self.images(physical)
            observed=dict(label=label,status="succeeded" if outcome.success else "raised",error=error,
                parameter_version_deltas={name:after["parameter:"+name]["version"]-before["parameter:"+name]["version"] for name in self.specs},
                existing_buffer_version_deltas={k:after[k]["version"]-v["version"] for k,v in before.items() if k.startswith("momentum:")},
                newly_visible_buffers=[k for k in after if k.startswith("momentum:") and k not in before],
                states_before=before_states,states_after=self.states,state_key_order_before=before_order,
                state_key_order_after=list(self.state_order),
                original_gradients_unchanged=all(after[k]==v for k,v in before.items() if k.startswith("gradient:")))
            want_effects={k:v for k,v in expected.items() if k not in ("single_parameter_stage_witness","witness_comparison")}
            want_effects["error"]=None if expected["error"] is None else {k:expected["error"][k] for k in ("type","message")}
            self.compare(label+"-step-effects",observed,want_effects)
            self.steps.append(observed)
            self.updates+=sum(observed["parameter_version_deltas"].values());self.none_steps+=int(none)
            self.audit(label)
        def zero_values(self):
            _,physical=self.physical("zero-values-before");before=self.images(physical)
            self.call([(73,self.optimizer,0),self.bad()],"zero-values-late-rollback",error=7)
            self.ack([(73,self.optimizer,0)],"zero-values")
            _,physical=self.physical("zero-values-after");after=self.images(physical)
            observed=dict(gradient_version_deltas={k:after[k]["version"]-v["version"]
                for k,v in before.items() if k.startswith("gradient:")},duplicate_occurrences_observed_without_model=True)
            self.compare("zero-values-effects",observed,self.reference["zero_false"])
            self.audit("zero-values")
        def execute(self):
            self.setup();self.audit("initial");self.controls();self.step("initial-none-step")
            self.bind_round(0);self.step("step-0");self.zero_values();self.step("zero-step")
            self.clear("middle-clear");self.step("middle-none-step")
            for index in (1,2,3):
                if index>1:self.clear(f"clear-{index}")
                self.bind_round(index);self.step(f"step-{index}")
            self.clear("final-clear");self.step("final-none-step")
            old=self.optimizer
            self.call([(78,old),self.bad()],"drop-then-protocol-error",error=7)
            self.ack([(78,old)],"drop-optimizer");self.optimizer=None
            self.call([(72,old,0,0,0,0,0,0)],"stale-original-mode0-optimizer",error=1)
            self.call([(72,old,1,0,0,0,0,0)],"stale-captured-mode1-routing",error=7)
            try:client.decode_response(7,None)
            except client.OptimizerTransportError as caught:need(caught.status==7,"exact stale transport error")
            else:raise AssertionError("stale transport is not an optimizer outcome")
            self.audit("optimizer-dropped");self.reclaim();self.session.finish();self.closed=True
            errors=sum(s["status"]=="raised" for s in self.steps)
            need(len(self.events)==19 and len(self.steps)==8 and self.refusals==22+errors and self.none_steps==3,
                "complete options trajectory with explicit rollback/control denominator")
            need(len(self.public_calls)==8 and sum(row["raised"] is not None for row in self.public_calls)==errors,
                "all eight original optimizer calls used the real public API")
            self.save()
            return dict(public_step_calls=len(self.public_calls),public_runtime_errors=errors,
                public_returned_none=len(self.public_calls)-errors,
                id=self.sample["id"],category=self.sample["category"],status="PASS_NATIVE_AND_ACTUAL_TYPED_SGD_OPTIONS_CASE",
                frames=self.session.frames,parameter_updates=self.updates,none_gradient_steps=self.none_steps,
                caught_exceptions=errors,legacy_mode0_atomic_refusals=errors,
                legacy_mode0_exception_side_effect_equivalence_claimed=False,
                exact_owner_refusals=self.refusals,actual_torch_events_compared=len(self.events),
                actual_step_effects_compared=len(self.steps),reference_mismatches=0,owner_observations=len(self.owners),
                complete_reclamation=True,all_eight_tables_accounted=True)
    return Case

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    parser.add_argument("--case",action="append")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root,binary,output=args.repository.absolute(),args.binary.absolute(),args.output.absolute()
    output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    report=dict(schema="heptatorch.typed-owned-sgd-options.native.v1",status="RUNNING",binary=identity(binary),cases=[],
        complete320=False,actual_torch_executed_this_run=False,full_pytorch_rewrite_complete=False,
        state_view_operation="159 identity permutation compared with frozen actual identity_as_strided geometry",
        visible_key_order_observation="first visible state keys appended in group occurrence order; no general public state iteration API claimed",
        mode1_caught_exception_comparison=True,mode0_exception_side_effect_equivalence_claimed=False)
    current=None
    try:
        admission=load(LOCAL/"admission.py","options320_public_source_admission")
        source_proof=admission.verify(ROOT)
        report["public_source_derivation"]=source_proof
        report["actual_public_step_invoked"]=True
        fixtures=load(HERE/"cases.py","options_native_fixtures")
        captured_path=root/"tests/typed_owned_sgd_captured_v1/run.py"
        base_path=root/"tests/typed_sgd_v1/run.py";branch_path=root/"tests/typed_backward_branching_v1/run.py"
        cas_path=root/"tests/rankn_views/owner_cas.py";client_path=root/"tools/current_runtime/typed_owned_sgd_options_v1/client.py"
        for path,pin in ((captured_path,CAPTURED_SHA),(base_path,BASE_SHA),(branch_path,BRANCH_SHA),(cas_path,CAS_SHA)):
            need(identity(path)["sha256"]==pin,"fixed complete existing native helper")
        captured=load(captured_path,"options_captured_parent");base=load(base_path,"options_native_base")
        borrowed=load(branch_path,"options_native_reader");wire,observer,dependencies=borrowed.dependencies(root)
        casmodule=load(cas_path,"options_native_cas");cas=casmodule.Writer(output/"owner-cas")
        client=load(client_path,"options_native_client")
        samples,binding=read_reference(args.reference,fixtures);report["actual_reference"]=binding
        sources=[HERE/name for name in ("cases.py","reference.py","run.py")]
        sources += [Path(__file__).resolve(),LOCAL/"public_step.py",LOCAL/"admission.py",LOCAL/"source-edits.json",
            ROOT/"tools/current_runtime/typed_owned_sgd_options_pytorch_v1/client.py",
            ROOT/"tools/current_runtime/typed_owned_sgd_pytorch_v1/client.py"]
        sources += [captured_path,base_path,branch_path,cas_path,client_path,client_path.with_name("protocol.json"),
            root/"tools/current_runtime/typed_owned_sgd_captured_v1/client.py",
            root/"tests/typed_owned_sgd_captured_v1/custody.py",
            root/"tests/typed_backward_branching_v1/scenarios.py",root/"tests/typed_owned_sgd_weight_decay_v1/reference.py"]
        for filename in ("runtime.hepta","build.json"):
            path=binary.parent/filename;need(path.is_file(),"explicit runtime build/source binding");sources.append(path)
        pins={str(p):identity(p) for p in sources}
        report.update(producer_files=pins,dependencies=dependencies,
            unchanged_owner_reader_parent_sha256=CAPTURED_SHA)
        (output/"producer").mkdir()
        for index,path in enumerate(sources):
            if path.name not in ("runtime.hepta","build.json"):(output/"producer"/f"{index:02d}-{path.name}").write_bytes(path.read_bytes())
        selected=list(range(len(samples)))
        if args.case:
            need(set(args.case)<={s["id"] for s in samples},"all requested frozen cases exist")
            selected=[i for i in selected if samples[i]["id"] in args.case]
        need(selected,"nonempty actual native population")
        report.update(selected_case_ids=[samples[i]["id"] for i in selected],
            unexecuted_case_ids=[samples[i]["id"] for i in range(len(samples)) if i not in selected])
        Case=make_case(base,captured,client)
        for index,row in enumerate(observation_rows(args.reference)):
            if index not in selected:continue
            sample=samples[index]
            current=Case(sample,row,binary,output/sample["id"],wire,observer,borrowed,cas)
            result=current.execute();current=None;report["cases"].append(result)
            save(output/"report.json",report);print(json.dumps(result,sort_keys=True),flush=True)
        need(identity(binary)==report["binary"] and all(identity(p)==pin for p,pin in pins.items()),"whole image/producers unchanged")
        need(all(identity(pin["path"])==pin for pin in dependencies.values()),"all borrowed dependencies unchanged")
        need(read_reference(args.reference,fixtures)[1]==binding,"entire frozen actual reference unchanged")
        need(admission.verify(ROOT)==source_proof,"both full original source inverses unchanged after actual execution")
        report.update(status="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS",cases_executed=len(selected),complete320=len(selected)==320,
            all_selected_cases_executed=True,all_inputs_unchanged=True,actual_reference_compared=True,
            all_selected_cases_reclaimed=True,owner_storage=cas.report())
        for name in ("public_step_calls","public_runtime_errors","public_returned_none",
            "parameter_updates","none_gradient_steps","caught_exceptions","legacy_mode0_atomic_refusals",
            "exact_owner_refusals","actual_torch_events_compared","actual_step_effects_compared","reference_mismatches","frames"):
            report[name]=sum(case[name] for case in report["cases"])
        need(report["public_step_calls"]==8*len(selected) and report["public_runtime_errors"]==report["caught_exceptions"],
            "whole selected public entry census")
        if len(selected)==320:
            need(report["public_step_calls"]==2560 and report["public_runtime_errors"]==164
                 and report["public_returned_none"]==2396,"whole independent original320 public call population")
    except BaseException as error:
        if current is not None:current.abort()
        report.update(status="FAIL_TYPED_OWNED_SGD_OPTIONS",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"]=time.monotonic()-started;save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases_executed","complete320","reference_mismatches","frames")},sort_keys=True))
if __name__=="__main__":main()
