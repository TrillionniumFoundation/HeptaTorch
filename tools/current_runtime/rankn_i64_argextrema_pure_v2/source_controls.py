#!/usr/bin/env python3
"""All original250 controls plus exact actual153 envelope-schema controls."""
import argparse,copy,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[3]
ORIGINAL=HERE.with_name("rankn_i64_argextrema_pure_v1")
PRODUCER=HERE.with_name("rankn_i64_argextrema_qualification_v1")
NATIVE_RECORD=BASE/"rankn-i64-argextrema1419-native-qualification-v1"
NATIVE_AUTHORITY=BASE/"rankn-i64-argextrema1419-native-authority-v1/actual-authority-raw-v1.json"
def load(path,name,pin=None):
    raw=path.read_bytes()
    if pin is not None and hashlib.sha256(raw).hexdigest()!=pin:raise AssertionError("complete control module pin")
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
L=load(HERE/"schema_lineage.py","argextrema153_schema_successor_lineage")
R=load(HERE/"read_record.py","argextrema153_schema_successor_reader")
E=load(HERE/"evidence.py","argextrema153_schema_successor_evidence")
def main(a):
    E.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
           "fixed no-product source controls")
    c=R.verify_sources(a.expected_contract_sha256)
    a.output.mkdir(parents=True,exist_ok=False)
    original_contract=json.loads((HERE/"parent-v1/source-contract.json").read_bytes())
    # Run the unchanged frozen original250 entry in its real original context.
    # Every imported source is already fixed by its original full contract.
    parent=load(ORIGINAL/"source_controls.py","argextrema153_original250_whole_controls",
                original_contract["local_inputs"]["source_controls.py"]["sha256"])
    parent.main(argparse.Namespace(expected_contract_sha256=L.PARENT_SHA,output=a.output/"parent250"))
    inherited=json.loads((a.output/"parent250/report.json").read_bytes())
    E.need(inherited["total_negative_controls"]==250 and inherited["inherited_format_negative_controls"]==191
       and inherited["source_inverse_negative_controls"]==45 and inherited["external_boundary_negative_controls"]==14
       and inherited["native_executed"]is inherited["Torch_executed"]is False,"all original250 exact controls actually executed")
    report=E.jsonfile(HERE/"fixtures/actual153-native-report.json",L.REPORT_SHA)
    original=E.jsonfile(HERE/"fixtures/actual153-native-authority.json",L.AUTHORITY_SHA)
    actual_raw=E.read(NATIVE_AUTHORITY,L.AUTHORITY_SHA)
    E.need(len(actual_raw)==40581 and actual_raw==(HERE/"fixtures/actual153-native-authority.json").read_bytes()
       and E.read(NATIVE_RECORD/"report.json",L.REPORT_SHA)==(HERE/"fixtures/actual153-native-report.json").read_bytes(),
       "actual complete40581 authority and2270 native report, unchanged")
    args=(c["native_job_id"],report,NATIVE_RECORD,PRODUCER,c["producer_contract_sha256"],c["candidate"]["native_sha256"])
    positive_actual=E.verify_finished_native_authority(NATIVE_AUTHORITY,L.AUTHORITY_SHA,*args)
    E.need(positive_actual["stdout_bytes"]==10861 and positive_actual["stderr_bytes"]==0
      and positive_actual["complete_durable_EOF"]is True,"actual complete da4a raw identity/streams/report")
    serial=0
    def check(value,expected_report=None):
        nonlocal serial
        serial+=1;p=a.output/("authority-fixture-%03d.json"%serial);raw=E.canonical(value);p.write_bytes(raw)
        argv=list(args)
        if expected_report is not None:argv[1]=expected_report
        return E.verify_finished_native_authority(p,E.sha(raw),*argv)
    old_schema=copy.deepcopy(original);old_schema["schema"]=L.SCHEMAS[0]
    positive_old=check(old_schema)
    E.need({k:v for k,v in positive_old.items()if k!="authority_sha256"}==
           {k:v for k,v in positive_actual.items()if k!="authority_sha256"},
           "original schema branch preserves all other actual predicates")
    negative=[]
    def reject(name,call):
        try:call()
        except (AssertionError,ValueError,KeyError,TypeError,OSError)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("accepted malformed exact153 envelope/source: "+name)
    def mutate(name,fn):
        value=copy.deepcopy(original);fn(value);reject(name,lambda:check(value))
    for value in("","wrong","heptatorch.argextrema153.native-actual.v2","heptatorch.original-H-authority.v2",None,False,{},[]):
        mutate("schema-"+repr(value),lambda x,value=value:x.__setitem__("schema",value))
    for name in("schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"):
        mutate("missing-"+name,lambda x,name=name:x.pop(name))
    mutate("wrong-top-job",lambda x:x.__setitem__("job_id","wrong"))
    mutate("wrong-native-timeout",lambda x:x["request"].__setitem__("timeout_seconds",7201))
    mutate("wrong-native-memory-budget",lambda x:x["request"].__setitem__("memory_max_bytes",8589934593))
    mutate("wrong-native-argv",lambda x:x["request"]["args"].__setitem__(-1,str(NATIVE_RECORD)+"-wrong"))
    mutate("missing-pages",lambda x:x.__setitem__("output_pages_raw",[]))
    mutate("duplicated-page",lambda x:x["output_pages_raw"].append(x["output_pages_raw"][0]))
    def raw_field(value,key,fn):
        raw=json.loads(value[key]);fn(raw);value[key]=json.dumps(raw,separators=(",",":"))
    mutate("wrong-launch-job",lambda x:raw_field(x,"launch_raw",lambda y:y["job"].__setitem__("id","wrong")))
    mutate("wrong-launch-argv",lambda x:raw_field(x,"launch_raw",lambda y:y["job"]["args"].__setitem__(-1,"wrong")))
    mutate("nonzero-terminal",lambda x:raw_field(x,"terminal_raw",lambda y:y.__setitem__("exit_code",1)))
    mutate("unfinished-terminal",lambda x:raw_field(x,"terminal_raw",lambda y:y.__setitem__("state","running")))
    mutate("nondurable-terminal",lambda x:raw_field(x,"terminal_raw",lambda y:y.__setitem__("output_durable",False)))
    mutate("truncated-terminal",lambda x:raw_field(x,"terminal_raw",lambda y:y["log_truncated"].__setitem__("stdout",True)))
    def page_field(value,fn):
        page=json.loads(value["output_pages_raw"][0]);fn(page);value["output_pages_raw"][0]=json.dumps(page,separators=(",",":"))
    mutate("wrong-page-job",lambda x:page_field(x,lambda y:y.__setitem__("job_id","wrong")))
    mutate("wrong-page-offset",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("offset",1)))
    mutate("wrong-page-total-size",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("size",10860)))
    mutate("wrong-page-next-offset",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("next_offset",10860)))
    mutate("wrong-page-text",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("text","wrong\n")))
    mutate("wrong-page-bytes",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("bytes_hex","00")))
    mutate("missing-final-EOF",lambda x:page_field(x,lambda y:y["stdout"].__setitem__("eof",False)))
    altered_report=copy.deepcopy(report);altered_report["counts"]["cases"]-=1
    reject("wrong-whole-native-report",lambda:check(original,altered_report))
    authority_negative_count=len(negative)
    E.need(authority_negative_count==34,"all34 new actual-envelope negative controls")
    originals={};active={}
    for name in set(original_contract["local_inputs"])|{"source-contract.json"}:
        p=HERE/"parent-v1"/name;originals[name]=dict(text=p.read_text(),mode=stat.S_IMODE(p.stat().st_mode))
        if name!="source-contract.json":
            p=HERE/name;active[name]=dict(text=p.read_text(),mode=stat.S_IMODE(p.stat().st_mode))
    derivation=json.loads((HERE/"schema-source-derivation.json").read_bytes())
    E.need(len(L.recover_complete_parent(originals,active,derivation))==37,"all original37 complete sources reconstructed")
    for name in("evidence.py","read_record.py","source_controls.py","source-contract.json"):
        changed=copy.deepcopy(originals);changed[name]["text"]+="\n"
        reject("parent37-body-"+name,lambda changed=changed:L.recover_complete_parent(changed,active,derivation))
    for name in sorted(L.CHANGED):
        changed=copy.deepcopy(active);changed[name]["text"]+="\n"
        reject("derived-body-"+name,lambda changed=changed:L.recover_complete_parent(originals,changed,derivation))
    changed=copy.deepcopy(active);changed["replay.py"]["text"]+="\n"
    reject("unchanged-replay",lambda:L.recover_complete_parent(originals,changed,derivation))
    changed=copy.deepcopy(originals);changed["evidence.py"]["mode"]^=1
    reject("parent37-mode",lambda:L.recover_complete_parent(changed,active,derivation))
    changed=copy.deepcopy(derivation);changed["changed"]["evidence.py"]["ndiff"].append("+ wrong\n")
    reject("complete-inverse-corrupt",lambda:L.recover_complete_parent(originals,active,changed))
    for key,value in(("authority_schema_compatibility",L.SCHEMAS+["unknown"]),("native_actual_authority_sha256","0"*64),
      ("native_report_sha256","0"*64),("original153_source_files",36),("original153_source_negative_controls",249),
      ("cases",85071),("native_qualification_transferred",True)):
        changed=copy.deepcopy(c);changed[key]=value
        reject("new-contract-"+key,lambda changed=changed:L.verify_contract(changed,original_contract))
    E.need(len(negative)==52,"all52 new authority and whole-source rejections")
    R.verify_sources(a.expected_contract_sha256)
    for p in HERE.rglob("*.py"):compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
    result=dict(schema="heptatorch.argextrema153.pure-schema-source-controls.v2",
      status="PASS_ACTUAL153_AUTHORITY_ENVELOPE_AND_WHOLE37_INVERSE_SOURCE_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,parent_pure_contract_sha256=L.PARENT_SHA,
      inherited_negative_controls=250,new_authority_negative_controls=34,new_source_negative_controls=18,
      total_negative_controls=302,negative_controls=negative,original_parent_files=37,
      positive_actual_authority=positive_actual,positive_old_schema_synthetic=positive_old,
      original_schema_branch_retained=True,all_other_authority_predicates_unchanged=True,
      original191_format_controls_preserved=True,original26_multipage_controls_preserved=True,
      previous_complete_source_report_sha256=E.sha((a.output/"parent250/report.json").read_bytes()),
      native_executed=False,Torch_executed=False,numerical_records_replayed=False,native_qualification_transferred=False,
      original_native_record_unchanged=True,original_dc50_failure_preserved=True)
    R.dump(a.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
