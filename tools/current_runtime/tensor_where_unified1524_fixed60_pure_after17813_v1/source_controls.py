#!/usr/bin/env python3
"""Whole fixed60 pure source, H-authority and record-format controls; no frame replay."""
import argparse,copy,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
READER_SHA="a6b6d5830bf90ee6be1115384bedb1a2326f258331ee09287b4160a6b829a63d"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
    with Path(path).open("x")as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name,pin):
    import importlib.util
    raw=Path(path).read_bytes();need(sha(raw)==pin,"complete source module "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site no-pyc assertions-enabled source process")
    reader=load(HERE/"read_record.py","where60_pure_reader_SOURCE",READER_SHA)
    sys.addaudithook(reader.execution_guard)
    L=reader.source_lineage();c=L.verify_sources(a.expected_contract_sha256);B=L.BINDINGS
    need(str(a.output)==B["pure_source"]["output"]and not a.output.exists(),"one new SOURCE-only output")
    started=time.monotonic();a.output.mkdir(parents=True,exist_ok=False);negative=[]
    def refuse(name,call):
        try:call()
        except(AssertionError,KeyError,ValueError,TypeError,IndexError)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("missing required refusal: "+name)
    rawmap={}
    for name in B["package_files"]:
        raw,mode=L.read(HERE/name);rawmap[name]=dict(text=raw.decode("utf-8"),mode=mode)
    L.validate_source_map(c,rawmap)
    for key in sorted(c):
        bad=copy.deepcopy(c);del bad[key]
        refuse("contract-missing:"+key,lambda b=bad:L.verify_contract(b))
        bad=copy.deepcopy(c);bad[key]=None
        refuse("contract-changed:"+key,lambda b=bad:L.verify_contract(b))
    bad=copy.deepcopy(c);bad["unbound_extra"]=True
    refuse("contract-extra",lambda:L.verify_contract(bad))
    bad=copy.deepcopy(rawmap);bad["unbound-extra.py"]=dict(text="",mode=0o644)
    refuse("source-extra",lambda:L.validate_source_map(c,bad))
    for name in sorted(c["local_inputs"]):
        bad=copy.deepcopy(rawmap);del bad[name]
        refuse("source-missing:"+name,lambda b=bad:L.validate_source_map(c,b))
        bad=copy.deepcopy(rawmap);bad[name]["text"]+="\n"
        refuse("source-changed:"+name,lambda b=bad:L.validate_source_map(c,b))
        bad=copy.deepcopy(rawmap);bad[name]["mode"]^=0o100
        refuse("source-mode:"+name,lambda b=bad:L.validate_source_map(c,b))
    intent=json.loads(rawmap["reviewed-native-intent.json"]["text"]);request=intent["request"]
    L.verify_request(copy.deepcopy(request),intent)
    for key in sorted(request):
        bad=copy.deepcopy(request);del bad[key]
        refuse("request-missing:"+key,lambda b=bad:L.verify_request(b,intent))
        bad=copy.deepcopy(request);bad[key]=None
        refuse("request-changed:"+key,lambda b=bad:L.verify_request(b,intent))
    for index in range(len(request["args"])):
        bad=copy.deepcopy(request);bad["args"][index]+="-changed"
        refuse("request-argv:"+str(index),lambda b=bad:L.verify_request(b,intent))
    E=load(HERE/"evidence.py","where60_closed_evidence_SOURCE",c["local_inputs"]["evidence.py"]["sha256"])
    A=load(HERE/"authority.py","where60_original_append_only_H_SOURCE",c["local_inputs"]["authority.py"]["sha256"])
    record=Path(B["native"]["record_directory"])
    native_report=E.jsonfile(record/"report.json",B["native"]["report"]["sha256"])
    authority=json.loads(rawmap["native-original-H.json"]["text"])
    actual_verified=A.native_value(authority,native_report,B,E)
    for key in sorted(authority):
        bad=copy.deepcopy(authority);del bad[key]
        refuse("authority-missing:"+key,lambda b=bad:A.native_value(b,native_report,B,E))
    bad=copy.deepcopy(authority);bad["schema"]="unbound"
    refuse("authority-schema",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);bad["job_id"]+="-different"
    refuse("authority-job",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);bad["request"]["idempotency_key"]+="-different"
    refuse("authority-request-key",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);bad["output_pages_raw"].pop(0)
    refuse("authority-missing-page",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);bad["output_pages_raw"].append(copy.deepcopy(bad["output_pages_raw"][-1]))
    refuse("authority-extra-page",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);page=E.unpack_raw_tool(bad["output_pages_raw"][1])
    page["stdout"]["size"]=B["native"]["stdout_bytes"]+1;bad["output_pages_raw"][1]=json.dumps(page)
    refuse("authority-page-size",lambda:A.native_value(bad,native_report,B,E))
    bad=copy.deepcopy(authority);page=E.unpack_raw_tool(bad["output_pages_raw"][1])
    page["stdout"]["bytes_hex"]="00"+page["stdout"]["bytes_hex"][2:]
    bad["output_pages_raw"][1]=json.dumps(page)
    refuse("authority-hex",lambda:A.native_value(bad,native_report,B,E))
    bad_report=copy.deepcopy(native_report);bad_report["counts"]=None
    refuse("authority-report",lambda:A.native_value(authority,bad_report,B,E))
    catalog=E.jsonfile(record/"records.json",native_report["records_sha256"])
    need(set(catalog)=={"schema","files"}
         and catalog["schema"]=="heptatorch.where1524.fixed60-complete-record-census.v1"
         and len(catalog["files"])==1480,"entire original record census")
    boundary=load(HERE/"boundary.py","where60_closed_boundary_SOURCE",c["local_inputs"]["boundary.py"]["sha256"])
    names,boundary_binding=boundary.bind(record,HERE/"native-original-H.json",catalog["files"],E)
    need(len(names)==1482,"1480 native census entries plus original report/catalog")
    process_pin=catalog["files"]["native-processes.json"];E.validate_file_record(process_pin)
    process_map=E.jsonfile(record/"native-processes.json",process_pin["sha256"])
    E.compare_file_record(E.FILES[str(record/"native-processes.json")],process_pin)
    need(set(process_map)=={"schema","processes"}
         and process_map["schema"]=="heptatorch.where1524.fixed60-native-processes.v1",
         "entire original process summary population")
    rows=process_map["processes"];indices=[i for i in range(60)if i!=40]
    need(type(rows)is list and len(rows)==60
         and [r["name"]for r in rows]==["case-%04d"%i for i in indices]+["protocol-controls"]
         and [r["group_index"]for r in rows]==indices+[None],"all59 cases and one protocol process")
    replay=load(HERE/"replay.py","where60_closed_replay_format_SOURCE",c["local_inputs"]["replay.py"]["sha256"])
    class Summary:
        def __init__(self,row,projection):self.masked_group_row=row;self.projection=projection
        def check_reconstruction(self,run,final,index):return self.projection
    for row in rows:
        projected=reader.project_group_process(row,replay)
        need(reader.reconstruct_group_process(Summary(row,projected),None,None,row["group_index"])==row,
             "every complete original process row is reversibly projected; no frame replay")
    first=rows[0];projected=reader.project_group_process(first,replay)
    for key in sorted(first):
        bad=copy.deepcopy(first);del bad[key]
        refuse("process-missing:"+key,lambda b=bad:reader.project_group_process(b,replay))
        bad=copy.deepcopy(projected);pkey="geometry_index"if key=="group_index"else key
        bad[pkey]=[None]if bad[pkey]is None else None
        refuse("process-reconstructed:"+key,
               lambda b=bad:reader.reconstruct_group_process(Summary(first,b),None,None,0))
    mutations=[("extra","extra",1),("both-index-keys","geometry_index",0),
               ("bool-index","group_index",False),("negative-index","group_index",-1),
               ("constructor40","group_index",40),("index60","group_index",60),
               ("float-index","group_index",0.0),("string-index","group_index","0"),
               ("protocol-index","group_index",None)]
    for name,key,value in mutations:
        bad=copy.deepcopy(first);bad[key]=value
        refuse("process-"+name,lambda b=bad:reader.project_group_process(b,replay))
    for event,args in(("subprocess.Popen",("forbidden",)),("socket.connect",()),("ctypes.dlopen",("forbidden",)),
                     ("os.exec",("forbidden",)),("os.spawn",()),("os.posix_spawn",()),("os.fork",()),
                     ("os.forkpty",()),("os.system",("forbidden",)),("import",("torch",)),
                     ("open",("/proc/self/mem",))):
        refuse("guard:"+event,lambda e=event,z=args:sys.audit(e,*z))
    # Rebind the complete two frozen reference corpora. No new reference/native process is invoked.
    admit=load(L.PRODUCER/"admit.py","where60_unchanged_producer_SOURCE",B["producer"]["admit_sha256"])
    profile,ledger,pc=admit.admit(L.PRODUCER_SHA)
    reference,bound=admit.reference_binding(pc,ledger)
    scope_pin=catalog["files"]["fixed60-scope.json"];E.validate_file_record(scope_pin)
    scope=E.jsonfile(record/"fixed60-scope.json",scope_pin["sha256"])
    E.compare_file_record(E.FILES[str(record/"fixed60-scope.json")],scope_pin)
    L.verify_reference_bound(bound,scope)
    bad=copy.deepcopy(bound);bad["original"][0],bad["original"][1]=bad["original"][1],bad["original"][0]
    refuse("reference-order",lambda:L.verify_reference_bound(bad,scope))
    bad=copy.deepcopy(bound);bad["origins"][0]["reference_case_index"]+=1
    refuse("reference-origins",lambda:L.verify_reference_bound(bad,scope))
    bad=copy.deepcopy(bound);bad["measured_reference_counts"]=None
    refuse("reference-counts",lambda:L.verify_reference_bound(bad,scope))
    bad=copy.deepcopy(bound);bad["projected"][40]=copy.deepcopy(bad["projected"][0])
    refuse("reference-constructor",lambda:L.verify_reference_bound(bad,scope))
    bad=copy.deepcopy(bound);bad["projected"][46]["qualification_scope"]="UNSUPPORTED_PROMOTION"
    refuse("reference-promotion",lambda:L.verify_reference_bound(bad,scope))
    bad=copy.deepcopy(bound);bad["plan"]["output_elements"]+=1
    refuse("reference-plan",lambda:L.verify_reference_bound(bad,scope))
    need([x["name"]for x in negative]==B["negative_control_names"]and len(negative)==234,
         "all234 fixed whole-source, original-H, format and reference negative controls in exact order")
    admit.finish_inputs(ledger);L.verify_sources(a.expected_contract_sha256)
    dump(a.output/"complete-source-proof.json",profile)
    dump(a.output/"fixed-reference-binding.json",reference)
    dump(a.output/"fresh-source-inputs.json",ledger)
    dump(a.output/"finite-reference-scope.json",scope)
    dump(a.output/"negative-controls.json",negative)
    dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
    report=dict(schema="heptatorch.where1524.fixed60-pure-source-controls.v1",
      status="PASS_FIXED60_WHOLE_SOURCE_AUTHORITY_AND_RECORD_FORMAT_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=L.PRODUCER_SHA,
      complete_parent_files=20,complete_producer_files=267,complete_pure_source_files=43,
      all_parent_source_bodies_and_modes_preserved=True,four_complete_decoders_unchanged=True,
      whole_module_forward_and_inverse_verified=True,historical_SOURCE_controls_reexecuted=0,
      new_negative_controls=len(negative),negative_control_names=[x["name"]for x in negative],
      negative_controls=negative,positive_actual_native_authority=actual_verified,
      strict_original_record_boundary=boundary_binding,case_count=60,native_processes=60,
      numerical_cases_planned=57,broadcast_refusals_planned=2,reference_only_constructor_indices=[40],
      promotion_numerical_cases_planned=14,protocol_requests_planned=83,
      protocol_refusals_planned=82,protocol_acceptances_planned=1,late_failure_transactions_included=8,
      actual_reference_counts=bound["measured_reference_counts"],native_record_files=1480,
      declared_native_files_with_report_and_catalog=1482,
      original_process_metadata_projected=len(rows),snapshot_fields=17,
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,
      HIA_interpreter_used=False,subprocess_executed=False,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
