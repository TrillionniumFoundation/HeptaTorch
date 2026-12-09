#!/usr/bin/env python3
"""Run every original9672 LeakyReLU case and control on the sealed layout successor.

The immutable original qualifier executes without numerical/assertion edits.
Only its wire Session factory is wrapped to archive complete request, response
and owner bytes. The actual original927 refusal predecessor is mandatory.
"""
import argparse
import ast
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RUNTIME=HERE.parent
ORIGINAL=RUNTIME/"parameterized_leaky_relu_f32"
QUALIFIER="ffc9d34fe4c5027627905a45f822af0ce82ccd3100fed0d88b669cdeeb2a57ad"
LAYOUT="fba48be6b5e8e2570eacf7835f3329bdd7a90938cd6b39a0b91bafcf2603df21"
COMMON="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
PREDECESSOR="e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name,digest):
    raw=path.read_bytes();assert sha(raw)==digest
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def run(args):
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert Path.cwd().resolve()==ROOT
    args.output.mkdir(parents=True,exist_ok=False)
    sys.pycache_prefix=str(args.output/"NO_BYTECODE_CACHE")
    layout=load(HERE/"qualify_layout.py","leaky_original9672_layout_source_helpers",LAYOUT)
    q=layout.load(RUNTIME/"parameterized_elu_layout_f32/qualify.py","leaky_original9672_custody",layout.HELPERS)
    p=layout.load(HERE/"project.py","leaky_original9672_project",layout.PROJECT)
    common=load(RUNTIME/"unified_cpu/qualify.py","leaky_original9672_generic_build",COMMON)
    frozen=load(ORIGINAL/"qualify.py","leaky_original9672_unchanged_numeric",QUALIFIER)
    frozen_raw=(ORIGINAL/"qualify.py").read_bytes()
    frozen_ast=ast.parse(frozen_raw)
    assert not any(isinstance(n,ast.Attribute) and n.attr=="events" for n in ast.walk(frozen_ast))
    original_qualify_ast=ast.dump(next(n for n in frozen_ast.body if isinstance(n,ast.FunctionDef) and n.name=="qualify"),
                                 include_attributes=False)
    locked=json.loads((HERE/"original9672-observer-contract.json").read_bytes())
    for relative,digest in locked["repository_inputs"].items():assert sha((ROOT/relative).read_bytes())==digest
    predecessor,physical=common.admit_build(ROOT,args.predecessor_build)
    assert predecessor["source_sha256"]==PREDECESSOR and predecessor["functions"]==927
    original994=args.original_source.read_bytes()
    def source_admission(original,actual):
        proof=layout.source_admission(q,p,original,actual)
        inputs=dict(proof["source_inputs"])
        for path,raw in physical.items():
            assert p.read(path,sha(raw))==raw;inputs[str(path.resolve())]=sha(raw)
        for path in (Path(__file__).resolve(),HERE/"original9672-observer-contract.json",
                     ORIGINAL/"qualify.py",ORIGINAL/"probe_slope.py",args.fixed858_source,
                     args.install_report):
            raw=p.read(path.resolve());inputs[str(path.resolve())]=sha(raw)
        for relative,digest in locked["repository_inputs"].items():
            path=(ROOT/relative).resolve();p.read(path,digest);inputs[str(path)]=digest
        return dict(proof,source_inputs=inputs,original_qualifier_sha256=QUALIFIER,
                    mandatory_original927_source_sha256=PREDECESSOR,
                    original_9672_numeric_qualify_AST_sha256=sha(original_qualify_ast.encode()))
    state=q.admit(args,args.output,source_admission)
    physical.clear();gc.collect()
    torch=q.start_oracle(state,args.output)
    owners=state["q"].Owners(args.output)
    sessions=[]
    original_load=frozen.load
    layout_path=RUNTIME/"opt_in_round_strided/qualify.py"
    protocol_path=ROOT/"tests/integer_tensor_review/wire/protocol.py"
    def captured_load(path,name):
        module=original_load(path,name)
        if Path(path).resolve()==layout_path:
            dependency_loader=module.dependencies
            def dependencies(repository):
                modules=dependency_loader(repository)
                prod=modules["prod"];producer_load=prod.load
                def load_wire(path,*positional,**keywords):
                    wire=producer_load(path,*positional,**keywords)
                    if Path(path).resolve()==protocol_path:
                        Capture=state["q"].capture_session_class(wire)
                        class Captured(Capture):
                            def __init__(self,executable,directory):
                                super().__init__(executable,directory,owners)
                                sessions.append(self)
                            def exchange(self,body):
                                result=super().exchange(body)
                                # The complete stream is already flushed by frozen Capture.
                                # Original numeric code never reads this observational cache.
                                if len(self.events)>=64:self.events.clear()
                                return result
                        wire.Session=Captured
                    return wire
                prod.load=load_wire
                return modules
            module.dependencies=dependencies
        return module
    frozen.load=captured_load
    actual_dir=args.output/"original9672";actual_dir.mkdir()
    original_args=argparse.Namespace(repository=ROOT,build=args.build,second_build=args.second_build,
        parent_source=args.fixed858_source,install_report=args.install_report,
        predecessor_build=args.predecessor_build,output=actual_dir)
    def original_admission(fixed,actual):
        assert sha(fixed)==p.FIXED858
        proof=source_admission(original994,actual)
        original_project=original_load(ORIGINAL/"project.py","leaky_original933_source")
        exact933=original_project.project(fixed)
        ancestry=original_project.verify(fixed,exact933)
        assert ancestry["whole_source_inverse_verified"] and ancestry["functions"]==933
        return dict(proof,complete_original933_source_proof=ancestry,
                    original_numeric_qualifier_unchanged=True,
                    inherited_9672_PASS_transferred=False)
    original_report=None;failure=None
    print(json.dumps(dict(stage="RUNNING_UNCHANGED_ORIGINAL9672",expected=frozen.EXPECTED_CASES)),flush=True)
    try:
        original_report=frozen.run(original_args,source_admission=original_admission)
        assert {k:original_report[k] for k in frozen.EXPECTED_CASES}==frozen.EXPECTED_CASES
        assert original_report["control_counts"]==frozen.EXPECTED_CONTROLS
        assert original_report["native_sha256"]==layout.NATIVE
        assert original_report["source_sha256"]==layout.SOURCE
        assert len(sessions)==10
    except BaseException:
        failure=traceback.format_exc()
    finally:
        frozen.load=original_load
    processes=[]
    for native in sessions:
        if not native.finished:
            native.finish()
        terminal=json.loads(q.read(native.directory/"native-terminal.json"))
        assert terminal["exit_code"]==0 and terminal["stdout_EOF_observed_by_frozen_finish"] and terminal["stderr_EOF_observed_by_frozen_finish"]
        row=dict(path=str(native.directory.relative_to(args.output)),frames=native.frames,pid=native.pid,
            native_sha256=native.binary_sha256,exit_code=native.exit_code,stdout_EOF=True,stderr_EOF=True)
        for key,name in (("requests","requests.frames.bin"),("responses","responses.frames.bin"),
                         ("owner_events","owner-events.jsonl"),("transport","transport.json"),
                         ("terminal","native-terminal.json")):
            row[key+"_sha256"]=sha(q.read(native.directory/name))
        processes.append(row);native.events.clear();native.rows.clear()
    q.dump(args.output/"native-processes.json",processes)
    q.dump(args.output/"owners.json",owners.records)
    custody=q.finish_oracle(state,args.output)
    assert sha((ORIGINAL/"qualify.py").read_bytes())==QUALIFIER
    if failure:
        q.dump(args.output/"failure.json",dict(status="FAIL",traceback=failure,processes=processes,
            source_sha256=layout.SOURCE,native_sha256=layout.NATIVE,**custody,
            original_numeric_qualifier_sha256=QUALIFIER,original_numeric_body_unmodified=True))
        raise AssertionError("complete original9672 gate failed; original partial rows and raw records preserved")
    assert original_report is not None
    for path,digest in original_report["input_pins"].items():
        raw=q.read(Path(path),digest)
        destination=args.output/"source-inputs"/(digest+".bin")
        if destination.exists():assert destination.read_bytes()==raw
        else:destination.write_bytes(raw)
        row=dict(bytes=len(raw),sha256=digest,snapshot="source-inputs/"+digest+".bin")
        if path in state["sources"]:assert state["sources"][path]==row
        else:state["sources"][path]=row
    q.dump(args.output/"source-input-manifest.json",state["sources"])
    report=dict(schema="heptatorch.parameterized-leaky-original9672.actual-successor.v1",
        status="PASS_ACTUAL_UNCHANGED_ORIGINAL9672",
        source_sha256=layout.SOURCE,native_sha256=layout.NATIVE,
        source_admission=state["source_admission"],source_inputs=state["sources"],
        original_report_path="original9672/report.json",
        original_report_sha256=sha(q.read(actual_dir/"report.json")),
        original_qualifier_sha256=QUALIFIER,
        original_qualify_function_AST_sha256=sha(original_qualify_ast.encode()),
        original_numeric_body_unmodified=True,original_case_counts=frozen.EXPECTED_CASES,
        original_control_counts=frozen.EXPECTED_CONTROLS,
        full_original927_predecessor_checked=True,predecessor_native_sha256=predecessor["native_sha256"],
        two_cold_builds_checked=state["two_cold_builds_checked"],processes=processes,
        frames=sum(r["frames"] for r in processes),owners=owners.records,
        original_eleven_provenance=state["provenance"],**custody,
        native_executed=True,Torch_executed=True,numerical_qualification_transferred=False,
        complete_independent_readback_executed=False,full_pytorch_rewrite_complete=False)
    report["evidence_files"]=q.evidence_manifest(args.output)
    q.dump(args.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],cases=9672,backward_cases=4730,
        frames=report["frames"],native_processes=len(processes),source_sha256=layout.SOURCE,
        native_sha256=layout.NATIVE)),flush=True)
    return report
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","original-source","fixed858-source","predecessor-build","install-report","output"):
        ap.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
    run(ap.parse_args())
if __name__=="__main__":main()
