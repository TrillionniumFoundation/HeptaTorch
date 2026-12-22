#!/usr/bin/env python3
"""Real EventJournal file I/O controls; no Runtime constructor, Owner, native or Torch."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
PINS = json.loads("{\"before\":{\"path\":\"continuation/terminal_event_readback_v1/r9-producer-fix-v1/actual-r9-tensors-before.py\",\"blob_sha\":\"5d6cc8a6ac7b5b23e36173f5656c37974866fb8b\",\"bytes\":123479,\"sha256\":\"100279bf08f18ce174c55a939d890b7339199ab568a615b4f925fd9162500d51\"},\"candidate\":{\"path\":\"continuation/terminal_event_readback_v1/r9-producer-fix-v1/candidate-tensors.py\",\"blob_sha\":\"49f9113ece098da52cabaa15c5c8dd61de3b093d\",\"bytes\":123475,\"sha256\":\"09527f7bc985d8b6b9ca862d332d9bbbe98c4249f10a82845e030c474c1438b2\"},\"component\":{\"path\":\"continuation/terminal_event_readback_v1/r9-producer-fix-v1/complete-producer-component.json\",\"blob_sha\":\"d9eb9010685c15e49b88bf9a5b05fe0933db823f\",\"bytes\":268156,\"sha256\":\"0714970f4117fd55837d94a58253410342dbb558589e968d55e66dff9fe9341e\"},\"journal\":{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py\",\"blob_sha\":\"239debce87f4813ea00963361fafb10428e016dc\",\"bytes\":10229,\"sha256\":\"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d\"},\"training_worker\":{\"path\":\"tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_worker.py\",\"blob_sha\":\"4188e8b397b4cf7cd31879870049c4aa364698d1\",\"bytes\":13921,\"sha256\":\"aa5614dbcaadf4fbfcf517adf317ffd27ec9e469a41df36af51ed49f9c544bf1\"},\"view_worker\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/view_worker.py\",\"blob_sha\":\"71f6b6ef0bae1207fede09e5b822935c824162c4\",\"bytes\":23583,\"sha256\":\"4ec662e1a199f78ab72d356ca7f9a3c1ed6675c61f496d111c4d38b7d17b29f8\"},\"permute_worker\":{\"path\":\"tests/public_tensor_permute_native_v1/permute_worker.py\",\"blob_sha\":\"c14943a9ee550ee9edc3f27c08778e9020527e28\",\"bytes\":28036,\"sha256\":\"3daf5ac3efd952a81a6bd7578d6ade95c75ab9e74a1bac519471dbfab9b85cfd\"},\"original_reader\":{\"path\":\"tests/public_tensor_training_f64_mse_main3908_v1/training_readback.py\",\"blob_sha\":\"4e1d61475b5ab985d2840a793b6ba233bd69472f\",\"bytes\":47240,\"sha256\":\"177221285ce8f6588d4ad225581c821ba4e4e78c23726fedcddb8f0b5a2c1a81\"}}")
EXPECTED_CASES = ["empty-live","empty-closed","terminal-mix-live","terminal-mix-closed",
    "growing-complete-history","stale-identity-rejection","unfinished-strict-rejection",
    "finished-after-pending"]
REASON = "all actual native request/response events have complete original terminals"
STATUS = "PASS_ACTUAL_CPYTHON_EVENT_JOURNAL_SOURCE_ONLY"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def decode(raw):
    def unique(rows):
        result={}
        for key,value in rows:
            if key in result:
                raise ValueError("duplicate complete input key: "+key)
            result[key]=value
        return result
    return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite "+value)))


def whole(path,pin=None):
    path=Path(path).absolute()
    before=path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or path.resolve(strict=True)!=path:
        raise ValueError("canonical complete source file "+str(path))
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        raw=stream.read()
        closed=os.fstat(stream.fileno())
    after=path.lstat()
    observed=tuple(getattr(before,k) for k in FIELDS)
    if len(raw)!=before.st_size or not all(tuple(getattr(s,k) for k in FIELDS)==observed
            for s in (opened,closed,after)):
        raise ValueError("complete physical source changed "+str(path))
    got=identity(raw)
    if pin is not None and got!={k:pin[k] for k in ("bytes","sha256","blob_sha")}:
        raise ValueError("complete immutable body identity "+str(path))
    return raw,dict(path=str(path),identity=got,physical={k:getattr(after,k) for k in FIELDS})


def complete_error(error):
    return dict(type_module=type(error).__module__,type_name=type(error).__qualname__,
        message=str(error),repr=repr(error),notes=list(getattr(error,"__notes__",[])),
        complete_traceback=traceback.format_exc())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    out=args.output.absolute()
    if out.exists() or out.is_symlink() or not out.is_relative_to(ROOT/"build"):
        raise ValueError("fresh isolated build output required")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.public.runtime.terminal-event-readback.source-controls.v1",
        status="ENTERED",actual_CPython=True,actual_native=False,actual_Torch=False,
        Runtime_constructor_executed=False,Owner_constructed=False,numeric_qualification=False,
        full_PyTorch_qualified=False,scope="real original EventJournal filesystem I/O and extracted production producer/predicates only",
        cases=[],checks=[],complete_inputs_before={},complete_inputs_after={},
        complete_primary=None,old_loss_reproduced=0,complete_history_observations=0)
    primary=None
    journals=[]
    def need(ok,label):
        if not ok:
            raise AssertionError(label)
        report["checks"].append(dict(label=label,passed=True))
    def emit(path,value):
        raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
        with path.open("xb") as stream:
            if stream.write(raw)!=len(raw):
                raise OSError("short complete control write")
            stream.flush()
            os.fsync(stream.fileno())
        observed,fact=whole(path)
        if observed!=raw:
            raise ValueError("complete control write/readback mismatch")
        return fact
    try:
        sources={}
        for role,pin in PINS.items():
            raw,fact=whole(ROOT/pin["path"],pin)
            sources[role]=raw
            report["complete_inputs_before"][role]=fact
        comp=decode(sources["component"])
        need(comp["schema"]=="heptatorch.public.runtime.complete-terminal-event-readback-component.v1",
            "exact complete independent producer component")
        before=sources["before"].decode("utf-8","strict")
        candidate=sources["candidate"].decode("utf-8","strict")
        old='events = proof.pop("complete_request_events")'
        new='events = proof["complete_request_events"]'
        need(before.count(old)==candidate.count(new)==1 and before.replace(old,new)==candidate,
            "only the one complete original producer expression changes")
        need(candidate.replace(new,old)==before and comp["complete_before"]==before
            and comp["complete_after"]==candidate
            and comp["before"]==identity(sources["before"])
            and comp["after"]==identity(sources["candidate"]),
            "whole component bodies and literal inverse match the actual immutable files")
        report["whole_literal_inverse_verified"]=True
        journal=types.ModuleType("original_terminal_event_journal")
        journal.__file__=str(ROOT/PINS["journal"]["path"])
        exec(compile(sources["journal"],journal.__file__,"exec",dont_inherit=True,optimize=0),
             journal.__dict__)
        report["complete_original_journal_identity"]=PINS["journal"]

        def producer(raw,path):
            module=ast.parse(raw,filename=str(path))
            classes=[n for n in module.body if isinstance(n,ast.ClassDef) and n.name=="Runtime"]
            need(len(classes)==1,"one whole original Runtime class "+str(path))
            methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name=="_event_history"]
            need(len(methods)==1,"one exact whole original history method "+str(path))
            helpers=[n for n in module.body if isinstance(n,ast.FunctionDef)
                     and n.name in ("_need","_identity","_dump")]
            need([n.name for n in helpers]==["_need","_identity","_dump"],
                "only exact production need/identity/dump helpers are extracted")
            subject=ast.ClassDef(name="ProducerSubject",bases=[],keywords=[],body=methods,
                decorator_list=[],type_params=[])
            unit=ast.fix_missing_locations(ast.Module(body=helpers+[subject],type_ignores=[]))
            namespace=dict(os=os,hashlib=hashlib,json=json,Path=Path)
            exec(compile(unit,str(path),"exec",dont_inherit=True,optimize=0),namespace)
            saves=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name=="_save"]
            need(len(saves)==1,"one complete original save method")
            return namespace,ast.get_source_segment(raw,saves[0])
        old_ns,old_save=producer(before,ROOT/PINS["before"]["path"])
        new_ns,new_save=producer(candidate,ROOT/PINS["candidate"]["path"])
        need(old_save==new_save and '_dump(self._journal / "request-events-readback.json", proof)' in new_save
             and "complete_request_events=events" in new_save,
             "the entire original save/finalize body and both complete output bindings remain unchanged")
        guards={}
        for role in ("training_worker","view_worker","permute_worker"):
            tree=ast.parse(sources[role],filename=PINS[role]["path"])
            matches=[n for n in ast.walk(tree) if isinstance(n,ast.Call)
                and isinstance(n.func,ast.Attribute) and n.func.attr=="need" and len(n.args)==2
                and isinstance(n.args[1],ast.Constant) and n.args[1].value==REASON]
            need(len(matches)==1,"one unchanged complete actual consumer guard "+role)
            guards[role]=compile(ast.Expression(matches[0].args[0]),PINS[role]["path"],"eval",
                dont_inherit=True,optimize=0)
            need('fresh==saved and fresh["complete_request_events"]==native["complete_request_events"]'
                in sources[role].decode("utf-8"),"whole-object equality has not been weakened "+role)
        need('events==saved and events["complete_request_events"]==native["complete_request_events"]'
            in sources["original_reader"].decode("utf-8"),"Saved/original packet reader remains strictly unchanged")
        def subject(namespace,log):
            value=namespace["ProducerSubject"]()
            value._eventlog=log
            value._eventlog_reader=journal.read_event_log
            return value
        def new_journal(name):
            directory=out/name
            directory.mkdir()
            value=journal.EventJournal(directory/"request-events.jsonl")
            journals.append(value)
            return value
        def append(log,opcodes,status,marker):
            started=log.start(list(opcodes))
            finished=dict(ordinal=started["ordinal"],opcodes=list(started["opcodes"]),
                status=status,SOURCE_control_only=True,
                complete_control_payload=dict(marker=marker,values=[0,1,2,3]))
            if status=="NATIVE_REFUSAL":
                finished["native_status"]=2 if marker%2 else 7
            log.finish(finished)
            return finished
        def case(name):
            row=dict(name=name,status="ENTERED",complete_history_reads=[],complete_expected_errors=[])
            report["cases"].append(row)
            return row
        def histories(log,expected,row,label,require_terminal=True):
            for repeat in range(3):
                old_events,old_proof=subject(old_ns,log)._event_history(require_terminal=require_terminal)
                events,proof=subject(new_ns,log)._event_history(require_terminal=require_terminal)
                fresh=journal.read_event_log(log.path,log.snapshot()["identity"],require_terminal=require_terminal)
                need(events==old_events==expected==fresh["complete_request_events"],
                    "all complete ordered original events "+label+"/"+str(repeat))
                need(proof==fresh and proof["complete_request_events"] is events,
                    "complete production reader return retained without destructive extraction "+label+"/"+str(repeat))
                need("complete_request_events" not in old_proof
                    and old_proof=={k:v for k,v in fresh.items() if k!="complete_request_events"},
                    "actual immutable before reproduces exactly the one missing whole field")
                stem=out/row["name"]
                stem.mkdir(exist_ok=True)
                old_path=stem/(label+"-"+str(repeat)+"-before-readback.json")
                new_path=stem/(label+"-"+str(repeat)+"-candidate-readback.json")
                old_ns["_dump"](old_path,old_proof)
                new_ns["_dump"](new_path,proof)
                saved_old=decode(whole(old_path)[0])
                saved_new=decode(whole(new_path)[0])
                need(saved_old==old_proof and saved_new==proof==fresh,
                    "both complete original producer writes physically roundtrip")
                native_fixture=dict(complete_request_events=events,native_frames=fresh["started"])
                outcomes={}
                for guard_name,code in guards.items():
                    old_ok=eval(code,dict(fresh=fresh,saved=saved_old,native=native_fixture))
                    new_ok=eval(code,dict(fresh=fresh,saved=saved_new,native=native_fixture))
                    need(old_ok is False and new_ok is require_terminal,
                        "unchanged original consumer predicate "+guard_name+"/"+label+"/"+str(repeat))
                    outcomes[guard_name]=dict(before=old_ok,candidate=new_ok)
                row["complete_history_reads"].append(dict(label=label,repeat=repeat,
                    writer_closed=log.snapshot()["closed"],require_terminal=require_terminal,
                    complete_expected_history=expected.copy(),complete_original_before_return=old_proof,
                    complete_candidate_return=proof,complete_independent_fresh_return=fresh,
                    complete_before_file=whole(old_path)[1],complete_candidate_file=whole(new_path)[1],
                    actual_original_consumer_predicates=outcomes))
                report["old_loss_reproduced"]+=1
                report["complete_history_observations"]+=1
        def expected_error(row,label,call,fragment):
            try:
                call()
            except journal.JournalError as error:
                need(fragment in str(error),"original exact strict rejection "+label)
                row["complete_expected_errors"].append(dict(label=label,complete_error=complete_error(error)))
            else:
                raise AssertionError("original strict rejection did not occur: "+label)
        empty=new_journal("empty")
        row=case("empty-live");histories(empty,[],row,"live");row["status"]="PASS"
        empty.close()
        row=case("empty-closed");histories(empty,[],row,"closed");row["status"]="PASS"
        mixed=new_journal("mixed")
        statuses=["SUCCESS","NATIVE_REFUSAL","NATIVE_REFUSAL","TRANSPORT_OR_PROTOCOL_FAILURE","SUCCESS"]
        expected=[append(mixed,[116] if status=="NATIVE_REFUSAL" else [13,96],status,i)
                  for i,status in enumerate(statuses)]
        row=case("terminal-mix-live");histories(mixed,expected,row,"live");row["status"]="PASS"
        mixed.close()
        row=case("terminal-mix-closed");histories(mixed,expected,row,"closed");row["status"]="PASS"
        growing=new_journal("growing")
        expected=[]
        row=case("growing-complete-history")
        previous=None
        for block,count in enumerate((1,4,16,33)):
            for unused in range(count):
                expected.append(append(growing,[13,96,98],"SUCCESS",len(expected)))
            histories(growing,expected,row,"prefix-"+str(block))
            if block==0:
                previous=dict(growing.snapshot()["identity"])
        growing.close()
        histories(growing,expected,row,"final-closed")
        row["status"]="PASS"
        row=case("stale-identity-rejection")
        expected_error(row,"old complete prefix identity",
            lambda: journal.read_event_log(growing.path,previous,require_terminal=True),
            "complete externally expected journal identity")
        row["status"]="PASS"
        pending=new_journal("pending")
        started=pending.start([13,96])
        row=case("unfinished-strict-rejection")
        expected_error(row,"original producer terminal requirement",
            lambda: subject(old_ns,pending)._event_history(require_terminal=True),
            "every started request has a terminal record")
        expected_error(row,"candidate producer terminal requirement",
            lambda: subject(new_ns,pending)._event_history(require_terminal=True),
            "every started request has a terminal record")
        histories(pending,[started],row,"explicit-nonterminal",require_terminal=False)
        row["status"]="PASS"
        finished=dict(ordinal=started["ordinal"],opcodes=list(started["opcodes"]),
            status="SUCCESS",SOURCE_control_only=True)
        pending.finish(finished)
        pending.close()
        row=case("finished-after-pending")
        histories(pending,[finished],row,"closed")
        row["status"]="PASS"
        need([r["name"] for r in report["cases"]]==EXPECTED_CASES
             and all(r["status"]=="PASS" for r in report["cases"]),
             "all eight complete real file-I/O control cases")
        need(report["old_loss_reproduced"]==report["complete_history_observations"]==33,
             "all33 repeated complete before/fixed/independent history observations")
        report["status"]=STATUS
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_CPYTHON_EVENT_JOURNAL_SOURCE_ONLY"
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        for log in journals:
            log.close()
        for role,pin in PINS.items():
            if role in report["complete_inputs_before"]:
                unused,fact=whole(ROOT/pin["path"],pin)
                report["complete_inputs_after"][role]=fact
        if report["complete_inputs_after"]!=report["complete_inputs_before"]:
            error=AssertionError("complete immutable sources changed during actual file-I/O controls")
            if primary is not None:
                primary.add_note(str(error))
            else:
                report["status"]="FAIL_ACTUAL_CPYTHON_EVENT_JOURNAL_SOURCE_ONLY"
                report["complete_primary"]=dict(type_name="AssertionError",message=str(error))
        report["case_count"]=len(report["cases"])
        report["check_count"]=len(report["checks"])
        report["primary_present"]=report["complete_primary"] is not None
        fact=emit(out/"report.json",report)
        print(json.dumps(dict(status=report["status"],cases=report["case_count"],
            checks=report["check_count"],complete_history_observations=report["complete_history_observations"],
            whole_report=fact["identity"],actual_CPython=True,actual_native=False,actual_Torch=False,
            numeric_qualification=False),sort_keys=True,allow_nan=False),flush=True)
    if report["status"]!=STATUS:
        raise AssertionError("complete event-journal SOURCE controls failed")


if __name__=="__main__":
    main()
