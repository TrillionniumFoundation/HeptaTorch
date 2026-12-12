#!/usr/bin/env python3
"""Pure full-source and observer refusal controls. No native process or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main(a):
    need=lambda ok,message:None if ok else (_ for _ in ()).throw(AssertionError(message))
    p=HERE/"admit.py";raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()=="c08b6b4151e7ad7f006240b412d672b08bbd5d9fe4bbc00a7a338c0d86910717","whole admission")
    spec=importlib.util.spec_from_file_location("dims152_source_admit",p);admit=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=admit;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original observer mode")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,c=admit.admit(a.expected_contract_sha256)
    ref,recipes,expected=admit.reference_binding(c,ledger)
    gate=admit.module(HERE/"gate.py","dims152_source_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
    native=gate.native;wire,observe=native.framework()
    derivation=json.loads(admit.read(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]["sha256"],ledger))
    origins={}
    for name,row in derivation["origins"].items():
        origins[name]=admit.read(HERE/row["local"],row["sha256"],ledger)
        need(len(origins[name])==row["bytes"],"whole complete original framework")
    def block(raw,name):
        txt=raw.decode();node=next(n for n in ast.parse(txt).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
        return ast.get_source_segment(txt,node)
    native_source=(HERE/"native.py").read_bytes()
    for name,row in derivation["preserved_blocks"].items():
        original=block(origins[row["origin"]],name)
        need(block(native_source,name)==original and admit.sha((original+"\n").encode())==row["sha256"],
             "whole original native transport/metadata/Owner block "+name)
    old=origins["tests/rankn_tensor/qualify.py"]
    now=(HERE/"build_binding.py").read_bytes()
    restored=block(now,"bind_build")
    for edit in reversed(derivation["build_binding_edits"]):
        need(restored.count(edit["after"])==edit["count"]==1,"original build inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"],1)
    need(restored==block(old,"bind_build"),"all original complete build predicates retained")
    for name,row in derivation["whole_file_inverses"].items():
        restored=(HERE/name).read_text()
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"]==1,"whole original source inverse")
            restored=restored.replace(edit["after"],edit["before"],1)
        need(restored.encode()==origins[row["origin"]],"complete original file recovered")
    for name in c["local_inputs"]:
        if name.endswith(".py"):compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    counts=dict(cases=0,geometries=0,success=0,rejected=0,success_batches=0,rejection_batches=0,metadata_snapshots=0)
    plan=[];first_snapshot=None;seen_indices=[]
    for group in admit.reference_groups(expected):
        counts["geometries"]+=1
        for batch in gate.batches(group):
            status=batch[0]["status"];indices=[r["spec"]["index"]for r in batch]
            need(len(batch)<=24 and all(r["status"]==status for r in batch),"exact homogeneous bounded native batches")
            need(status!="REJECTED"or len(batch)==1,"every original rejection isolated")
            plan.append(dict(first=indices[0],last=indices[-1],count=len(batch),reference_status=status))
            seen_indices.extend(indices)
            counts["success_batches"if status=="SUCCESS"else"rejection_batches"]+=1
        for row in group:
            spec=row["spec"];counts["cases"]+=1;counts["success"if row["status"]=="SUCCESS"else"rejected"]+=1
            raw=wire.packet([gate.command(wire,spec,0x101000001)])
            fields=struct.unpack_from("<8Q",raw,32)
            need(fields[:4]==(152,1,gate.ACTIONS[spec["operation"]],0x101000001)
                 and fields[5:]==(len(spec["dim"]["axes"]),int(spec["keepdim"]),0),"exact8-word ABI")
            if spec["dim"]["axes"]:
                need(fields[4]%8==0 and fields[4]>=96 and raw[fields[4]:]==struct.pack("<"+"q"*fields[5],*spec["dim"]["axes"]),
                     "complete signed axes payload and original alignment")
            else:need(fields[4]==0 and len(raw)==96,"empty tuple/list selects all axes without payload")
            for cap in [row["before"],row["input_after"]]+([row["output"]]if row["status"]=="SUCCESS"else[]):
                gate.wire_expected(cap)
                need(cap["contiguous"]==gate.contiguous(cap["shape"],cap["strides"])
                     and cap["channels_last"]==gate.channels_last(cap["shape"],cap["strides"]),"all actual reference layout-query fields")
                need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
                     and cap["is_view"]is False and cap["base_is_none"]is True,"all actual detached/noAD reference identities")
                counts["metadata_snapshots"]+=1
                if first_snapshot is None:first_snapshot=cap
    need(seen_indices==list(range(135318))and counts["geometries"]==1045
         and counts["success"]==83672 and counts["rejected"]==51646,"all original denominators, every index exactly once")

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
    t=admit.unwrap(original["source"]["status_response"]);o=admit.unwrap(original["source"]["complete_output_response"])
    for key,value in(("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),
                      ("terminal_publication_confirmed",False),("timed_out",True),("cancelled",True),("job_id","wrong")):
        bad=copy.deepcopy(t);bad[key]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),"1a2690a17c9-10ced-cf0f",975))
    for key,value in(("eof",False),("offset",1),("next_offset",974),("size",974),("bytes_hex","00"),("text","bad")):
        bad=copy.deepcopy(o);bad["stdout"][key]=value
        rejects("whole-output-"+key,lambda bad=bad:admit.authority(json.dumps(t),json.dumps(bad),"1a2690a17c9-10ced-cf0f",975))
    for key,value in(("log_synced",False),("log_truncated",True),("log_errors","error")):
        bad=copy.deepcopy(t);bad[key]["stdout"]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),"1a2690a17c9-10ced-cf0f",975))
    for path in(HERE/"native.py",admit.Q/"source-contract.json",admit.D/"build.json"):
        rejects("whole-input-pin-"+path.name,lambda path=path:admit.read(path,"0"*64))
    rejects("qualification-contract-pin",lambda:admit.verify_local("0"*64))
    bad=copy.deepcopy(expected[0]);bad["keepdim"]=2
    rejects("bad-command-keepdim",lambda:gate.command(wire,bad,1))
    bad=copy.deepcopy(expected[0]);bad["operation"]="prod"
    rejects("bad-command-operation",lambda:gate.command(wire,bad,1))
    bad=copy.deepcopy(expected[0]);bad["dim"]["axes"]=[0]*65
    rejects("bad-command-axis-count",lambda:gate.command(wire,bad,1))
    need(len(negative)==62,"fixed independent source/capture/authority refusal controls")
    admit.finish_inputs(ledger)
    dump(a.output/"batch-plan.json",plan);dump(a.output/"source-proof.json",profile)
    dump(a.output/"reference-binding.json",ref);dump(a.output/"input-census.json",ledger)
    report=dict(schema="heptatorch.rankn-i64-dims1409.qualification-source-controls.v1",
      status="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      native_executed=False,Torch_executed=False,interpreter_used=False,counts=counts,
      negative_count=len(negative),negative_controls=negative,original_Run_complete_unchanged=True,
      original_build_admission_complete_inverse=True,reference_four_sources_unchanged=True,
      batch_plan_sha256=admit.file_digest(a.output/"batch-plan.json")["sha256"],
      all_inputs_unchanged=True,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
