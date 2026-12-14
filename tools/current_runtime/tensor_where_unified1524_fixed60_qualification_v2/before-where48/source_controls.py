#!/usr/bin/env python3
"""Pure full-source and observer refusal controls. No native process or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def complete_reference_lifetime_controls(admit,first_success,first_by_binding,rejects):
    """Every original observable lifetime predicate extended to three roles."""
    roles=("self","mask","source")
    for binding,row in sorted(first_by_binding.items()):
        admit.reference_row(row)
        for container in ("input_relationship","relationship_after"):
            for pair,relationship in sorted(row[container].items()):
                for field in ("same_tensor","same_storage","left_version","right_version"):
                    bad=copy.deepcopy(row);value=bad[container][pair][field]
                    bad[container][pair][field]=not value if type(value)is bool else value+1
                    rejects("reference-%s-%s-%s-%s"%(binding,container,pair,field),lambda bad=bad:admit.reference_row(bad))
    for field in sorted(first_success):
        bad=copy.deepcopy(first_success);del bad[field]
        rejects("reference-missing-"+field,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["extra"]=True
    rejects("reference-extra-field",lambda bad=bad:admit.reference_row(bad))
    for container in ("before","input_after"):
        for role in roles:
            bad=copy.deepcopy(first_success);bad[container][role]["version"]+=1
            rejects("reference-%s-%s-version"%(container,role),lambda bad=bad:admit.reference_row(bad))
    for role in roles:
        for field in ("same_tensor","same_storage"):
            bad=copy.deepcopy(first_success);bad["output_relationship"][role][field]=True
            rejects("reference-output-identity-%s-%s"%(role,field),lambda bad=bad:admit.reference_row(bad))
    for field in ("same_tensor","same_storage"):
        bad=copy.deepcopy(first_success);bad["output_alias_relationship"][field]=not bad["output_alias_relationship"][field]
        rejects("reference-output-alias-"+field,lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["fill_returns_same_alias"]=False
    rejects("reference-fill-identity",lambda bad=bad:admit.reference_row(bad))
    for field,value in (("shape",[999]),("strides",[2]),("storage_offset",first_success["output"]["element_width"]),
                        ("version",1),("dtype","torch.int32")):
        bad=copy.deepcopy(first_success);bad["output"][field]=value
        rejects("reference-fresh-output-"+field,lambda bad=bad:admit.reference_row(bad))
    for delta in (0,2):
        bad=copy.deepcopy(first_success);bad["output_after_mutation"]["version"]=bad["output"]["version"]+delta
        rejects("reference-output-version-delta-"+str(delta),lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["output_alias_after_mutation"]["version"]+=1
    rejects("reference-alias-version-not-shared",lambda bad=bad:admit.reference_row(bad))
    for container in ("inputs_after_output_mutation","inputs_after_output_release"):
        for role in roles:
            bad=copy.deepcopy(first_success);bad[container][role]["version"]+=1
            rejects("reference-%s-%s"%(container,role),lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["release_order"]="unrecorded"
    rejects("reference-release-order",lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["output_survivor"]["version"]+=1
    rejects("reference-release-survivor",lambda bad=bad:admit.reference_row(bad))
    for ordinal,role in enumerate(roles):
        def witness_change(path,value):
            bad=copy.deepcopy(first_success);target=bad["input_version_witnesses"][ordinal]
            for field in path[:-1]:target=target[field]
            target[path[-1]]=value;return bad
        original=first_success["input_version_witnesses"][ordinal]
        changes=[
          ("target",("target",),roles[(ordinal+1)%3]),
          ("fill-identity",("fill_returns_same_tensor",),False),
          ("shape",("alias_before","shape"),[1]),
          ("stride",("alias_before","strides"),[2]),
          ("offset",("alias_before","storage_offset"),original["alias_before"]["element_width"]),
          ("physical",("alias_before","physical_hex"),original["alias_before"]["physical_hex"]+"00"),
          ("alias-version",("alias_after","version"),original["alias_after"]["version"]+1),
          ("alias-physical",("alias_after","physical_hex"),original["alias_after"]["physical_hex"]+"00")]
        for seen in roles:
            changes.append(("input-version-"+seen,("inputs_after",seen,"version"),original["inputs_after"][seen]["version"]+1))
        for pair,relation in sorted(original["relationship_after"].items()):
            for field in ("left_version","right_version","same_storage","same_tensor"):
                value=relation[field];value=not value if type(value)is bool else value+1
                changes.append(("relationship-"+pair+"-"+field,("relationship_after",pair,field),value))
        for label,path,value in changes:
            bad=witness_change(path,value)
            rejects("reference-empty-%s-%s"%(role,label),lambda bad=bad:admit.reference_row(bad))
        bad=copy.deepcopy(first_success);del bad["input_version_witnesses"][ordinal]["alias_after"]
        rejects("reference-empty-%s-missing-alias-after"%role,lambda bad=bad:admit.reference_row(bad))
    for missing in range(3):
        bad=copy.deepcopy(first_success);del bad["input_version_witnesses"][missing]
        rejects("reference-missing-input-Version-"+roles[missing],lambda bad=bad:admit.reference_row(bad))
    bad=copy.deepcopy(first_success);bad["input_version_witnesses"].reverse()
    rejects("reference-reordered-input-Versions",lambda bad=bad:admit.reference_row(bad))
    for role in roles:
        bad=copy.deepcopy(first_success);bad["inputs_after_all_witness_releases"][role]["version"]+=1
        rejects("reference-final-input-Version-"+role,lambda bad=bad:admit.reference_row(bad))

def complete_source_page_controls(admit,original,rejects):
    """Exact continuous pages, including empty stderr pages; no H executed."""
    terminal=admit.unwrap(original["terminal_raw"])
    pages=[admit.unwrap(x)for x in original["output_pages_raw"]]
    def run(t,ps):return admit.authority_pages(json.dumps(t),[json.dumps(p)for p in ps],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES)
    for stream in ("stdout","stderr"):
        for field in ("seen","stored"):
            bad=copy.deepcopy(terminal);bad["log_bytes"][stream][field]+=1
            rejects("pages-terminal-"+stream+"-"+field,lambda bad=bad:run(bad,pages))
    for ordinal,page in enumerate(pages):
        for stream in ("stdout","stderr"):
            for field in ("offset","next_offset","size"):
                bad=copy.deepcopy(pages);bad[ordinal][stream][field]+=1
                rejects("pages-%d-%s-%s"%(ordinal,stream,field),lambda bad=bad:run(terminal,bad))
            bad=copy.deepcopy(pages);bad[ordinal][stream]["eof"]=not bad[ordinal][stream]["eof"]
            rejects("pages-%d-%s-eof"%(ordinal,stream),lambda bad=bad:run(terminal,bad))
        bad=copy.deepcopy(pages);bad[ordinal]["job_id"]="wrong"
        rejects("pages-%d-job"%ordinal,lambda bad=bad:run(terminal,bad))
        bad=copy.deepcopy(pages);bad[ordinal]["stdout"]["text"]+="changed"
        rejects("pages-%d-raw-text"%ordinal,lambda bad=bad:run(terminal,bad))
    for label,bad in (("remove-first",pages[1:]),("remove-middle",pages[:3]+pages[4:]),
                      ("remove-last",pages[:-1]),("duplicate-middle",pages[:3]+pages[2:]),
                      ("duplicate-last",pages+[pages[-1]]),("empty",[]),("reverse",list(reversed(pages)))):
        rejects("pages-"+label,lambda bad=bad:run(terminal,bad))
    bad=copy.deepcopy(pages);bad[0]["stdout"]["offset"]=False
    rejects("pages-boolean-offset",lambda bad=bad:run(terminal,bad))

def main(a):
    need=lambda ok,message:None if ok else (_ for _ in ()).throw(AssertionError(message))
    p=HERE/"admit.py";raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()=="bc3a933417ce38b20a7c5ed14686a301276682f181f78f674898c042dcea6538","whole admission")
    spec=importlib.util.spec_from_file_location("masked161_source_admit",p);admit=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=admit;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original observer mode")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,c=admit.admit(a.expected_contract_sha256)
    ref,recipes,expected=admit.reference_binding(c,ledger)
    gate=admit.module(HERE/"gate.py","masked161_source_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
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
    need(native_source==admit.read(HERE/"before-161/native.py","42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",ledger),
         "entire masked160 native transport, dtype widths, metadata and Owner capture unchanged")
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
    proxy_positive_outputs={};proxy_case_plan=[]
    counts=dict(cases=0,groups=0,success=0,rejected=0,success_batches=0,rejection_batches=0,
                metadata_snapshots=0,input_public_references=0,raw_bool_characterization_cases=0)
    plan=[];first_snapshot=None;seen_indices=[];group_census=[];exceptions={}
    exception_counts={"RuntimeError":0};refusal_status_counts={2:0,7:0};first_success=None
    first_by_binding={};binding_counts={};first_by_dtype={};empty_outputs=0;release_orders={"alias_then_output":0,"output_then_alias":0}
    for group in admit.reference_groups(expected):
        index=group[0]["spec"]["index"]//24
        need(index==counts["groups"] and len(group)==24,"all original independent24-case groups")
        counts["groups"]+=1
        successes=sum(row["status"]=="SUCCESS"for row in group)
        inputs=sum(binding["kind"]!="same"for row in group for binding in row["spec"]["bindings"].values())
        counts["input_public_references"]+=inputs
        group_census.append(dict(index=index,case_start=index*24,case_stop=index*24+24,
            cases=len(group),success=successes,rejected=len(group)-successes,input_public_references=inputs,
            committed_descriptor_requests=inputs+6*successes))
        for batch in gate.batches(group):
            status=batch[0]["status"];indices=[r["spec"]["index"]for r in batch]
            need(len(batch)<=24 and all(r["status"]==status for r in batch),"exact homogeneous bounded native batches")
            need(status!="REJECTED"or len(batch)==1,"every original rejection isolated")
            plan.append(dict(first=indices[0],last=indices[-1],count=len(batch),reference_status=status))
            seen_indices.extend(indices)
            counts["success_batches"if status=="SUCCESS"else"rejection_batches"]+=1
        for row in group:
            spec=row["spec"];counts["cases"]+=1;counts["success"if row["status"]=="SUCCESS"else"rejected"]+=1
            binding=json.dumps(spec["bindings"],sort_keys=True,separators=(",",":"))
            binding_counts[binding]=binding_counts.get(binding,0)+1
            if row["status"]=="REJECTED":
                status=gate.reference_refusal_status(row)
                need(status==admit.reference_exception(row) and status in(2,7),"pre-native frozen exception mapping")
                exception_counts[row["error_type"]]+=1;refusal_status_counts[status]+=1;exceptions.setdefault(admit.ERROR_MESSAGES[row["message"]],row)
            raw=wire.packet([gate.command(wire,spec,0x101000001,0x101000002,0x101000003)])
            fields=struct.unpack_from("<8Q",raw,32)
            need(fields==(161,1,1,0x101000001,0x101000002,0x101000003,0,0)and len(raw)==96,
                 "exact8-word161 three-input ABI; no appended dimension payload")
            if row["status"]=="SUCCESS":
                empty_outputs+=int(row["output"]["numel"]==0)
                for key in("output_alias_before_mutation","output_alias_after_mutation"):
                    cap=row[key];proxy_cap=gate.mutation_proxy_expected(cap)
                    need(proxy_cap==dict(cap,shape=[cap["numel"]],strides=[1],contiguous=True,channels_last=False),
                         "all other frozen reference fields retained in the legal proxy geometry")
                proxy_positive_outputs.setdefault(row["output"]["dtype"],row["output_alias_before_mutation"])
                proxy_case_plan.append([spec["index"],len(row["output"]["shape"]),row["output"]["numel"],spec["self"]["dtype"]])
                if first_success is None:first_success=row
                first_by_binding.setdefault(binding,row)
                release_orders[row["release_order"]]+=1
            if spec["category"]=="rawBool_layout_tail_cross":
                counts["raw_bool_characterization_cases"]+=1
            for cap in admit.reference_snapshots(row):
                gate.wire_expected(cap);first_by_dtype.setdefault(cap["dtype"],cap)
                need(cap["contiguous"]==gate.contiguous(cap["shape"],cap["strides"])
                     and cap["channels_last"]==gate.channels_last(cap["shape"],cap["strides"]),"all actual reference layout-query fields")
                need(cap["requires_grad"]==0 and cap["is_leaf"]is True and cap["grad_fn"]is None
                     and cap["is_view"]is False and cap["base_is_none"]is True,"all actual detached/noAD reference identities")
                counts["metadata_snapshots"]+=1
                if first_snapshot is None and cap["element_width"]>1:first_snapshot=cap
    need(seen_indices==list(range(38472))and counts["groups"]==1603
         and counts["success"]==30464 and counts["rejected"]==8008
         and counts["input_public_references"]==112022,"all original denominators, every index exactly once")
    need(exception_counts=={"RuntimeError":8008} and refusal_status_counts=={2:7888,7:120}
         and set(exceptions)=={"broadcast","source_short","source_dtype","mask_dtype","canonical_stride_overflow"},
         "all original unnormalized messages and distinct observed exception categories")
    need(binding_counts==c["reference_bindings"] and set(first_by_binding)==set(binding_counts)
         and len(first_by_binding)==9 and first_snapshot is not None,
         "actual full positive rows for all nine three-input bindings and a multi-byte dtype")
    highwater=json.loads(admit.read(HERE/"descriptor-highwater-census.json",
        c["local_inputs"]["descriptor-highwater-census.json"]["sha256"],ledger))
    need(highwater["rows"]==group_census,
         "every group includes exact inputs plus output/full-rank-alias/legal-proxy/three empty Version aliases")
    need(counts["metadata_snapshots"]==1114288 and empty_outputs==c["reference_empty_output_cases"]==4376
         and counts["raw_bool_characterization_cases"]==3136 and release_orders==c["reference_release_order"],
         "all35 success/six refusal snapshots, empty results, raw words and interleaved releases retained")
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
    need(len(original["output_pages_raw"])==7,"exact actual seven-page SOURCE output")
    t=admit.unwrap(original["terminal_raw"]);pages=[admit.unwrap(p)for p in original["output_pages_raw"]];o=pages[0]
    need(admit.authority_pages(original["terminal_raw"],original["output_pages_raw"],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES)
         ==json.loads(admit.read(admit.SOURCE_REPORT,admit.SOURCE_REPORT_SHA,ledger)),
         "actual full positive SOURCE authority precedes all mutations")
    for key,value in(("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),
                      ("terminal_publication_confirmed",False),("timed_out",True),("cancelled",True),("job_id","wrong")):
        bad=copy.deepcopy(t);bad[key]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority_pages(json.dumps(bad),[json.dumps(p)for p in pages],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for key,value in(("eof",not o["stdout"]["eof"]),("offset",1),("next_offset",admit.SOURCE_STDOUT_BYTES-1),("size",admit.SOURCE_STDOUT_BYTES-1),("bytes_hex","00"),("text","bad")):
        bad=copy.deepcopy(o);bad["stdout"][key]=value
        rejects("whole-output-"+key,lambda bad=bad:admit.authority_pages(json.dumps(t),[json.dumps(p)for p in[bad]+pages[1:]],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for key,value in(("log_synced",False),("log_truncated",True),("log_errors","error")):
        bad=copy.deepcopy(t);bad[key]["stdout"]=value
        rejects("authority-"+key,lambda bad=bad:admit.authority_pages(json.dumps(bad),[json.dumps(p)for p in pages],admit.SOURCE_JOB,admit.SOURCE_STDOUT_BYTES))
    for path in(HERE/"native.py",admit.Q/"source-contract.json",admit.D/"build.json"):
        rejects("whole-input-pin-"+path.name,lambda path=path:admit.read(path,"0"*64))
    rejects("qualification-contract-pin",lambda:admit.verify_local("0"*64))
    need(len(negative)==59,"all35 snapshot, three dtype/offset,17 authority and four exact-input controls retained")
    control_sections={"inherited_snapshot_wire_authority_input":len(negative)}
    mark=len(negative)
    complete_source_page_controls(admit,original,rejects)
    control_sections["complete_source_pagination"]=len(negative)-mark
    need(control_sections["complete_source_pagination"]==82,"all exact seven-page offset/EOF/identity controls")
    mark=len(negative)
    need(gate.command(wire,expected[0],1,2,3)==(161,1,1,1,2,3,0,0),"actual frozen triple specification positive control")
    for label,mutate in (("extra-field",lambda x:x.__setitem__("keepdim",False)),
                         ("operation",lambda x:x.__setitem__("operation","prod")),
                         ("third-binding",lambda x:x["bindings"].pop("source"))):
        bad=copy.deepcopy(expected[0]);mutate(bad)
        rejects("command-"+label,lambda bad=bad:gate.command(wire,bad,1,2,3))
    for field in sorted(expected[0]):
        bad=copy.deepcopy(expected[0]);del bad[field]
        rejects("command-missing-"+field,lambda bad=bad:gate.command(wire,bad,1,2,3))
    control_sections["command_specification"]=len(negative)-mark
    need(control_sections["command_specification"]==12,"nine missing fields plus three altered triple specification controls")
    mark=len(negative)
    for category,row in sorted(exceptions.items()):
        status=7 if category=="mask_dtype"else 2
        need(gate.reference_refusal_status(row)==admit.reference_exception(row)==status,
             "actual original exception positive control")
        for field,value in (("status","SUCCESS"),("stage","construction"),("error_type","IndexError"),("message",None),("operation","prod")):
            bad=copy.deepcopy(row)
            if field=="operation":bad["spec"][field]=value
            else:bad[field]=value
            rejects("exception-%s-%s"%(category,field),lambda bad=bad:gate.reference_refusal_status(bad))
        bad=copy.deepcopy(row)
        if category=="mask_dtype":bad["spec"]["mask"]["dtype"]=1
        elif category=="source_dtype":bad["spec"]["source"]["dtype"]=bad["spec"]["self"]["dtype"]
        elif category=="broadcast":bad["spec"]["mask"]["shape"]=copy.deepcopy(bad["spec"]["self"]["shape"])
        elif category=="source_short":bad["message"]+=" changed"
        else:bad["spec"]["category"]="unobserved"
        rejects("exception-%s-specific-original-predicate"%category,lambda bad=bad:gate.reference_refusal_status(bad))
    control_sections["exception_mapping"]=len(negative)-mark
    need(control_sections["exception_mapping"]==30,"six altered exception controls for each of five actual rejection classes")
    mark=len(negative)
    complete_reference_lifetime_controls(admit,first_success,first_by_binding,rejects)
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
    need(len(negative)==585,"all original585 complete observer source refusals retained before proxy additions")
    proxy_controls=admit.module(HERE/"mutation_proxy_controls.py","masked161_proxy_source_controls",
        c["local_inputs"]["mutation_proxy_controls.py"]["sha256"],ledger)
    mark=len(negative)
    proxy_control_report=proxy_controls.run(gate,wire,proxy_positive_outputs,proxy_case_plan,rejects)
    control_sections["legal_mutation_proxy"]=len(negative)-mark
    need(control_sections["legal_mutation_proxy"]==115 and len(negative)==c["source_negative_controls"]==700
         and sum(control_sections.values())==len(negative)and len(set(negative))==len(negative),
         "all original585 and new115 complete proxy controls counted independently")
    dump(a.output/"mutation-proxy-source-controls.json",proxy_control_report)
    dump(a.output/"mutation-proxy-case-plan.json",dict(schema="heptatorch.masked161.proxy-case-plan.v1",
         reference_sha256=admit.OBS_SHA,source_sha256=admit.SOURCE,
         rows=proxy_case_plan,row_fields=["case_index","original_output_rank","numel","dtype_code"],
         complete_successes=30464,proxy_shape="one dimension equal to numel",proxy_stride=1,proxy_offset=0,
         legal_dimension_maximum=262144,fixed_matrix_dimension_upper_bound=258,
         native_executed=False,reference_modified=False))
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
         and final["post_release_refusals"]==3 and len(final["protocol_plan"])==82
         and pt["protocol_refusals"]==len(symbolic.rows)==85 and pt["late_failure_transactions"]==8
         and len({x["label"]for x in symbolic.rows})==85
         and sum(row["late"]for row in final["protocol_plan"])==8,
         "complete85 declared protocol requests including eight late failures; no native result")
    need([{key:row[key]for key in("label","status","late","request_sha256")}for row in final["protocol_plan"]]
         ==[dict(label=row["label"],status=row["expected_status"],
             late=row["label"].startswith("late-"),request_sha256=row["request_sha256"])for row in symbolic.rows[:82]],
         "every separately constructed protocol request matches the original plan in exact order")
    dump(a.output/"observer-metadata-positive-controls.json",metadata_positives)
    dump(a.output/"protocol-request-plan.json",dict(symbolic_handles=True,native_executed=False,
         Owner_outcomes_observed=False,rows=symbolic.rows,late_transactions=pt["late_failure_transactions"]))
    admit.finish_inputs(ledger)
    dump(a.output/"batch-plan.json",plan);dump(a.output/"source-proof.json",profile)
    dump(a.output/"reference-binding.json",ref);dump(a.output/"input-census.json",ledger)
    report=dict(schema="heptatorch.masked-scatter1475.qualification-source-controls.v2",
      status="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      native_executed=False,Torch_executed=False,interpreter_used=False,counts=counts,
      negative_count=len(negative),negative_controls=negative,original_Run_complete_unchanged=False,original_Run_complete_inverse=True,
      complete_six_dtype_and_Version_metadata_body_inverse=True,masked160_Run_complete_unchanged=True,
      actual_reference_snapshot_count=1114288,planned_native_snapshot_comparisons=1382024,
      preserved_original_native_snapshot_comparisons=1260168,additional_proxy_snapshot_comparisons=121856,
      proxy_source_controls=proxy_control_report,proxy_plan_cases=len(proxy_case_plan),
      planned_native_snapshots_are_actual_results=False,
      inherited_generic_refusal_controls=59,additional_masked_scatter_refusal_controls=526,
      additional_mutation_proxy_refusal_controls=115,
      control_sections=control_sections,six_dtype_metadata_positive_controls=len(metadata_positives),
      reference_exception_counts=exception_counts,reference_status_counts=refusal_status_counts,
      exception_status_map={"mask_dtype":7,"broadcast":2,"source_short":2,"source_dtype":2,"canonical_stride_overflow":2},
      planned_protocol_refusals=85,planned_late_transactions=8,late_failures_included_in_protocol_total=True,
      protocol_plan_is_not_native_or_Owner_evidence=True,
      original_build_admission_complete_inverse=True,reference_complete_sources_unchanged=True,
      batch_plan_sha256=admit.file_digest(a.output/"batch-plan.json")["sha256"],
      all_inputs_unchanged=True,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
