#!/usr/bin/env python3
"""Pure full-source and observer refusal controls. No native process or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main(a):
    need=lambda ok,message:None if ok else (_ for _ in ()).throw(AssertionError(message))
    p=HERE/"admit.py";raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()=="c1caa243204770a14282fae5dd6c999dcc1c18cbc0ef22bb87380fb86abc6ab1","whole admission")
    spec=importlib.util.spec_from_file_location("cumextrema157_source_admit",p);admit=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=admit;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original observer mode")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,c=admit.admit(a.expected_contract_sha256)
    ref,recipes,expected=admit.reference_binding(c,ledger)
    gate=admit.module(HERE/"gate.py","cumextrema157_source_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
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
    native_source=admit.read(HERE/"native.py",c["local_inputs"]["native.py"]["sha256"],ledger)
    successor=json.loads(admit.read(HERE/"cumextrema-successor-derivation.json",
        c["local_inputs"]["cumextrema-successor-derivation.json"]["sha256"],ledger))
    native_row=successor["files"]["native.py"]
    need(native_row["edits"]==[dict(before='need(q[8:12] == (0, 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]',
         after='need(q[8:12] == (expected["version"], 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]',count=1)],
         "the only new native-support predicate binds the actual recorded output Version")
    restored_native=native_source.decode()
    for edit in reversed(native_row["edits"]):
        need(restored_native.count(edit["after"])==edit["count"],"native whole predecessor inverse occurrence")
        restored_native=restored_native.replace(edit["after"],edit["before"])
    original_native=admit.read(HERE/native_row["origin"],native_row["original_sha256"],ledger)
    need(restored_native.encode()==original_native,"entire original native transport and predicates restored")
    native_source=original_native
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
    plan=[];first_snapshot=None;first_success=None;seen_indices=[];geometry_census=[];exceptions={};exception_counts={"IndexError":0}
    for group in admit.reference_groups(expected):
        counts["geometries"]+=1
        successes=sum(row["status"]=="SUCCESS"for row in group);index=group[0]["spec"]["geometry"]["index"]
        event_order=[]
        for batch in gate.batches(group):
            status=batch[0]["status"];indices=[r["spec"]["index"]for r in batch]
            need(len(batch)<=12 and all(r["status"]==status for r in batch),"exact homogeneous bounded native paired batches")
            need(status!="REJECTED"or len(batch)==1,"every original rejection isolated")
            plan.append(dict(first=indices[0],last=indices[-1],count=len(batch),reference_status=status))
            seen_indices.extend(indices)
            counts["success_batches"if status=="SUCCESS"else"rejection_batches"]+=1
            if status=="SUCCESS":
                # execute_batch publishes every pair first; each pair then creates
                # two empty Version aliases. Released descriptor indices still count.
                for r in batch:
                    for name in("values","indices"):event_order.append(["result",r["spec"]["index"],name])
                for r in batch:
                    for name in("values","indices"):event_order.append(["temporary-version-alias",r["spec"]["index"],name])
        need(len(event_order)==4*successes,"all actual public descriptor creation events")
        geometry_census.append(dict(index=index,rank=group[0]["spec"]["geometry"]["rank"],
            cases=len(group),success=successes,rejected=len(group)-successes,
            result_descriptors=2*successes,temporary_alias_descriptors=2*successes,
            descriptor_creation_events=len(event_order),descriptor_event_order_sha256=admit.digest(event_order),
            conditional_next_index=4*successes+2,conditional_pages=(4*successes+1)//256+1))
        for row in group:
            spec=row["spec"];counts["cases"]+=1;counts["success"if row["status"]=="SUCCESS"else"rejected"]+=1
            if row["status"]=="REJECTED":
                status=gate.reference_refusal_status(row)
                need(status=={"IndexError":2}[row["error_type"]],"pre-native frozen exception mapping")
                exception_counts[row["error_type"]]+=1;exceptions.setdefault(row["error_type"],row)
            raw=wire.packet([gate.command(wire,spec,0x101000001)])
            fields=struct.unpack_from("<8Q",raw,32)
            dimension=spec["dim"];need(dimension["kind"]=="int" and "keepdim"not in spec,"required axis only")
            value=dimension["value"]&((1<<64)-1)
            need(fields==(157,1,gate.ACTIONS[spec["operation"]],0x101000001,value,0,0,0)
                 and len(raw)==96,"exact8-word required signed dimension ABI without a payload")
            if row["status"]=="SUCCESS"and first_success is None:first_success=row
            for cap in [row["before"],row["input_after"]]+([row["values"],row["indices"]]if row["status"]=="SUCCESS"else[]):
                gate.wire_expected(cap)
                need(cap["contiguous"]==gate.contiguous(cap["shape"],cap["strides"])
                     and cap["channels_last"]==gate.channels_last(cap["shape"],cap["strides"]),"all actual reference layout-query fields")
                need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
                     and cap["is_view"]is False and cap["base_is_none"]is True,"all actual detached/noAD reference identities")
                counts["metadata_snapshots"]+=1
                if first_snapshot is None:first_snapshot=cap
    need(seen_indices==list(range(43264))and counts["geometries"]==1691
         and counts["success"]==29736 and counts["rejected"]==13528,"all original denominators, every index exactly once")
    need(counts["success_batches"]==c["successful_batches"],"complete fixed-reference paired batch population")
    need(exception_counts=={"IndexError":13528},"complete original exception class counts")
    highwater=json.loads(admit.read(HERE/"descriptor-highwater-census.json",
        c["local_inputs"]["descriptor-highwater-census.json"]["sha256"],ledger))
    need(highwater["rows"]==geometry_census,"every geometry high-water row equals the complete fixed reference")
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
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),"1a26a5b9221-10ced-efbd",1074))
    for key,value in(("eof",False),("offset",1),("next_offset",1073),("size",1073),("bytes_hex","00"),("text","bad")):
        bad=copy.deepcopy(o);bad["stdout"][key]=value
        rejects("whole-output-"+key,lambda bad=bad:admit.authority(json.dumps(t),json.dumps(bad),"1a26a5b9221-10ced-efbd",1074))
    for key,value in(("log_synced",False),("log_truncated",True),("log_errors","error")):
        bad=copy.deepcopy(t);bad[key]["stdout"]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority(json.dumps(bad),json.dumps(o),"1a26a5b9221-10ced-efbd",1074))
    for path in(HERE/"native.py",admit.Q/"source-contract.json",admit.D/"build.json"):
        rejects("whole-input-pin-"+path.name,lambda path=path:admit.read(path,"0"*64))
    rejects("qualification-contract-pin",lambda:admit.verify_local("0"*64))
    bad=copy.deepcopy(expected[0]);bad["keepdim"]=False
    rejects("bad-command-unsupported-keepdim",lambda:gate.command(wire,bad,1))
    bad=copy.deepcopy(expected[0]);bad["operation"]="prod"
    rejects("bad-command-operation",lambda:gate.command(wire,bad,1))
    for label,dimension in(("kind",dict(kind="tuple",value=[])),("absent-axis",dict(kind="none",value=None)),
                            ("bool-value",dict(kind="int",value=True)),("signed-overflow",dict(kind="int",value=1<<63))):
        bad=copy.deepcopy(expected[0]);bad["dim"]=dimension
        rejects("bad-command-required-dimension-"+label,lambda bad=bad:gate.command(wire,bad,1))
    need(gate.reference_refusal_status(exceptions["IndexError"])==2,"actual fixed IndexError is a positive control")
    def changed_exception(field,value):
        bad=copy.deepcopy(exceptions["IndexError"])
        if field in("error_type","message"):bad[field]=value
        else:bad["spec"][field]=value
        return bad
    for label,bad in(
      ("unsupported-keep",changed_exception("keepdim",False)),
      ("other-operation",changed_exception("operation","prod")),
      ("index-none",changed_exception("dim",dict(kind="none",value=None))),
      ("index-valid-axis",changed_exception("dim",dict(kind="int",value=0))),
      ("index-bool",changed_exception("dim",dict(kind="int",value=True))),
      ("index-signed-overflow",changed_exception("dim",dict(kind="int",value=1<<63))),
      ("unrecorded-exception",changed_exception("error_type","TypeError")),
      ("unrecorded-message",changed_exception("message",None))):
        rejects("exception-status-"+label,lambda bad=bad:gate.reference_refusal_status(bad))
    need(len(negative)==73,"fixed independent source/capture/authority and exception-mapping refusal controls")
    original_negative=list(negative)
    paired_negative=[];paired_positive=[]
    def pair_rejects(label,fn):
        before_count=len(negative);rejects("paired-"+label,fn)
        need(len(negative)==before_count+1,"one explicit paired observer refusal")
        paired_negative.append("paired-"+label)
    h1,h2=0x101000001,0x101000002
    good_pair=dict(opcode=157,value=h1,payload=struct.pack("<2Q",h1,h2))
    need(gate.owning_pair(good_pair)==(h1,h2),"two owning payload handles positive")
    paired_positive.append("two-distinct-owning-payload-handles")
    pair_bads=[
      ("opcode",dict(good_pair,opcode=156)),
      ("short",dict(good_pair,payload=struct.pack("<Q",h1))),
      ("long",dict(good_pair,payload=struct.pack("<3Q",h1,h2,h1))),
      ("partial-word",dict(good_pair,payload=b"bad")),
      ("zero-values",dict(good_pair,value=0,payload=struct.pack("<2Q",0,h2))),
      ("zero-indices",dict(good_pair,payload=struct.pack("<2Q",h1,0))),
      ("same-handle",dict(good_pair,payload=struct.pack("<2Q",h1,h1))),
      ("header-is-not-values",dict(good_pair,value=h2)),
      ("values-not-Tensor",dict(good_pair,value=0x102000001,payload=struct.pack("<2Q",0x102000001,h2))),
      ("indices-not-Tensor",dict(good_pair,payload=struct.pack("<2Q",h1,0x103000001)))]
    for label,bad in pair_bads:pair_rejects("payload-"+label,lambda bad=bad:gate.owning_pair(bad))
    need(first_success is not None,"actual paired reference success")
    for phase in("after_values_add_zero","after_indices_add_zero"):
        actual=gate.expected_after_versions(first_success,phase)
        need(set(actual)=={"values","indices"},"two complete actual reference snapshots")
        paired_positive.append("actual-reference-"+phase)
    version_fields=first_success["version_independence"]
    for key in("all_three_complete_non_version_snapshots_unchanged",
               "values_mutation_changes_only_values","indices_mutation_changes_only_indices"):
        bad=copy.deepcopy(first_success);bad["version_independence"][key]=False
        pair_rejects("false-"+key,lambda bad=bad:gate.expected_after_versions(bad,"after_values_add_zero"))
    for key in("values_version_delta","indices_version_delta"):
        bad=copy.deepcopy(first_success);bad["version_independence"][key]=2
        pair_rejects("changed-"+key,lambda bad=bad:gate.expected_after_versions(bad,"after_values_add_zero"))
    for key in sorted(version_fields):
        bad=copy.deepcopy(first_success);del bad["version_independence"][key]
        pair_rejects("missing-version-"+key,lambda bad=bad:gate.expected_after_versions(bad,"after_values_add_zero"))
    bad=copy.deepcopy(first_success);bad["version_independence"]["extra"]=True
    pair_rejects("extra-version-field",lambda:gate.expected_after_versions(bad,"after_values_add_zero"))
    for phase,key in(("before","values"),("after_values_add_zero","input"),
                     ("after_values_add_zero","indices"),("after_indices_add_zero","input"),
                     ("after_indices_add_zero","values"),("input_after_both","version")):
        bad=copy.deepcopy(first_success);bad["version_independence"][phase][key]+=1
        pair_rejects("incorrect-transition-"+phase+"-"+key,
            lambda bad=bad:gate.expected_after_versions(bad,"after_values_add_zero"))
    pair_rejects("unrecorded-phase",lambda:gate.expected_after_versions(first_success,"unrecorded"))
    sample=gate.wire_expected(first_success["values"]);rank=len(sample["shape"])
    def metadata_fixture(version):
        expected=dict(sample,version=version)
        q=[1,2,rank,expected["numel"],expected["offset"],expected["storage_bytes"]//8,
           0x102000001,0x103000001,version,0,0,0,
           0 if rank<=4 else 0x106000001,0 if rank<=4 else 64+16*rank,
           *expected["shape"],*expected["strides"]]
        return expected,q
    def check_metadata(expected,q):
        query=dict(opcode=147,value=h1,payload=struct.pack("<"+"Q"*len(q),*q))
        read=dict(opcode=147,value=h1,payload=bytes.fromhex(expected["logical_hex"]))
        return native.Run.metadata(None,query,read,h1,expected,"source-only-metadata-control")
    for version in(0,1):
        expected,q=metadata_fixture(version)
        need(tuple(q)==check_metadata(expected,q),"exact actual expected Version metadata accepted")
        paired_positive.append("exact-query-version-%d"%version)
        bad=list(q);bad[8]=1-version
        pair_rejects("query-version-%d"%version,
            lambda expected=expected,bad=bad:check_metadata(expected,bad))
    expected,q=metadata_fixture(1)
    for at in(9,10,11):
        bad=list(q);bad[at]=1
        pair_rejects("query-noAD-%d"%at,lambda bad=bad:check_metadata(expected,bad))
    for at,token in((6,0x103000001),(7,0x102000001)):
        bad=list(q);bad[at]=token
        pair_rejects("query-identity-%d"%at,lambda bad=bad:check_metadata(expected,bad))
    bad=list(q);bad[13]+=8
    pair_rejects("query-geometry-length",lambda:check_metadata(expected,bad))
    need(len(paired_negative)==40 and len(paired_positive)==5 and len(negative)==113,
         "all newly executed dual-output/Version observer controls are counted separately")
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
         and pt["protocol_refusals"]==len(symbolic.rows)==139 and pt["late_failure_transactions"]==8
         and len({x["label"]for x in symbolic.rows})==139,"complete declared protocol request population before native")
    dump(a.output/"protocol-request-plan.json",dict(symbolic_handles=True,native_executed=False,
         Owner_outcomes_observed=False,rows=symbolic.rows,late_transactions=pt["late_failure_transactions"]))
    admit.finish_inputs(ledger)
    dump(a.output/"batch-plan.json",plan);dump(a.output/"source-proof.json",profile)
    dump(a.output/"reference-binding.json",ref);dump(a.output/"input-census.json",ledger)
    report=dict(schema="heptatorch.rankn-i64-cumextrema1443.qualification-source-controls.v1",
      status="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      native_executed=False,Torch_executed=False,interpreter_used=False,counts=counts,
      negative_count=len(original_negative),negative_controls=original_negative,
      paired_negative_count=len(paired_negative),paired_negative_controls=paired_negative,
      paired_positive_controls=paired_positive,total_new_executed_negative_controls=len(negative),
      original_Run_complete_inverse_verified=True,only_native_metadata_change_is_observed_version=True,
      reference_exception_counts=exception_counts,exception_status_map={"IndexError":2},
      planned_protocol_refusals=139,planned_late_transactions=8,protocol_plan_is_not_native_or_Owner_evidence=True,
      original_build_admission_complete_inverse=True,reference_complete_sources_unchanged=True,
      batch_plan_sha256=admit.file_digest(a.output/"batch-plan.json")["sha256"],
      all_inputs_unchanged=True,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
