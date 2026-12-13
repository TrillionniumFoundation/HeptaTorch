#!/usr/bin/env python3
"""Pure full-source and observer refusal controls. No native process or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main(a):
    need=lambda ok,message:None if ok else (_ for _ in ()).throw(AssertionError(message))
    p=HERE/"admit.py";raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()=="38ed9751978dfe5488f543e277fef55a5520d47bb5692009365b1b8ad2d57bdd","whole admission")
    spec=importlib.util.spec_from_file_location("count158_source_admit",p);admit=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=admit;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original observer mode")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,c=admit.admit(a.expected_contract_sha256)
    ref,recipes,expected=admit.reference_binding(c,ledger)
    gate=admit.module(HERE/"gate.py","count158_source_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
    native=gate.native;wire,observe=native.framework()
    derivation=json.loads(admit.read(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]["sha256"],ledger))
    origins={}
    for name,row in derivation["origins"].items():
        origins[name]=admit.read(HERE/row["local"],row["sha256"],ledger)
        need(len(origins[name])==row["bytes"],"whole complete original framework")
    def block(raw,name):
        txt=raw.decode();node=next(n for n in ast.parse(txt).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
        return ast.get_source_segment(txt,node)
    previous_sources=admit.verify_previous_framework(c,ledger)
    native_source=(HERE/"native.py").read_bytes()
    successor=json.loads(admit.read(HERE/"count-successor-derivation.json",c["local_inputs"]["count-successor-derivation.json"]["sha256"],ledger))
    native_inverse=successor["files"]["native.py"]
    need(len(native_inverse["edits"])==1,"one complete original Version observer edit")
    original_native=admit.read(HERE/native_inverse["origin"],native_inverse["original_sha256"],ledger)
    for edit in reversed(native_inverse["edits"]):
        before=edit["before"].encode();after=edit["after"].encode()
        need(native_source.count(after)==edit["count"]==1,"whole native observer inverse occurrence")
        native_source=native_source.replace(after,before,1)
    need(native_source==original_native and admit.sha(native_source)=="4e47e48d5704f643752073189650294e2f8e7253b2422e3c6123f4c4faece44b",
         "all original native source bytes restored before complete inherited AST checks")
    for name,row in derivation["preserved_blocks"].items():
        original=block(origins[row["origin"]],name)
        need(block(native_source,name)==original and admit.sha((original+"\n").encode())==row["sha256"],
             "whole original native transport/metadata/Owner block "+name)
    old=origins["tests/rankn_tensor/qualify.py"]
    now=previous_sources["build_binding.py"]
    restored=block(now,"bind_build")
    for edit in reversed(derivation["build_binding_edits"]):
        need(restored.count(edit["after"])==edit["count"]==1,"original build inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"],1)
    need(restored==block(old,"bind_build"),"all original complete build predicates retained")
    for name,row in derivation["whole_file_inverses"].items():
        restored=previous_sources[name].decode()
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"]==1,"whole original source inverse")
            restored=restored.replace(edit["after"],edit["before"],1)
        need(restored.encode()==origins[row["origin"]],"complete original file recovered")
    for name in c["local_inputs"]:
        if name.endswith(".py"):compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    counts=dict(cases=0,geometries=0,success=0,rejected=0,success_batches=0,rejection_batches=0,metadata_snapshots=0)
    plan=[];first_snapshot=None;seen_indices=[];geometry_census=[];exceptions={};exception_counts={"IndexError":0,"RuntimeError":0};first_success=None;empty_outputs=0
    for group in admit.reference_groups(expected):
        counts["geometries"]+=1
        successes=sum(row["status"]=="SUCCESS"for row in group);index=group[0]["spec"]["geometry"]["index"]
        geometry_census.append(dict(index=index,rank=group[0]["spec"]["geometry"]["rank"],
            cases=len(group),success=successes,rejected=len(group)-successes,
            conditional_next_index=2*successes+2,conditional_pages=(2*successes+1)//256+1))
        for batch in gate.batches(group):
            status=batch[0]["status"];indices=[r["spec"]["index"]for r in batch]
            need(len(batch)<=24 and all(r["status"]==status for r in batch),"exact homogeneous bounded native batches")
            need(status!="REJECTED"or len(batch)==1,"every original rejection isolated")
            plan.append(dict(first=indices[0],last=indices[-1],count=len(batch),reference_status=status))
            seen_indices.extend(indices)
            counts["success_batches"if status=="SUCCESS"else"rejection_batches"]+=1
        for row in group:
            spec=row["spec"];counts["cases"]+=1;counts["success"if row["status"]=="SUCCESS"else"rejected"]+=1
            if row["status"]=="REJECTED":
                status=gate.reference_refusal_status(row)
                need(status=={"IndexError":2,"RuntimeError":2}[row["error_type"]],"pre-native frozen exception mapping")
                exception_counts[row["error_type"]]+=1;exceptions.setdefault(row["error_type"],row)
            raw=wire.packet([gate.command(wire,spec,0x101000001)])
            fields=struct.unpack_from("<8Q",raw,32)
            dimension=spec["dim"];axes=dimension["axes"];kind=dimension["kind"]
            need(kind in("none","int","tuple","list")and "keepdim"not in spec,"exact frozen optional/list dimension forms")
            offset=96 if axes else 0;mode=0 if kind=="none"else 1
            need(fields==(158,1,1,0x101000001,offset,len(axes),mode,0)and len(raw)==96+8*len(axes),
                 "exact8-word158 dimension-payload ABI")
            if axes:need(list(struct.unpack_from("<"+"q"*len(axes),raw,offset))==axes,"every original signed dimension word")
            if row["status"]=="SUCCESS":
                empty_outputs+=int(row["output"]["numel"]==0)
                if first_success is None:first_success=row
            for cap in [row["before"],row["input_after"]]+([row["output"],row["output_after_mutation"],row["input_after_output_mutation"],row["input_after_output_release"]]if row["status"]=="SUCCESS"else[]):
                gate.wire_expected(cap)
                need(cap["contiguous"]==gate.contiguous(cap["shape"],cap["strides"])
                     and cap["channels_last"]==gate.channels_last(cap["shape"],cap["strides"]),"all actual reference layout-query fields")
                need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
                     and cap["is_view"]is False and cap["base_is_none"]is True,"all actual detached/noAD reference identities")
                counts["metadata_snapshots"]+=1
                if first_snapshot is None:first_snapshot=cap
    need(seen_indices==list(range(82274))and counts["geometries"]==1494
         and counts["success"]==55382 and counts["rejected"]==26892,"all original denominators, every index exactly once")

    need(exception_counts=={"IndexError":20898,"RuntimeError":5994},"complete original exception class counts")
    highwater=json.loads(admit.read(HERE/"descriptor-highwater-census.json",
        c["local_inputs"]["descriptor-highwater-census.json"]["sha256"],ledger))
    need(highwater["rows"]==geometry_census,"every geometry high-water row includes one result and one mutation alias per success")
    need(counts["metadata_snapshots"]==386076 and empty_outputs==c["reference_empty_output_cases"],
         "all six success/two refusal snapshots including every empty output retained")
    negative=[]
    def rejects(name,fn):
        try:fn()
        except (AssertionError,ValueError,KeyError,TypeError):negative.append(name);return
        raise AssertionError("accepted bad control "+name)
    for key in sorted(gate.SNAPSHOT_FIELDS):
        bad=copy.deepcopy(first_snapshot)
        value=bad[key]
        bad[key]=not value if isinstance(value,bool)else value+1 if isinstance(value,int)else [999] if isinstance(value,list)else "changed" if value is None else str(value)+"changed"
        rejects("changed-snapshot-"+key,lambda bad=bad:gate.compare_capture(bad,first_snapshot,"negative"))
        bad=copy.deepcopy(first_snapshot);del bad[key]
        rejects("missing-snapshot-"+key,lambda bad=bad:gate.compare_capture(bad,first_snapshot,"negative"))
    bad=dict(first_snapshot,extra=True);rejects("extra-snapshot-field",lambda:gate.compare_capture(bad,first_snapshot,"negative"))
    for key,value in(("storage_offset",1),("dtype","torch.int32"),("element_width",4)):
        bad=dict(first_snapshot,**{key:value});rejects("wire-reference-"+key,lambda bad=bad:gate.wire_expected(bad))
    original=json.loads(admit.read(admit.AUTH,admit.AUTH_SHA,ledger))
    need(len(original["output_pages_raw"])==1,"exact actual one-page source output")
    t=admit.unwrap(original["terminal_raw"]);o=admit.unwrap(original["output_pages_raw"][0])
    for key,value in(("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),
                      ("terminal_publication_confirmed",False),("timed_out",True),("cancelled",True),("job_id","wrong")):
        bad=copy.deepcopy(t);bad[key]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for key,value in(("eof",False),("offset",1),("next_offset",admit.SOURCE_STDOUT_BYTES-1),("size",admit.SOURCE_STDOUT_BYTES-1),("bytes_hex","00"),("text","bad")):
        bad=copy.deepcopy(o);bad["stdout"][key]=value
        rejects("whole-output-"+key,lambda bad=bad:admit.authority(json.dumps(t),json.dumps(bad),admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for key,value in(("log_synced",False),("log_truncated",True),("log_errors","error")):
        bad=copy.deepcopy(t);bad[key]["stdout"]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for path in(HERE/"native.py",admit.Q/"source-contract.json",admit.D/"build.json"):
        rejects("whole-input-pin-"+path.name,lambda path=path:admit.read(path,"0"*64))
    rejects("qualification-contract-pin",lambda:admit.verify_local("0"*64))
    bad=copy.deepcopy(expected[0]);bad["keepdim"]=False
    rejects("bad-command-unsupported-keepdim",lambda:gate.command(wire,bad,1))
    bad=copy.deepcopy(expected[0]);bad["operation"]="prod"
    rejects("bad-command-operation",lambda:gate.command(wire,bad,1))
    for label,dimension in(("kind",dict(kind="unknown",axes=[])),("absent-axis",dict(kind="none",value=None)),
                            ("bool-value",dict(kind="int",axes=[True])),("signed-overflow",dict(kind="int",axes=[1<<63]))):
        bad=copy.deepcopy(expected[0]);bad["dim"]=dimension
        rejects("bad-command-dimension-schema-"+label,lambda bad=bad:gate.command(wire,bad,1))
    need(gate.reference_refusal_status(exceptions["IndexError"])==2,"actual fixed IndexError is a positive control")
    def changed_exception(field,value):
        bad=copy.deepcopy(exceptions["IndexError"])
        if field in("error_type","message"):bad[field]=value
        else:bad["spec"][field]=value
        return bad
    for label,bad in(
      ("unsupported-keep",changed_exception("keepdim",False)),
      ("other-operation",changed_exception("operation","prod")),
      ("index-none",changed_exception("dim",dict(kind="none",axes=[]))),
      ("index-valid-axis",changed_exception("dim",dict(kind="int",axes=[0]))),
      ("index-bool",changed_exception("dim",dict(kind="int",axes=[True]))),
      ("index-signed-overflow",changed_exception("dim",dict(kind="int",axes=[1<<63]))),
      ("unrecorded-exception",changed_exception("error_type","TypeError")),
      ("unrecorded-message",changed_exception("message",None))):
        rejects("exception-status-"+label,lambda bad=bad:gate.reference_refusal_status(bad))
    need(len(negative)==73,"all73 original capture/authority/source and mapped dimension controls retained")
    need(gate.reference_refusal_status(exceptions["RuntimeError"])==2,"actual duplicate-axis RuntimeError positive control")
    for label,dimension in(("none-with-axis",dict(kind="none",axes=[0])),("int-empty",dict(kind="int",axes=[])),
                          ("int-two",dict(kind="int",axes=[0,1])),("text-axis",dict(kind="tuple",axes=["0"]))):
        bad=copy.deepcopy(expected[0]);bad["dim"]=dimension
        rejects("new-command-dimension-"+label,lambda bad=bad:gate.command(wire,bad,1))
    for label,field,value in(
      ("unsupported-keep","keepdim",False),("other-operation","operation","prod"),
      ("none-domain","dim",dict(kind="none",axes=[])),("single-domain","dim",dict(kind="int",axes=[0])),
      ("bool-axis","dim",dict(kind="tuple",axes=[True,True])),
      ("signed-overflow","dim",dict(kind="tuple",axes=[1<<63,1<<63])),
      ("wrong-exception","error_type","IndexError"),("bad-message","message",None)):
        bad=copy.deepcopy(exceptions["RuntimeError"])
        if field in("error_type","message"):bad[field]=value
        else:bad["spec"][field]=value
        rejects("new-duplicate-exception-"+label,lambda bad=bad:gate.reference_refusal_status(bad))
    for field,value in(("same_tensor",True),("same_storage",True),("fill_returns_same_tensor",False)):
        bad=copy.deepcopy(first_success);bad[field]=value
        rejects("new-reference-ownership-"+field,lambda bad=bad:admit.reference_row(bad))
    for delta in(0,2):
        bad=copy.deepcopy(first_success);bad["output_after_mutation"]["version"]=bad["output"]["version"]+delta
        rejects("new-reference-version-increment-"+str(delta),lambda bad=bad:admit.reference_row(bad))
    for field in("input_after_output_mutation","input_after_output_release"):
        bad=copy.deepcopy(first_success);bad[field]["version"]+=1
        rejects("new-reference-input-"+field,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["output_after_mutation"]["shape"]=[999]
    rejects("new-reference-mutated-metadata",lambda:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);del bad["input_after_output_release"]
    rejects("new-reference-missing-release",lambda:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["extra"]=True
    rejects("new-reference-extra-field",lambda:admit.reference_row(bad))
    need(len(negative)==95,"73 inherited and22 added dimension/duplicate/ownership/version/ref-schema refusals")
    # This is only a request-construction census, never a runtime/Owner result.
    # The entire actual protocol_controls code is used with symbolic handles;
    # native responses and the terminal Owner audit are not simulated or claimed.
    class RequestPlan:
        def __init__(self):self.wire=wire;self.serial=0;self.rows=[]
        def create(self,row):return native.Run.create(self,row)
        def alias(self,handle,row):return native.Run.alias(self,handle,row)
        def call(self,commands,*,label,error=0,readonly=False):
            raw=wire.packet(commands)
            if error:self.rows.append(dict(label=label,expected_status=error,request_sha256=admit.sha(raw),request_bytes=len(raw)))
            self.serial+=1
            result=[]
            for cmd in commands:
                payload=struct.pack("<14Q",*[1,2,5,12,0,20,0x102000001,0x103000001,0,0,0,0,0x106000001,144])if cmd[0]==147 and cmd[2]==2 else b""
                value=1 if cmd[0]==147 and cmd[2]==5 else 0x101000000+self.serial
                result.append(dict(value=value,opcode=cmd[0],payload=payload))
            return []if error else result
        def raw_refusal(self,request,*,label,error):
            self.rows.append(dict(label=label,expected_status=error,request_sha256=admit.sha(request),request_bytes=len(request)))
    symbolic=RequestPlan();pt=gate.counters()
    globals_=dict(gate.protocol_controls.__globals__)
    globals_["audit"]=lambda *args,**kw:{"request_plan_only":True,"native_Owner_observation":False}
    planner=types.FunctionType(gate.protocol_controls.__code__,globals_,"unchanged_protocol_request_plan")
    final=planner(symbolic,recipes.geometries(),pt)
    need(final=={"request_plan_only":True,"native_Owner_observation":False}
         and pt["protocol_refusals"]==len(symbolic.rows)==151 and pt["late_failure_transactions"]==8
         and len({x["label"]for x in symbolic.rows})==151,"complete declared protocol request population before native")
    dump(a.output/"protocol-request-plan.json",dict(symbolic_handles=True,native_executed=False,
         Owner_outcomes_observed=False,rows=symbolic.rows,late_transactions=pt["late_failure_transactions"]))
    admit.finish_inputs(ledger)
    dump(a.output/"batch-plan.json",plan);dump(a.output/"source-proof.json",profile)
    dump(a.output/"reference-binding.json",ref);dump(a.output/"input-census.json",ledger)
    report=dict(schema="heptatorch.rankn-i64-count-nonzero1457.qualification-source-controls.v1",
      status="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      native_executed=False,Torch_executed=False,interpreter_used=False,counts=counts,
      negative_count=len(negative),negative_controls=negative,original_Run_complete_unchanged=False,original_Run_complete_inverse=True,
      only_query_Version_comparison_bound_to_actual_reference=True,inherited_refusal_controls=73,added_refusal_controls=22,
      reference_exception_counts=exception_counts,exception_status_map={"IndexError":2,"RuntimeError":2},
      planned_protocol_refusals=151,planned_late_transactions=8,protocol_plan_is_not_native_or_Owner_evidence=True,
      original_build_admission_complete_inverse=True,reference_complete_sources_unchanged=True,
      batch_plan_sha256=admit.file_digest(a.output/"batch-plan.json")["sha256"],
      all_inputs_unchanged=True,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
