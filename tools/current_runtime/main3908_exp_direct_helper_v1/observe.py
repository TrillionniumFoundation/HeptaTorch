"""Separate same-image private-helper observer; no production-entry qualification."""
import argparse, hashlib, importlib.util, json, os, resource, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(value,reason):
    if not value:raise ValueError(reason)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def unique(pairs):
    value={}
    for key,item in pairs:
        need(key not in value,"duplicate JSON key")
        value[key]=item
    return value

def decode(raw):
    def fail(word):raise ValueError("nonfinite JSON "+word)
    return json.loads(raw,object_pairs_hook=unique,parse_constant=fail)

def bootstrap(path,expected,name):
    raw=path.read_bytes();need(identity(raw)==expected,"whole fixed source "+str(path))
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes()==raw,"unchanged imported source "+str(path))
    return module

def save_new(path,value):
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"complete durable helper evidence "+str(path))
    return identity(raw)

def execute(args):
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
         "CPython3.12 -I -S -B with assertions")
    config_raw=(HERE/"contract.json").read_bytes();config=decode(config_raw)
    need(config["schema"]=="heptatorch.exp.private-helper-source-contract.v1"
         and config["execution_enabled"] is True and args.execute_unchanged_image_private_helper,
         "disabled SOURCE candidate requires separate reviewed actual authorization")
    paths={name:getattr(args,name).absolute()
           for name in ("producer_root","gate_root","base","upstream","context","output")}
    need(all(path.resolve(strict=True)==path for name,path in paths.items() if name!="output"),
         "canonical original input paths")
    out=paths["output"];out.mkdir(parents=True,exist_ok=False)
    report={"schema":"heptatorch.exp.unchanged-image-helper-attempt.v1","status":"STARTED",
        "source":config["source"],"configuration":identity(config_raw),
        "production_process_entry_executed":False,"production_entry_coverage":False,
        "original_exp_site_unreachable_via_production_entry":True,
        "same_image_private_helper_executed":False,"new_HIA_image_created":False,
        "all17site_qualification":False,"native_full_qualification":False,"overall_qualification":"HOLD"}
    save_new(out/"attempt-start.json",report)
    mapped=None;module_facts={};events=[]
    try:
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
        resource.setrlimit(resource.RLIMIT_CPU,(120,120))
        resource.setrlimit(resource.RLIMIT_STACK,(8<<20,8<<20))
        producer=paths["producer_root"];app_root=producer/config["application_namespace"]
        G=bootstrap(app_root/"common.py",config["application_common"],"exp_helper_application_common")
        G.environment()
        for name,pin in config["local_inputs"].items():
            raw,fact=G.read(HERE/name,pin);module_facts[name]=fact
        app_raw,app_fact=G.read(app_root/"contract.json",config["application_contract"])
        app_config=G.decode(app_raw)
        need(app_config["execution_enabled"] is True and app_config["source"]==config["source"],
             "same newly authorized original96 application")
        A=G.module(app_root/"build_admission.py","exp_helper_original_admission",config["application_admission"])
        context_raw,context_fact=G.read(paths["context"]);context=G.decode(context_raw)
        need(context["schema"]=="heptatorch.step3884.application-outer-context.v1","whole original context")
        binding=A.admit(producer,paths["gate_root"],paths["base"],paths["upstream"],context["context"],app_config)
        save_new(out/"complete-original-build-admission.json",binding)
        native_root=producer/config["native_namespace"]
        native_raw,native_fact=G.read(native_root/"contract.json",config["native_contract"])
        native_contract=G.decode(native_raw)
        C=G.module(native_root/"common.py","exp_helper_native_common",native_contract["local_inputs"]["common.py"])
        inputs=C.bind_inputs(paths["base"],native_contract)
        E=inputs.module(native_root/"relocations.py","exp_helper_relocations",native_contract["local_inputs"]["relocations.py"])
        B=inputs.module(C.relative(producer,native_contract["affinity_builder_path"]),"exp_helper_builder",
                         native_contract["repository_inputs"][native_contract["affinity_builder_path"]])
        S=inputs.module(paths["base"]/"tools/stack_budget/inspect_stack.py","exp_helper_stack",
                         native_contract["base_inputs"]["tools/stack_budget/inspect_stack.py"])
        plan_raw=inputs.read(C.relative(producer,native_contract["source_plan_path"]),
                             native_contract["repository_inputs"][native_contract["source_plan_path"]])
        plan=C.decode(plan_raw)
        direct=G.module(HERE/"direct_image.py","exp_helper_direct",config["local_inputs"]["direct_image.py"])
        owner=G.module(HERE/"private_owner.py","exp_helper_owner",config["local_inputs"]["private_owner.py"])
        wire=G.module(app_root/"original16/public_wire.py","exp_helper_public_bodies",config["public_wire"])
        prefix_hex=G.read(HERE/"startup-prefix.hex",config["startup_prefix_hex_source"])[0]
        need(prefix_hex.endswith(b"\n") and len(prefix_hex)==8193
             and all(c in b"0123456789abcdef" for c in prefix_hex[:-1]),"whole canonical startup template")
        prefix=bytes.fromhex(prefix_hex.decode("ascii"))
        need(identity(prefix)==config["startup_prefix_template"],"whole original startup bytes")
        admitted=direct.admit(binding,args.side,native_contract,plan,
                              {"common":C,"relocations":E,"builder":B,"stack":S},prefix)
        save_new(out/"complete-private-entry-byte-admission.json",admitted)
        def journal(record):
            path=out/"native-calls"/("%05d-%04d-%s.json"%
                (len(events),record["ordinal"],record["status"].lower()))
            pin=save_new(path,record)
            events.append({"event":len(events),"path":str(path.relative_to(out)),"identity":pin})
        mapped=direct.MappedImage(admitted,{"execute_unchanged_image_private_helper":True},C,journal)
        report["same_image_mapping_created"]=True
        Session=owner.session_class(wire,direct)
        result=owner.finite_cases(Session,direct,mapped,out/"finite-helper-cases",save_new)
        report["same_image_private_helper_executed"]=True
        need(len(result["complete_cases"])==config["case_count"]==56
             and result["op21_cases"]==config["op21_expected_exp_callsite_cases"]==28
             and result["op20_controls"]==config["op20_controls"]==28,"whole fixed helper population")
        mapped.close();report["mapping_cleanup_completed"]=True
        report["complete_results"]=result
        report["complete_native_call_records"]=mapped.calls
        report["complete_saved_call_events"]=events
        report["complete_fixed_native_inputs"]=inputs.finish()
        need(G.read(paths["context"])==(context_raw,context_fact)
             and G.read(native_root/"contract.json")==(native_raw,native_fact)
             and G.read(app_root/"contract.json")==(app_raw,app_fact)
             and (HERE/"contract.json").read_bytes()==config_raw,"all original configuration bytes unchanged")
        for name,fact in module_facts.items():
            need(G.read(HERE/name)[1]==fact,"all complete observer source inputs unchanged")
        report.update(status="PASS_UNCHANGED_IMAGE_PRIVATE_HELPER56_ONLY",
                      complete_context=context,complete_context_file=context_fact,
                      complete_local_source_inputs=module_facts,mapped_image_unchanged=True,
                      original_Owner_close_count=56,Torch_executed_here=False)
        return report
    except BaseException as error:
        report.update(status="FAIL_UNCHANGED_IMAGE_PRIVATE_HELPER",
                      error={"type":type(error).__name__,"message":str(error)},
                      complete_traceback=traceback.format_exc())
        if mapped is not None:
            report["complete_native_call_records"]=mapped.calls
            report["complete_saved_call_events"]=events
            report["outstanding_owners"]=mapped.owners
            report["private_call_blocked"]=mapped.blocked
            report["mapping_cleanup_completed"]=mapped.closed
        raise
    finally:
        # No retry or new native close after an ambiguous call.
        save_new(out/"complete-attempt.json",report)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","context","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--side",choices=("a","b"),required=True)
    parser.add_argument("--execute-unchanged-image-private-helper",action="store_true")
    result=execute(parser.parse_args())
    print(json.dumps({key:result[key] for key in
        ("schema","status","source","production_entry_coverage","same_image_private_helper_executed",
         "all17site_qualification","native_full_qualification","overall_qualification")},
         sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
