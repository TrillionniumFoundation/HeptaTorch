#!/usr/bin/env python3
"""Read the complete original Adjoint delivery and replay its source relations."""
import argparse,base64,copy,hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(r): return {k:r[k] for k in ("bytes","sha256")}
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
    s=p.stat()
    return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--ledger",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(120,120))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(150)
    start=time.monotonic();cpu=time.process_time()
    ledger_raw=a.ledger.read_bytes()
    need(pin(ledger_raw)=={"bytes":15711,"sha256":"c4c0121d053e15232e551d08d20fea2e72505f9428dc52e62105efa5ee232b08"},"whole frozen delivery ledger")
    ledger=json.loads(ledger_raw)
    files={};stable={}
    for r in ledger["files"]:
        path=Path(r["local_path"]);v=version(path);raw=path.read_bytes()
        need(v==version(path) and pin(raw)==ident(r),"whole unchanged delivery member "+r["name"])
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==r["git_blob"],"whole Git member "+r["name"])
        need(r["name"] not in files,"unique member")
        files[r["name"]]=raw;stable[str(path)]=(v,pin(raw))
    need(len(files)==36,"all36 complete delivered files")
    manifest=json.loads(files["transport/MANIFEST.json"])
    joined=b"";offset=0
    for i,r in enumerate(manifest["chunks"]):
        raw=files[r["name"]]
        need(r["index"]==i and r["offset"]==offset and pin(raw)==ident(r),"exact base64 chunk order")
        joined+=raw;offset+=len(raw)
    need(pin(joined)==manifest["base64"],"whole transport base64")
    packed=base64.b64decode(joined,validate=True)
    need(base64.b64encode(packed)==joined and pin(packed)==manifest["complete_original_compressed"],"exact canonical original compressed bytes")
    dec=zlib.decompressobj()
    proofraw=dec.decompress(packed,manifest["complete_original_decoded"]["bytes"]+1)
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"one bounded zlib stream")
    proofraw+=dec.flush()
    need(pin(proofraw)==manifest["complete_original_decoded"],"entire original decoded relation")
    source=json.loads(proofraw)
    whole={}
    for name in ("before","after","original_spec","prior_spec","current_spec"):
        r=source[name];raw=r["whole_utf8"].encode()
        need(set(r)=={"bytes","sha256","whole_utf8"} and pin(raw)==ident(r),"whole embedded source/spec "+name)
        whole[name]=raw
    request=json.loads(files["actual/REQUEST.json"])
    observed=json.loads(files["actual/REPORT.json"])
    originals=request["original_logical_request"]
    locations=request["local_locations"]
    need(set(originals)==set(locations) and len(originals)==8,"complete eight original inputs")
    mapping={};readbacks=[]
    for name,row in originals.items():
        wanted=row["compressed"] if "compressed" in row else row
        mapping[wanted["path"]]=(wanted,Path(locations[name]))
    def read(logical,wanted):
        need(logical in mapping and mapping[logical][0]==wanted,"closed full input mapping")
        row,path=mapping[logical];v=version(path);raw=path.read_bytes()
        need(v==version(path) and pin(raw)==ident(row),"entire original input "+logical)
        readbacks.append({"logical":logical,"identity":pin(raw),"version":v})
        return raw
    relraw=files["original/ADJOINT_CURRENT147_RELATION.py"]
    need(pin(relraw)==ident(request["relation"])==observed["original_relation"],"exact unchanged relation")
    rel=types.ModuleType("root_adjoint_complete_relation");rel.__file__="original/ADJOINT_CURRENT147_RELATION.py"
    exec(compile(relraw,rel.__file__,"exec",dont_inherit=True,optimize=0),rel.__dict__)
    context=rel.prepare(read,originals)
    need(rel.enc(context["source_relation"])==proofraw,"entire newly replayed source relation equal original32MB")
    need(context["runtime_raw"]==whole["before"] and context["semantic_raw"]==whole["after"],"whole model and semantic sources")
    for name in ("model","vm"):
        need(context[name+"_raw"]==files["original/ADJOINT_"+name.upper()+".original.py"],"unchanged original "+name)
    current=json.loads(files["actual/COMPLETE_MODEL_RESULT.json"])
    normalized,relation=rel.normalize(current,context)
    need(rel.enc(normalized)==files["actual/COMPLETE_NORMALIZED_E09_RESULT.json"],"complete normalized result")
    need(rel.enc(relation)==files["actual/COMPLETE_CURRENT_RELATION_PROOF.json"],"complete relation output")
    negative=rel.negative_controls(context,current)
    need(rel.enc(negative)==files["actual/RELATION_NEGATIVES.json"],"all17 original rejection fixtures and outcomes")
    historical=copy.deepcopy(normalized)
    changes=[]
    for k in ("runtime","spec"):
        old=context["prior_results"]["original"][k]
        changes.append(dict(path="/"+k,before=old,after=normalized[k]))
        historical[k]=copy.deepcopy(old)
    need(rel.enc(historical)==rel.enc(context["prior_results"]["original"]),"all historical complete output fields")
    history=json.loads(files["actual/COMPLETE_HISTORICAL_IDENTITY_RELATION.json"])
    need(history==dict(exact_identity_changes=changes,all_other_complete_fields_equal=True,original_historical_result=pin(rel.enc(historical))),"exact historical source identity relation")
    need(context["spec_raw"]==files["actual/CURRENT_ADJOINT_COMPOSED_SPEC.json"],"whole composed spec")
    for name,r in observed["outputs"].items():
        if name.endswith(".zlib"):
            need(pin(packed)==ident(r["compressed"]) and pin(proofraw)==ident(r["decoded"]),"original whole compressed output")
        else: need(pin(files["actual/"+name])==ident(r),"complete declared output "+name)
    need(current["total_controls"]==1115 and len(current["controls"])==1100 and len(current["failures"])==10 and len(current["mutants"])==5 and current["legacy_complete_trace_matches"]==745,"all original model populations")
    need(all(r["detected"] is True for r in current["mutants"]),"all original five mutants")
    need(observed["full_SOURCE_admission"] is None and observed["original32_admission"] is None and not observed["native_executed"],"exact component scope")
    for logical,(row,path) in mapping.items(): read(logical,row)
    for path,(v,wanted) in stable.items():
        path=Path(path);need(version(path)==v and pin(path.read_bytes())==wanted,"post-review whole delivery readback")
    report=dict(schema="heptatorch.current110.adjoint147.root-complete-replay.v1",status="PASS_COMPLETE_SOURCE_AND_ORIGINAL_RESULT_REPLAY",whole_delivery_files=36,whole_delivery_bytes=sum(len(b)for b in files.values()),decoded_source_relation=pin(proofraw),compressed_source_relation=pin(packed),complete_embedded_records={k:pin(v)for k,v in whole.items()},original_inputs=readbacks,complete_current_to_prior_to_historical_results_equal=True,complete4470_source_inverse_both_orders=True,original_controls=1115,original_legacy_traces=745,original_mutants=5,actual_replayed_relation_refusals=len(negative["controls"]),original_model_rerun=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None,cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,local_review_limits=dict(cpu_seconds=120,wall_alarm_seconds=150,address_space_bytes=2147483648))
    raw=enc(report)
    with a.output.open("xb")as f:f.write(raw)
    print(json.dumps({k:report[k]for k in("status","whole_delivery_files","whole_delivery_bytes","original_controls","actual_replayed_relation_refusals","cpu_seconds","elapsed_seconds","native_executed")},sort_keys=True))
if __name__=="__main__":main()
