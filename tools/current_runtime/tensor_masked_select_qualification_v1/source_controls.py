#!/usr/bin/env python3
"""Pure full-source and observer refusal controls. No native process or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main(a):
    need=lambda ok,message:None if ok else (_ for _ in ()).throw(AssertionError(message))
    p=HERE/"admit.py";raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()=="ef2cfbc4a8494e3f2e6823667f5e6ebdc75d4fabc609dedd0246bd61adfed6f0","whole admission")
    spec=importlib.util.spec_from_file_location("masked160_source_admit",p);admit=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=admit;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original observer mode")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,c=admit.admit(a.expected_contract_sha256)
    ref,recipes,expected=admit.reference_binding(c,ledger)
    gate=admit.module(HERE/"gate.py","masked160_source_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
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
    new_successor=json.loads(admit.read(HERE/"masked-select-successor-derivation.json",
        c["local_inputs"]["masked-select-successor-derivation.json"]["sha256"],ledger))
    native_inverse=new_successor["files"]["native.py"]
    original_native=admit.read(HERE/native_inverse["origin"],native_inverse["original_sha256"],ledger)
    for edit in reversed(native_inverse["edits"]):
        before=edit["before"].encode();after=edit["after"].encode()
        need(native_source.count(after)==edit["count"],"whole masked160 native observer inverse occurrence")
        native_source=native_source.replace(after,before,edit["count"])
    need(native_source==original_native and admit.sha(native_source)=="74979d2767638b7582de64f42200c63c3f654e07676202b6d3627d786abbcbcc",
         "entire count158 native observer restored")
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
    counts=dict(cases=0,groups=0,success=0,rejected=0,success_batches=0,rejection_batches=0,
                metadata_snapshots=0,input_public_references=0,raw_bool_characterization_cases=0)
    plan=[];first_snapshot=None;seen_indices=[];group_census=[];exceptions={}
    exception_counts={"RuntimeError":0};refusal_status_counts={2:0,7:0};first_success=None
    first_by_relation={};first_by_dtype={};empty_outputs=0;release_orders={"alias_then_output":0,"output_then_alias":0}
    for group in admit.reference_groups(expected):
        index=group[0]["spec"]["index"]//24
        need(index==counts["groups"] and len(group)==24,"all original independent24-case groups")
        counts["groups"]+=1
        successes=sum(row["status"]=="SUCCESS"for row in group)
        inputs=sum(1 if row["spec"]["relation"]=="same_tensor"else 2 for row in group)
        counts["input_public_references"]+=inputs
        group_census.append(dict(index=index,case_start=index*24,case_stop=index*24+24,
            cases=len(group),success=successes,rejected=len(group)-successes,input_public_references=inputs,
            committed_descriptor_requests=inputs+4*successes))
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
                need(status==admit.reference_exception(row) and status in(2,7),"pre-native frozen exception mapping")
                exception_counts[row["error_type"]]+=1;refusal_status_counts[status]+=1;exceptions.setdefault(status,row)
            raw=wire.packet([gate.command(wire,spec,0x101000001,0x101000002)])
            fields=struct.unpack_from("<8Q",raw,32)
            need(fields==(160,1,1,0x101000001,0x101000002,0,0,0)and len(raw)==96,
                 "exact8-word160 two-input ABI; no appended dimension payload")
            if row["status"]=="SUCCESS":
                empty_outputs+=int(row["output"]["numel"]==0)
                if first_success is None:first_success=row
                first_by_relation.setdefault(spec["relation"],row)
                release_orders[row["release_order"]]+=1
            if spec["category"]=="noncanonical_bool_data"or(spec["category"]=="raw_words_and_mask_bytes"and spec["mask"]["pattern"]=="noncanonical"):
                counts["raw_bool_characterization_cases"]+=1
            for cap in admit.reference_snapshots(row):
                gate.wire_expected(cap);first_by_dtype.setdefault(cap["dtype"],cap)
                need(cap["contiguous"]==gate.contiguous(cap["shape"],cap["strides"])
                     and cap["channels_last"]==gate.channels_last(cap["shape"],cap["strides"]),"all actual reference layout-query fields")
                need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
                     and cap["is_view"]is False and cap["base_is_none"]is True,"all actual detached/noAD reference identities")
                counts["metadata_snapshots"]+=1
                if first_snapshot is None and cap["element_width"]>1:first_snapshot=cap
    need(seen_indices==list(range(20640))and counts["groups"]==860
         and counts["success"]==15540 and counts["rejected"]==5100
         and counts["input_public_references"]==41046,"all original denominators, every index exactly once")
    need(exception_counts=={"RuntimeError":5100} and refusal_status_counts=={2:4980,7:120},
         "all original incompatible-shape and non-Bool-mask exceptions")
    need(set(first_by_relation)=={"independent","same_tensor","detached_alias"} and first_snapshot is not None,
         "actual full positive rows for every relation and a multi-byte dtype")
    highwater=json.loads(admit.read(HERE/"descriptor-highwater-census.json",
        c["local_inputs"]["descriptor-highwater-census.json"]["sha256"],ledger))
    need(highwater["rows"]==group_census,
         "every group includes exact independent inputs plus output/output-alias/two empty Version aliases")
    need(counts["metadata_snapshots"]==377820 and empty_outputs==c["reference_empty_output_cases"]==7400
         and counts["raw_bool_characterization_cases"]==54 and release_orders==c["reference_release_order"],
         "all23 success/four refusal snapshots, empty results, raw words and interleaved releases retained")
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
    need(first_snapshot["element_width"]>1,"actual positive multi-byte snapshot precedes alignment mutations")
    gate.wire_expected(first_snapshot)
    for key,value in(("storage_offset",first_snapshot["storage_offset"]+1),("dtype","torch.int32"),("element_width",first_snapshot["element_width"]*2)):
        bad=dict(first_snapshot,**{key:value});rejects("wire-reference-"+key,lambda bad=bad:gate.wire_expected(bad))
    original=json.loads(admit.read(admit.AUTH,admit.AUTH_SHA,ledger))
    need(len(original["output_pages_raw"])==1,"exact actual one-page source output")
    t=admit.unwrap(original["terminal_raw"]);o=admit.unwrap(original["output_pages_raw"][0])
    need(admit.authority(original["terminal_raw"],original["output_pages_raw"][0],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES)
         ==json.loads(admit.read(admit.SOURCE_REPORT,admit.SOURCE_REPORT_SHA,ledger)),
         "actual full positive SOURCE authority precedes all mutations")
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
    need(len(negative)==59,"all35 snapshot, three dtype/offset,17 authority and four exact-input controls retained")
    control_sections={"inherited_snapshot_wire_authority_input":len(negative)}
    mark=len(negative)
    need(gate.command(wire,expected[0],1,2)==(160,1,1,1,2,0,0,0),"actual frozen specification positive control")
    for label,field,value in(("extra-field","keepdim",False),("operation","operation","prod"),("relation","relation","unrecorded")):
        bad=copy.deepcopy(expected[0]);bad[field]=value
        rejects("command-"+label,lambda bad=bad:gate.command(wire,bad,1,2))
    for field in sorted(expected[0]):
        bad=copy.deepcopy(expected[0]);del bad[field]
        rejects("command-missing-"+field,lambda bad=bad:gate.command(wire,bad,1,2))
    control_sections["command_specification"]=len(negative)-mark
    need(control_sections["command_specification"]==9,"six missing fields plus three altered specification controls")
    mark=len(negative)
    for status in(2,7):
        need(gate.reference_refusal_status(exceptions[status])==admit.reference_exception(exceptions[status])==status,
             "actual original exception positive control")
        for field,value in(("status","SUCCESS"),("error_type","IndexError"),("message",None),("operation","prod")):
            bad=copy.deepcopy(exceptions[status])
            if field=="operation":bad["spec"][field]=value
            else:bad[field]=value
            rejects("exception-%d-%s"%(status,field),lambda bad=bad:gate.reference_refusal_status(bad))
        bad=copy.deepcopy(exceptions[status]);bad["spec"]["mask"]["dtype"]=1
        bad["spec"]["mask"]["shape"]=copy.deepcopy(bad["spec"]["input"]["shape"])
        rejects("exception-%d-now-compatible-Bool"%status,lambda bad=bad:gate.reference_refusal_status(bad))
    control_sections["exception_mapping"]=len(negative)-mark
    need(control_sections["exception_mapping"]==10,"five altered exception controls for each actual rejection class")
    mark=len(negative)
    for relation,row in sorted(first_by_relation.items()):
        admit.reference_row(row)
        for field in("same_tensor","same_storage","input_version","mask_version"):
            bad=copy.deepcopy(row);value=bad["input_relationship"][field]
            bad["input_relationship"][field]=not value if type(value)is bool else value+1
            rejects("reference-%s-input-identity-%s"%(relation,field),lambda bad=bad:admit.reference_row(bad))
    for field in sorted(first_success):
        bad=copy.deepcopy(first_success);del bad[field]
        rejects("reference-missing-"+field,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["extra"]=True
    rejects("reference-extra-field",lambda bad=bad:admit.reference_row(bad))
    for container in("before","input_after"):
        for role in("input","mask"):
            bad=copy.deepcopy(first_success);bad[container][role]["version"]+=1
            rejects("reference-%s-%s-version"%(container,role),lambda bad=bad:admit.reference_row(bad))
    for field in sorted(first_success["output_relationship"]):
        bad=copy.deepcopy(first_success);bad["output_relationship"][field]=True
        rejects("reference-output-identity-"+field,lambda bad=bad:admit.reference_row(bad))
    for field in("same_tensor","same_storage"):
        bad=copy.deepcopy(first_success);bad["output_alias_relationship"][field]=not bad["output_alias_relationship"][field]
        rejects("reference-output-alias-"+field,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["fill_returns_same_alias"]=False
    rejects("reference-fill-identity",lambda bad=bad:admit.reference_row(bad))
    for field,value in(("shape",[999]),("strides",[2]),("storage_offset",first_success["output"]["element_width"]),
                       ("version",1),("dtype","torch.int32")):
        bad=copy.deepcopy(first_success);bad["output"][field]=value
        rejects("reference-fresh-output-"+field,lambda bad=bad:admit.reference_row(bad))
    for delta in(0,2):
        bad=copy.deepcopy(first_success);bad["output_after_mutation"]["version"]=bad["output"]["version"]+delta
        rejects("reference-output-version-delta-"+str(delta),lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["output_alias_after_mutation"]["version"]+=1
    rejects("reference-alias-version-not-shared",lambda bad=bad:admit.reference_row(bad))
    for container in("inputs_after_output_mutation","inputs_after_output_release"):
        for role in("input","mask"):
            bad=copy.deepcopy(first_success);bad[container][role]["version"]+=1
            rejects("reference-%s-%s"%(container,role),lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["release_order"]="unrecorded"
    rejects("reference-release-order",lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["output_survivor"]["version"]+=1
    rejects("reference-release-survivor",lambda bad=bad:admit.reference_row(bad))
    for ordinal,role in enumerate(("input","mask")):
        def witness_change(path,value):
            bad=copy.deepcopy(first_success);target=bad["input_version_witnesses"][ordinal]
            for field in path[:-1]:target=target[field]
            target[path[-1]]=value;return bad
        original=first_success["input_version_witnesses"][ordinal]
        changes=[
          ("target",("target",),"mask"if role=="input"else"input"),
          ("fill-identity",("fill_returns_same_tensor",),False),
          ("shape",("alias_before","shape"),[1]),
          ("stride",("alias_before","strides"),[2]),
          ("offset",("alias_before","storage_offset"),original["alias_before"]["element_width"]),
          ("physical",("alias_before","physical_hex"),original["alias_before"]["physical_hex"]+"00"),
          ("alias-version",("alias_after","version"),original["alias_after"]["version"]+1),
          ("alias-physical",("alias_after","physical_hex"),original["alias_after"]["physical_hex"]+"00")]
        for seen in("input","mask"):
            changes.append(("input-version-"+seen,("inputs_after",seen,"version"),original["inputs_after"][seen]["version"]+1))
            changes.append(("relationship-version-"+seen,("relationship_after",seen+"_version"),original["relationship_after"][seen+"_version"]+1))
        for label,path,value in changes:
            bad=witness_change(path,value)
            rejects("reference-empty-%s-%s"%(role,label),lambda bad=bad:admit.reference_row(bad))
        bad=copy.deepcopy(first_success);del bad["input_version_witnesses"][ordinal]["alias_after"]
        rejects("reference-empty-%s-missing-alias-after"%role,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["input_version_witnesses"]=bad["input_version_witnesses"][:1]
    rejects("reference-missing-second-input-Version",lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["input_version_witnesses"].reverse()
    rejects("reference-reordered-input-Versions",lambda bad=bad:admit.reference_row(bad))
    for role in("input","mask"):
        bad=copy.deepcopy(first_success);bad["inputs_after_all_witness_releases"][role]["version"]+=1
        rejects("reference-final-input-Version-"+role,lambda bad=bad:admit.reference_row(bad))
    control_sections["complete_reference_lifetimes"]=len(negative)-mark
    mark=len(negative);metadata_positives=[]
    need(set(first_by_dtype)==set(gate.NAME_DTYPES),"all six original public dtype snapshot positives")
    for dtype_name,cap in sorted(first_by_dtype.items()):
        expected_cap=gate.wire_expected(cap);dtype,width=gate.NAME_DTYPES[dtype_name]
        rank=len(cap["shape"]);handle=0x101000001
        q=[1,dtype,rank,cap["numel"],expected_cap["offset"],cap["storage_bytes"]//width,
           0x102000001,0x103000001,cap["version"],0,0,0,
           0 if rank<=4 else 0x106000001,0 if rank<=4 else 64+16*rank]+cap["shape"]+cap["strides"]
        query=dict(opcode=147,value=handle,payload=struct.pack("<"+"Q"*len(q),*q))
        read=dict(opcode=147,value=handle,payload=bytes.fromhex(cap["logical_hex"]))
        need(native.Run.metadata(None,query,read,handle,expected_cap,"source-positive-"+dtype_name)==tuple(q),
             "actual-reference-derived observer query positive; no product executed")
        metadata_positives.append(dict(dtype=dtype_name,reference_snapshot=cap,query_payload_hex=query["payload"].hex(),
          logical_payload_hex=read["payload"].hex(),symbolic_identity_only=True,native_executed=False))
        for label,slot,value in(("dtype",1,dtype^1),("extent",5,q[5]+1),("offset",4,q[4]+1),
                               ("version",8,q[8]+1),("requires-grad",9,1),("geometry-owner",12,0x102000001)):
            badq=list(q);badq[slot]=value;bad=dict(query,payload=struct.pack("<"+"Q"*len(badq),*badq))
            rejects("metadata-%s-%s"%(dtype_name,label),
                    lambda bad=bad,read=read,expected_cap=expected_cap:native.Run.metadata(None,bad,read,handle,expected_cap,"negative"))
        bad=dict(query,value=handle+1)
        rejects("metadata-"+dtype_name+"-query-handle",
                lambda bad=bad,read=read,expected_cap=expected_cap:native.Run.metadata(None,bad,read,handle,expected_cap,"negative"))
        bad=dict(read,opcode=148)
        rejects("metadata-"+dtype_name+"-read-opcode",
                lambda bad=bad,query=query,expected_cap=expected_cap:native.Run.metadata(None,query,bad,handle,expected_cap,"negative"))
        bad=dict(read,payload=read["payload"]+b"\0")
        rejects("metadata-"+dtype_name+"-logical-bytes",
                lambda bad=bad,query=query,expected_cap=expected_cap:native.Run.metadata(None,query,bad,handle,expected_cap,"negative"))
    control_sections["six_dtype_query_metadata"]=len(negative)-mark
    need(len(metadata_positives)==6 and control_sections["six_dtype_query_metadata"]==54,
         "nine full metadata mutations for each actual public dtype")
    need(sum(control_sections.values())==len(negative)and len(set(negative))==len(negative),
         "all source refusal controls accounted exactly once")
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
            result=[]
            for cmd in commands:
                self.serial+=1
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
    final=planner(symbolic,recipes,pt)
    need(final["request_plan_only"]is True and final["native_Owner_observation"]is False
         and final["post_release_refusals"]==3 and len(final["protocol_plan"])==63
         and pt["protocol_refusals"]==len(symbolic.rows)==66 and pt["late_failure_transactions"]==8
         and len({x["label"]for x in symbolic.rows})==66
         and sum(row["late"]for row in final["protocol_plan"])==8,
         "complete66 declared protocol requests including eight late failures; no native result")
    need([{key:row[key]for key in("label","status","late","request_sha256")}for row in final["protocol_plan"]]
         ==[dict(label=row["label"],status=row["expected_status"],
             late=row["label"].startswith("late-"),request_sha256=row["request_sha256"])for row in symbolic.rows[:63]],
         "every separately constructed protocol request matches the original plan in exact order")
    dump(a.output/"observer-metadata-positive-controls.json",metadata_positives)
    dump(a.output/"protocol-request-plan.json",dict(symbolic_handles=True,native_executed=False,
         Owner_outcomes_observed=False,rows=symbolic.rows,late_transactions=pt["late_failure_transactions"]))
    admit.finish_inputs(ledger)
    dump(a.output/"batch-plan.json",plan);dump(a.output/"source-proof.json",profile)
    dump(a.output/"reference-binding.json",ref);dump(a.output/"input-census.json",ledger)
    report=dict(schema="heptatorch.masked-select1467.qualification-source-controls.v1",
      status="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      native_executed=False,Torch_executed=False,interpreter_used=False,counts=counts,
      negative_count=len(negative),negative_controls=negative,original_Run_complete_unchanged=False,original_Run_complete_inverse=True,
      complete_six_dtype_and_Version_metadata_body_inverse=True,
      inherited_generic_refusal_controls=59,additional_masked_select_refusal_controls=len(negative)-59,
      control_sections=control_sections,six_dtype_metadata_positive_controls=len(metadata_positives),
      reference_exception_counts=exception_counts,reference_status_counts=refusal_status_counts,
      exception_status_map={"non_Bool_mask":7,"incompatible_broadcast":2},
      planned_protocol_refusals=66,planned_late_transactions=8,late_failures_included_in_protocol_total=True,
      protocol_plan_is_not_native_or_Owner_evidence=True,
      original_build_admission_complete_inverse=True,reference_complete_sources_unchanged=True,
      batch_plan_sha256=admit.file_digest(a.output/"batch-plan.json")["sha256"],
      all_inputs_unchanged=True,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
