#!/usr/bin/env python3
"""Admit the new complete shape reader without executing native code or Torch."""
from pathlib import Path
import ast,hashlib,json,stat,sys,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs"
N=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shape_native_v1"
O=B/"broadcast-shape-native-v1/strict-reader-source-validation-v1"
BUNDLE=C/"broadcast-shape-strict-reader-source-bundle-v1.json"
BUNDLE_SHA="d652581a1a52ab32581a9b764958e79d35afe0b3b6417347ee00f2e871669ac6"
RETIRE=C/"broadcast-shape-c72d-retired-unobserved-authority-v1.json"
RETIRE_SHA="4e2c577c8210a1cc9b39d6aa1f6a64b5a5d27fcd9800c6a81fd547423fa3841b"
WATCH={}
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,digest=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular single-link source")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k)for k in
         ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")),"stable complete source")
    need(len(raw)==before.st_size and(digest is None or sha(raw)==digest),"complete source bytes and digest")
    current=(sha(raw),len(raw),stat.S_IMODE(before.st_mode))
    need(str(path)not in WATCH or WATCH[str(path)]==current,"unchanged source")
    WATCH[str(path)]=current;return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as stream:stream.write(raw)
    path.chmod(0o600);need(path.read_bytes()==raw,"complete source write")
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"fixed isolated source admission")
    self_raw=read(Path(__file__))
    need(not O.exists()and N.is_dir()and not(N/"replay_fixed_v1.py").exists(),
         "fresh source-only admission and reader target")
    O.mkdir(parents=True)
    report=dict(status="STARTED_SOURCE_ONLY",native_executed=False,Torch_executed=False,
                full_native_pure_qualification_executed=False,original_native_qualification_claimed=False)
    try:
        bundle=json.loads(read(BUNDLE,BUNDLE_SHA))
        need(bundle["directory"]==str(N)and bundle["name"]=="replay_fixed_v1.py","exact new reader target")
        source=bundle["text"].encode()
        need(len(source)==bundle["bytes"]and sha(source)==bundle["sha256"]
             and sha(source)=="e3b96ef06b1a7eb81885489b00871a2de76d7c31dcc95c1ded33e4e57fbf4679",
             "complete independent reader source")
        tree=ast.parse(source.decode(),filename=str(N/bundle["name"]))
        for node in ast.walk(tree):
            if isinstance(node,(ast.Import,ast.ImportFrom)):
                names=[alias.name for alias in node.names]if isinstance(node,ast.Import)else[node.module]
                need(all(name not in("subprocess","torch","ctypes")for name in names),
                     "reader must not import native execution or Torch")
        existing=sorted(str(path.relative_to(N))for path in N.rglob("*")if path.is_file())
        need(existing==sorted(bundle["original_source_files"])and len(existing)==12,
             "all12 previous source files and no hidden additional source")
        for name,pin in bundle["original_source_files"].items():
            need(len(read(N/name,pin["sha256"]))==pin["bytes"],"all complete frozen original sources")
        retirement=json.loads(read(RETIRE,RETIRE_SHA))
        raw_retirement=retirement["same_identity_retirement_reconciliation_raw"]
        receipt=raw_retirement.get("structuredContent")or json.loads(
            next(row["text"]for row in raw_retirement["content"]if row["type"]=="text"))
        need(receipt["job_id"]=="1a268b0535e-10ced-c72d"and receipt["state"]=="retired_unobserved"
             and receipt["future_original_launch_fenced"]is True
             and receipt["historical_execution_outcome"]=="unknown"
             and receipt["current_process_quiescence_verified"]is False
             and receipt["original_request_must_not_be_replayed"]is True,
             "preserve every explicit unknown original-job boundary")
        reader=types.ModuleType("source_only_strict_shape_reader")
        reader.__file__=str(N/bundle["name"]);sys.modules[reader.__name__]=reader
        exec(compile(source,reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
        need(reader.SOURCE_PINS==bundle["original_source_files"],"all12 exact reader source pins")
        jobs,protocol=reader.load_jobs(B/"broadcast-shape-native-v1/source-cases-preparation-v2")
        refused=reader.self_test(jobs,protocol)
        need(len(jobs)==119243 and len(refused)==25,"complete source domain and observer controls")
        producer=types.ModuleType("source_only_frozen_shape_producer")
        producer.__file__=str(N/"qualify.py");sys.modules[producer.__name__]=producer
        producer_raw=read(N/"qualify.py",bundle["original_source_files"]["qualify.py"]["sha256"])
        exec(compile(producer_raw,producer.__file__,"exec",dont_inherit=True,optimize=0),producer.__dict__)
        result_hash=hashlib.sha256();result_bytes=0;records=0
        for label,body,original in jobs:
            response,line=reader.expected_record((label,body,original),protocol)
            status,shape,_=protocol.expected(body)
            original_record=producer.result_record(label,body,response,status,shape,original)
            original_line=(json.dumps(original_record,sort_keys=True,separators=(",",":"))+"\n").encode()
            need(original_line==line,"every complete producer result schema independently reproduced")
            result_hash.update(line);result_bytes+=len(line);records+=1
        need(records==119243,"all119243 original result-construction paths")
        negative=dict(job_id=reader.ORIGINAL_JOB,launch_request=retirement["original_launch_arguments"],
                      status_raw=raw_retirement,output_raw={})
        try:
            reader.actual_authority(js(negative),{},reader.ORIGINAL_JOB,reader.ORIGINAL_KEY)
        except ValueError as error:
            need(str(error)=="real successful durable native terminal required",
                 "retirement denied specifically as non-successful actual terminal")
        else:raise ValueError("retirement incorrectly admitted as native success")
        reader.recheck_inputs()
        for path,wanted in list(WATCH.items()):
            read(path);need(WATCH[path]==wanted,"all controller inputs unchanged")
        need(existing==sorted(str(path.relative_to(N))for path in N.rglob("*")if path.is_file()),
             "original12-file source census unchanged before installation")
        write(N/bundle["name"],source)
        need(sorted(str(path.relative_to(N))for path in N.rglob("*")if path.is_file())
             ==sorted(existing+[bundle["name"]]),"only the intended new reader source installed")
        report.update(status="PASS_ALL119243_RESULT_SCHEMAS_AND25_DAMAGED_READER_CONTROLS_SOURCE_ONLY",
                      source_sha256=sha(source),source_bytes=len(source),source_bundle_sha256=BUNDLE_SHA,
                      original_cases=119182,protocol_controls=61,complete_record_schemas=records,
                      predicted_result_bytes=result_bytes,predicted_result_sha256=result_hash.hexdigest(),
                      native_result_rows_observed=0,observer_refusals=refused,
                      actual_retired_unknown_receipt_denied_as_success=True,
                      original_native_job_state="retired_unobserved",
                      historical_execution_outcome="unknown",current_process_quiescence_verified=False,
                      original_request_replayed=False,all_original_sources_and_case_inputs_unchanged=True,
                      original_source_files=12,Tensor_ABI_qualified=False,full_pytorch_rewrite_complete=False)
        write(O/"input-inventory.json",js(dict(controller=WATCH,reader=reader.WATCH)))
        write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
    except Exception as error:
        report.update(status="FAIL_SOURCE_ONLY",error_type=type(error).__name__,error=str(error))
        write(O/"failure-report.json",js(report));raise
if __name__=="__main__":main()
