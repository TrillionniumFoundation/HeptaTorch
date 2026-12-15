#!/usr/bin/env python3
"""Read-only recovery of all original33 actual Sum sessions after an identity-adapter failure."""
import argparse
import ast
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import textwrap
import traceback
import types

HERE=Path(__file__).resolve().parent
FILES=("README.md","recover.py","source-inputs.json")
PROOFS={}
A=P=F=R=None
ROOT=None

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,pin=None):
    path=Path(path);need(path.is_file() and not path.is_symlink(),"regular whole source")
    before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
    need(fields(before)==fields(after) and (pin is None or sha(raw)==pin),"stable pinned whole source:"+str(path))
    return raw

def load(path,name,raw=None):
    path=Path(path);raw=read(path) if raw is None else raw
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m

def dump(path,value):
    with Path(path).open("x") as f:
        json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")

def inventory():
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(FILES),"complete recovery source census")
    return {n:dict(bytes=len(raw),sha256=sha(raw)) for n in FILES for raw in (read(HERE/n),)}

def configure(repository):
    global A,P,F,R,ROOT
    ROOT=Path(repository).resolve(strict=True)
    fixed=json.loads(read(HERE/"source-inputs.json"))
    p=ROOT/"tests/common2019_sum_f32_v1/adapter.py"
    A=load(p,"sum33_frozen_v3_adapter",read(p,fixed["sum_producer_files"]["adapter.py"]["sha256"]))
    need(A.inventory()==fixed["sum_producer_files"],"all seven original v3 producer files unchanged")
    P=A.load(A.HERE/"profile.py","sum33_frozen_v3_current_profile")
    old=sys.modules.get("adapter");sys.modules["adapter"]=A
    try:R=load(A.HERE/"read_record.py","sum33_frozen_v3_record_reader")
    finally:
        if old is None:sys.modules.pop("adapter",None)
        else:sys.modules["adapter"]=old
    F,_,_,proof=A.load_fusion()
    PROOFS["frozen_v3_original_adaptation"]=proof
    return fixed

def current_historical_profile(inputs):
    path=ROOT/"tests/current_runtime_historical/profile.py"
    old=inputs.bind(path,"8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e")
    before=b"ROOT/'tools/current_runtime/qualification.py'"
    after=b"ROOT/'tests/common2019_sum_f32_v1/profile.py'"
    need(old.count(before)==1 and after not in old,"one explicit historical build-profile dependency")
    new=old.replace(before,after,1)
    need(new.count(after)==1 and new.replace(after,before,1)==old,"entire historical profile inverse")
    left,right=ast.parse(old),ast.parse(new);need(len(left.body)==len(right.body),"whole original profile AST")
    changed=[]
    for a,b in zip(left.body,right.body):
        if ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False):continue
        need(isinstance(a,ast.Assign) and isinstance(b,ast.Assign)
             and isinstance(a.targets[0],ast.Name) and a.targets[0].id=="_profile_spec"
             and [ast.dump(t) for t in a.targets]==[ast.dump(t) for t in b.targets],"only fixed build-profile import assignment")
        changed.append("_profile_spec")
    need(changed==["_profile_spec"],"one actual profile dependency change")
    inputs.bind(ROOT/"tests/common2019_sum_f32_v1/profile.py",
                "566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640")
    m=load(path,"sum33_recovery_explicit_current_history_profile",new)
    need((m.SOURCE,m.IMAGE,m.FUNCTIONS)==(P.SOURCE,P.IMAGE,2019),"actual current source/image/count in historical reader")
    PROOFS["historical_profile"]=dict(original_sha256=sha(old),derived_sha256=sha(new),
        original_bytes=len(old),derived_bytes=len(new),whole_inverse_exact=True,
        changed_AST=["assignment:_profile_spec"],all_original_functions_identical=True,
        before=before.decode(),after=after.decode())
    return m

def current_history(inputs):
    profile=current_historical_profile(inputs)
    path=ROOT/"tests/current_runtime_historical/run.py"
    raw=inputs.bind(path,"36c1309130b4cd0b4529880d68ffc21cbdab6ff27a739edc040169337c41406d")
    previous=sys.modules.get("profile");sys.modules["profile"]=profile
    try:result=load(path,"sum33_recovery_unchanged_historical_reader",raw)
    finally:
        if previous is None:sys.modules.pop("profile",None)
        else:sys.modules["profile"]=previous
    need(result.IMAGE==P.IMAGE and result.SOURCE==P.SOURCE,"unchanged original raw/EOF reader uses actual subject")
    return result

def current_qualifier(inputs):
    module,proof=A.load_qualifier()
    raw=inputs.bind(ROOT/"tests/current_runtime_admission.py",A.QUALIFIER_SHA)
    tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="historical_reader")
    old=(ast.get_source_segment(raw.decode(),node)+"\n").encode()
    new,change=A.derive(old,[("explicit actual profile for unchanged original historical raw predicates",
        "profile = load('current_runtime_historical_profile', directory / 'profile.py')",
        "profile = current_historical_profile(inputs)")],{"historical_reader"})
    module.current_historical_profile=current_historical_profile
    exec(compile(new,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    proof=dict(proof,historical_reader_actual_identity=change)
    PROOFS["independent_original_qualifier"]=proof
    return module,proof

def rebuild_original_fusion(custody,record,qualified_path):
    directory=record/"fusion"
    failed_outer=json.loads(custody.bind(record/"report.json"))
    failed=json.loads(custody.bind(directory/"report.json"))
    need(failed_outer["status"]=="FAIL" and failed_outer["error"]["message"]=="original complete fusion coordinator exit"
         and failed["status"]=="FAIL" and failed["error"]["type"]=="AssertionError"
         and failed["error"]["message"]=="actual current image/clean exit/double EOF",
         "preserve exact first failed outer identity admission")
    arguments=json.loads(custody.bind(record/"arguments.json"))["arguments"]
    args=types.SimpleNamespace(**arguments)
    for n in ("repository","binary","source","build_report","reference","reader_directory","output"):
        setattr(args,n,Path(getattr(args,n)))
    need(args.repository==ROOT and args.output==record and args.prepare_only is False,
         "exact original complete actual native request")
    args.output=directory
    receipt=json.loads(custody.bind(directory/"runner.json"))
    q,_=current_qualifier(custody);q.complete_runner(receipt,expected_exit=1)
    raw=custody.bind(ROOT/"tests/sum_f32_review/fusion.py",A.FUSION_SHA)
    tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
    branch=next(n for n in ast.walk(main) if isinstance(n,ast.If)
        and isinstance(n.test,ast.Attribute) and isinstance(n.test.value,ast.Name)
        and n.test.value.id=="args" and n.test.attr=="prepare_only")
    statements=branch.orelse
    need(statements and isinstance(statements[0],ast.Assign),"whole original post-native classification branch")
    lines=raw.decode().splitlines(True)
    old=textwrap.dedent("".join(lines[statements[0].lineno-1:statements[-1].end_lineno]))
    before="history = load(ROOT / 'tests/current_runtime_historical/run.py', 'fusion_historical_validator')"
    after="history = current_history(custody)"
    need(old.count(before)==1 and after not in old,"single recovery reader dependency")
    new=old.replace(before,after,1)
    need(new.replace(after,before,1)==old,"whole original post-native branch inverse")
    function="def recovered_branch(args,receipt,report,original,original_raw,path,custody):\n"+textwrap.indent(new,"    ")+"    return report\n"
    revised=ast.parse(function).body[0].body[:-1]
    need(len(revised)==len(statements),"all original classification statements")
    for i,(a,b) in enumerate(zip(statements,revised)):
        if i==0:continue
        need(ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False),
             "every original post-native comparison statement retained")
    namespace=dict(F.__dict__,current_history=current_history)
    exec(compile(function,str(ROOT/"tests/sum_f32_review/fusion.py")+"#pure-classification","exec",
                 dont_inherit=True,optimize=0),namespace)
    path=directory/"original/report.json";original_raw=custody.bind(path);original=json.loads(original_raw)
    report=dict(schema="heptatorch.current-fusion.f32.v1",status="RUNNING",error=None,
                native_executed=False,Torch_executed=False,full_project_status="HOLD",schema_closure=False,
                original_runner=receipt)
    rebuilt=namespace["recovered_branch"](args,receipt,report,original,original_raw,path,custody)
    need(rebuilt["status"]=="PASS" and rebuilt["children"]==33 and rebuilt["passed"]==17,
         "all original post-native assertions passed with actual image identity")
    for native_report in (original,json.loads(custody.bind(directory/"extension/report.json"))):
        for path,pin in native_report["inputs"].items():
            raw=custody.bind(Path(path),pin["sha256"])
            need(len(raw)==pin["bytes"],"entire original producer input retained")
            if "mode" in pin:need(Path(path).stat().st_mode&511==pin["mode"],"original input mode retained")
    dump(qualified_path,rebuilt)
    PROOFS["original_fusion_post_native_branch"]=dict(
        whole_original_file_sha256=A.FUSION_SHA,original_branch_sha256=sha(old.encode()),
        derived_branch_sha256=sha(new.encode()),whole_inverse_exact=True,
        original_statement_count=len(statements),all_original_numeric_Owner_EOF_predicates_retained=True,
        before=before,after=after,native_executed_by_recovery=False)
    return rebuilt

def repeat_original_reader(custody,record,qualified_path):
    path=A.HERE/"read_record.py";raw=custody.bind(path,
        "692e6251bf59ac328ffd57de426515bb1efca420574d8de99b33eaecb11a0940")
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=="qualify_fusion")
    selected=(ast.get_source_segment(raw.decode(),node)+"\n").encode()
    derived,proof=A.derive(selected,[
        ("explicit separately recovered report argument","def qualify_fusion(record, custody):",
         "def qualify_fusion(record, custody, recovered_report):"),
        ("new report remains separate from failed producer","report = json.loads(custody.bind(directory / \"report.json\"))",
         "report = json.loads(custody.bind(recovered_report))"),
        ("original qualifier with explicit historical identity","original, original_proof = A.load_qualifier()",
         "original, original_proof = current_qualifier(custody)")],{"qualify_fusion"})
    namespace=dict(R.__dict__,current_qualifier=current_qualifier)
    exec(compile(derived,str(path)+"#pure-recovery","exec",dont_inherit=True,optimize=0),namespace)
    result=namespace["qualify_fusion"](record,custody,qualified_path)
    PROOFS["frozen_v3_raw_Owner_reader"]=proof
    return result

def bind_native_authority(directory,custody,record):
    directory=Path(directory).resolve(strict=True)
    request=json.loads(custody.bind(directory/"request.json"))
    authority=json.loads(custody.bind(directory/"terminal.json"))
    stream=json.loads(custody.bind(directory/"stream-envelope.json"))
    need(authority["job_id"]=="1a27981cf09-10ced-1d46d" and authority["state"]=="failed"
         and authority["exit_code"]==1 and authority["output_complete"] is True
         and authority["output_durable"] is True and authority["timed_out"] is False
         and authority["log_truncated"]=={"stdout":False,"stderr":False},
         "the exact failed outer authority is retained, not relabelled")
    need(request["args"][-2:]==["--output",str(record)]
         and request["idempotency_key"]=="heptatorch-1b03-sumf32-common2019-corrected-v3-actual-v1",
         "original actual request and output binding")
    for name in ("stdout","stderr"):
        raw=custody.bind(directory/(name+".bin"));row=stream[name]
        need(raw==bytes.fromhex(row["bytes_hex"]) and len(raw)==row["size"]==row["next_offset"]
             and row["offset"]==0 and row["eof"] is True
             and authority["log_bytes"][name]==dict(seen=len(raw),stored=len(raw)),
             "full actual authoritative worker stream")
    need((directory/"stderr.bin").read_bytes()==b"","original outer stderr was actually empty")
    return dict(job_id=authority["job_id"],state=authority["state"],exit_code=1,
                original_status_preserved=True,complete_authority_and_streams_rechecked=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--record",type=Path)
    parser.add_argument("--authority-directory",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check-source",action="store_true")
    args=parser.parse_args()
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled read-only recovery")
    fixed=configure(args.repository);custody=R.inputs();producer=inventory()
    if args.check_source:
        current_history(custody);current_qualifier(custody)
        print(json.dumps(dict(status="PASS_RECOVERY_SOURCE_ADAPTATION_ONLY",native_executed=False,
            Torch_executed=False,producer=producer,source_adaptation=PROOFS),sort_keys=True))
        return 0
    need(args.record is not None and args.authority_directory is not None and args.output is not None,
         "complete explicit recovery inputs")
    record=args.record.resolve(strict=True);args.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.common2019.sum33.read-only-recovery.v1",status="FAIL",
        native_executed=False,Torch_executed=False,original_failed_reports_modified=False,
        source_sha256=P.SOURCE,native_sha256=P.IMAGE,producer_files=producer)
    code=1
    try:
        authority=bind_native_authority(args.authority_directory,custody,record)
        request=json.loads(custody.bind(record/"arguments.json"))
        need(request["producer_files"]==fixed["sum_producer_files"],"original immutable producer census")
        parameters=request["arguments"];build=Path(parameters["build_report"]).parent
        need(parameters["expected_source_sha256"]==P.SOURCE
             and parameters["expected_native_sha256"]==P.IMAGE
             and parameters["expected_reference_sha256"]=="c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0",
             "original actual source/ELF and complete fixed reference")
        _,before=P.complete_binding(build,custody.bind,parameters["expected_build_sha256"])
        dump(args.output/"build-before.json",before)
        failed_files={str(p):dict(bytes=len(raw),sha256=sha(raw)) for p in
            (record/"report.json",record/"fusion/report.json") for raw in (custody.bind(p),)}
        qualified=args.output/"qualified-fusion-report.json"
        rebuilt=rebuild_original_fusion(custody,record,qualified)
        qualification=repeat_original_reader(custody,record,qualified)
        dump(args.output/"qualification.json",qualification)
        _,after=P.complete_binding(build,custody.bind,parameters["expected_build_sha256"])
        dump(args.output/"build-after.json",after)
        need(before==after,"all117 artifacts and whole parent/child proof before/after")
        need(A.inventory()==fixed["sum_producer_files"] and inventory()==producer and custody.unchanged(),
             "all original source/private references/complete raw and new recovery source unchanged")
        for p,pin in failed_files.items():need(sha(read(p))==pin["sha256"],"original failed report bytes retained")
        result.update(status="PASS_RECOVERED_COMMON2019_ORIGINAL_SUM17_AND_BOOL2",
            counts=qualification["counts"],original_native_authority=authority,
            original_record=str(record),original_failed_reports=failed_files,
            underlying_actual_native_sessions_qualified=True,
            original_dtype_failure_indices=[5,6],new_observed_Bool_cases=2,
            original_refusal_assertions_unchanged=True,source_adaptation=PROOFS,
            full_original_raw_qualification=qualification,
            build_before=before,build_after=after,all_inputs_unchanged=True,inputs=custody.rows,
            historical_observed_reference_used=True,fresh_Torch_reference_claimed=False,
            full_project_status="HOLD",schema_closure=False)
        code=0
    except BaseException as failure:
        result.update(status="FAIL",error=dict(type=type(failure).__name__,message=str(failure),
            traceback=traceback.format_exc()),source_adaptation=PROOFS,inputs=custody.rows)
    dump(args.output/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","counts","native_executed","error")}))
    return code

if __name__=="__main__":raise SystemExit(main())
