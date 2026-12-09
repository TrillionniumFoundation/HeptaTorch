#!/usr/bin/env python3
"""Reject corrupt supervisor/closed-census records with production reader predicates."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import sys

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-reader-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need=lambda value,message:None if value else (_ for _ in ()).throw(AssertionError(message))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"isolated pure source controls")
    source=(HERE/"read_main.py").read_bytes()
    need(hashlib.sha256(source).hexdigest()==args.expected_reader_sha256,"complete production reader source")
    spec=importlib.util.spec_from_file_location("activation_reader_production_controls",HERE/"read_main.py")
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
    exec(compile(source,str(HERE/"read_main.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
    replay_path=m.ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    replay_source=replay_path.read_bytes()
    need(hashlib.sha256(replay_source).hexdigest()==m.REPLAY,"entire original physical file reader")
    rs=importlib.util.spec_from_file_location("activation_reader_controls_file_binding",replay_path)
    lib=importlib.util.module_from_spec(rs);sys.modules[rs.name]=lib
    exec(compile(replay_source,str(replay_path),"exec",dont_inherit=True,optimize=0),lib.__dict__)
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    label="synthetic-structural-control-NO-NATIVE-EXECUTION"
    seal=dict(status="PASS_SUPERVISED_ACTUAL_WORKER_ONLY",label=label,source_sha256="a"*64,
              native_sha256="b"*64,actual_child_pid=101,actual_child_exit_code=0)
    execution_spec=dict(label=label)
    start=dict(stage=label,status="STARTING_FROZEN_WORKER",oracle_lock_owned_by_child=True,
               timeout_includes_lock_wait=True)
    final={key:seal[key] for key in ("status","label","source_sha256","native_sha256",
                                   "actual_child_pid","actual_child_exit_code")}
    good_stdout=("\n".join(json.dumps(row,sort_keys=True) for row in (start,final))+"\n").encode()
    job="SYNTHETIC-CONTROL-NOT-AN-ACTUAL-JOB"
    terminal=dict(job_id=job,state="succeeded",exit_code=0,cancelled=False,timed_out=False,
        output_complete=True,output_durable=True,terminal_publication_confirmed=True,
        log_synced=dict(stdout=True,stderr=True),log_truncated=dict(stdout=False,stderr=False),
        log_errors=dict(stdout=None,stderr=None),
        log_bytes=dict(stdout=dict(seen=len(good_stdout),stored=len(good_stdout)),stderr=dict(seen=0,stored=0)))
    changes=[]
    for key,value in (("job_id","OTHER-SYNTHETIC-JOB"),("state","failed"),("exit_code",1),("exit_code",False),
         ("cancelled",True),("timed_out",True),("output_complete",False),("output_durable",False),
         ("terminal_publication_confirmed",False)):
        changes.append(("outer-"+key+"-"+str(value),lambda t,k=key,v=value:t.__setitem__(k,v),None,None))
    for channel in ("stdout","stderr"):
        for key,value in (("log_synced",False),("log_truncated",True),("log_errors","lost stream bytes")):
            changes.append(("outer-"+channel+"-"+key,
                lambda t,c=channel,k=key,v=value:t[k].__setitem__(c,v),None,None))
        for key in ("seen","stored"):
            changes.append(("outer-"+channel+"-"+key,
                lambda t,c=channel,k=key:t["log_bytes"][c].__setitem__(k,t["log_bytes"][c][k]+1),None,None))
    changes.extend([
        ("outer-missing-start-record",None,(json.dumps(final)+"\n").encode(),None),
        ("outer-extra-stream-record",None,good_stdout+b"{}\n",None),
        ("outer-non-json-stream",None,b"not JSON\n",None),
        ("outer-empty-stream",None,b"",None),
        ("outer-wrong-live-status",None,good_stdout.replace(b"PASS_SUPERVISED",b"FAIL_SUPERVISED"),None),
        ("outer-nonempty-stderr",None,None,b"unexpected error\n"),
    ])
    results=[]
    def exercise_outer(name,edit,stdout,stderr,expected_failure):
        d=output/name;d.mkdir()
        t=copy.deepcopy(terminal);out=good_stdout if stdout is None else stdout
        err=b"" if stderr is None else stderr
        for channel,raw in (("stdout",out),("stderr",err)):
            t["log_bytes"][channel]=dict(seen=len(raw),stored=len(raw))
        if edit:edit(t)
        terminal_raw=(json.dumps(t,sort_keys=True,indent=2)+"\n").encode()
        for file,raw in (("terminal.json",terminal_raw),("stdout",out),("stderr",err)):(d/file).write_bytes(raw)
        a=SimpleNamespace(outer_terminal_status=d/"terminal.json",expected_outer_terminal_sha256=m.sha(terminal_raw),
             expected_outer_job_id=job,outer_stdout=d/"stdout",outer_stderr=d/"stderr",
             expected_outer_stdout_sha256=m.sha(out),expected_outer_stderr_sha256=m.sha(err))
        lib.FILES={}
        try:m.outer_terminal(a,lib,seal,execution_spec)
        except (AssertionError,ValueError,KeyError,TypeError):
            need(expected_failure,"positive synthetic outer record rejected")
            results.append(dict(control=name,rejected=True))
        else:need(not expected_failure,"damaged production outer terminal accepted: "+name)
    exercise_outer("outer-positive",None,None,None,False)
    for name,edit,out,err in changes:exercise_outer(name,edit,out,err,True)
    need(len(results)==25,"all25 production outer terminal/stream rejections")

    qualified=output/"census-original"/"qualification";qualified.mkdir(parents=True)
    (qualified/"expected").mkdir()
    (qualified/"report.json").write_bytes(b"{}\n")
    (qualified/"expected/case.json").write_bytes(b"complete original physical control bytes")
    records={}
    for path in sorted(qualified.rglob("*")):
        if path.is_file():records[path.relative_to(qualified).as_posix()]=dict(
            bytes=path.stat().st_size,sha256=m.sha(path.read_bytes()),mode=path.stat().st_mode&0o777)
    record=dict(schema="heptatorch.activation-matrix.terminal-evidence.v1",root="qualification",
        created_after_worker_exit=True,worker_pid=101,worker_exit_code=0,stdout_EOF=True,stderr_EOF=True,
        files=records,directories=["expected"],file_count=len(records),bytes=sum(r["bytes"] for r in records.values()))
    census_mutations=[
        ("wrong-root",lambda x:x.update(root="other")),
        ("not-post-exit",lambda x:x.update(created_after_worker_exit=False)),
        ("wrong-actual-pid",lambda x:x.update(worker_pid=102)),
        ("failed-worker",lambda x:x.update(worker_exit_code=1)),
        ("stdout-not-eof",lambda x:x.update(stdout_EOF=False)),
        ("stderr-not-eof",lambda x:x.update(stderr_EOF=False)),
        ("wrong-file-count",lambda x:x.update(file_count=x["file_count"]+1)),
        ("wrong-total-bytes",lambda x:x.update(bytes=x["bytes"]+1)),
        ("missing-directory",lambda x:x.update(directories=[])),
        ("extra-file-role",lambda x:x["files"].update(extra=dict(bytes=0,sha256=m.sha(b""),mode=0o644))),
        ("wrong-complete-sha",lambda x:x["files"]["report.json"].update(sha256="c"*64)),
        ("wrong-physical-mode",lambda x:x["files"]["report.json"].update(mode=0)),
    ]
    census_results=[]
    record_path=qualified.parent/"terminal-evidence.json"
    def test_census(name,edited,expected_failure):
        raw=(json.dumps(edited,sort_keys=True,indent=2)+"\n").encode()
        record_path.write_bytes(raw);lib.FILES={}
        test_seal=dict(actual_child_pid=101,terminal_evidence_sha256=m.sha(raw))
        try:m.complete_census(qualified.parent,test_seal,lib)
        except (AssertionError,ValueError,KeyError,TypeError):
            need(expected_failure,"positive complete physical census rejected")
            census_results.append(dict(control=name,rejected=True))
        else:need(not expected_failure,"damaged complete terminal census accepted: "+name)
    test_census("census-positive",record,False)
    for name,edit in census_mutations:
        damaged=copy.deepcopy(record);edit(damaged);test_census(name,damaged,True)
    extra=qualified/"extra-actual-file";extra.write_bytes(b"unexpected")
    test_census("extra-actual-file",record,True);extra.unlink()
    victim=qualified/"expected/case.json";saved=victim.read_bytes();victim.write_bytes(saved+b"!")
    test_census("changed-actual-bytes",record,True);victim.write_bytes(saved)
    old_mode=victim.stat().st_mode&0o777;victim.chmod(old_mode^0o100)
    test_census("changed-actual-mode",record,True);victim.chmod(old_mode)
    link=qualified/"unbound-symlink";link.symlink_to(victim)
    test_census("actual-symlink",record,True);link.unlink()
    test_census("census-positive-after-restoration",record,False)
    need(len(census_results)==16,"all16 sealed census metadata and actual physical corruptions")

    qualifier=m.ROOT/"tools/current_runtime/silu_layout_f32/qualify_main.py"
    actual=qualifier.read_bytes()
    need(m.sha(actual)=="d1e89e95744c2eeab61539e2684b27aaa0885049310936926792640aac4dbd3b",
         "complete actual successor820 qualifier")
    family,counters=m.matrix_contract(actual)
    need(family=="silu-main" and counters["words"]==0,"actual full820 parser contract")
    mutations=[
        ("nonzero-initial-word-counter",actual.replace(b"counters = dict(words=0,",b"counters = dict(words=1,",1)),
        ("missing-finite-counter",actual.replace(b"counters = dict(words=0,finite=0,",b"counters = dict(words=0,",1)),
        ("missing-finalizer",actual.replace(b"strict.finish_session(native,ctx,args.output,processes,",
                                            b"strict.not_the_original_finalizer(native,ctx,args.output,processes,",1)),
        ("wrong-finalizer-arity",actual.replace(b'strict.finish_session(native,ctx,args.output,processes,"silu-main",',
                                                b'strict.finish_session(native,ctx,args.output,processes,',1)),
    ]
    matrix_controls=[]
    for name,damaged in mutations:
        need(damaged!=actual,"every source control changes actual qualifier bytes")
        try:m.matrix_contract(damaged)
        except (AssertionError,ValueError,KeyError,TypeError,StopIteration):
            matrix_controls.append(dict(control=name,rejected=True))
        else:raise AssertionError("damaged actual matrix contract accepted: "+name)
    need(len(matrix_controls)==4,"all4 actual qualifier structure corruptions")
    report=dict(schema="heptatorch.activation-matrix.reader-controls.v1",
        status="PASS_PRODUCTION_RECORD_REFUSAL_CONTROLS_ONLY",reader_sha256=m.sha(source),
        outer_rejections=results,outer_rejection_count=len(results),
        census_rejections=census_results,census_rejection_count=len(census_results),
        qualifier_structure_rejections=matrix_controls,qualifier_structure_rejection_count=len(matrix_controls),
        total_rejected=len(results)+len(census_results)+len(matrix_controls),
        synthetic_control_records_only=True,actual_numeric_results_created=False,
        native_executed=False,Torch_executed=False)
    (output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","outer_rejection_count","census_rejection_count",
                    "qualifier_structure_rejection_count","total_rejected")}),flush=True)


if __name__=="__main__":main()
