#!/usr/bin/env python3
"""Real-file SOURCE controls; all suite and Owner-shaped files are controlled fixtures.

No Tensor, Runtime, native process, HIA compiler or Torch module is constructed.
The original EventJournal and physical-file helpers execute unchanged.
"""
import argparse
import contextlib
import copy
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import sys
import traceback
import types

SCHEMA = "heptatorch.unified7.stopped-failure.actual-source-controls.v1"
PASS = "PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY"
ORIGINAL_CONTROL_COUNT = 28
PRIORITY_CONTROL_COUNT = 5
CONTROL_COUNT = ORIGINAL_CONTROL_COUNT + PRIORITY_CONTROL_COUNT
PRIORITY_CONTROL_NAMES = ["priority-six-comparisons-four-primary-stderr-before-suites","priority-six-whole-files-survive-original64MiB-exhaustion","priority-absent-comparison-remains-explicitly-unread","priority-complete-invalid-JSON-retained-with-failure","priority-unproven-stop-refuses-both-comparison-reads"]
EMITTER_CONTROL_COUNT = 2
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(ok, label):
    if not ok:
        raise AssertionError("stopped diagnostics SOURCE: "+label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def decode(raw):
    def pairs(items):
        value={}
        for key,item in items:
            need(key not in value,"duplicate JSON field")
            value[key]=item
        return value
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda item: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def whole(path, limit=16<<20):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and 0<=before.st_size<=limit,"whole bounded canonical file")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,key)==getattr(opened,key) for key in FIELDS),
             "opened whole physical file")
        raw=stream.read(before.st_size+1)
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,key)==getattr(after,key)
         ==getattr(final,key) for key in FIELDS),"complete unchanged EOF")
    return raw,dict(path=str(path),identity=identity(raw),
                    physical={key:getattr(final,key) for key in FIELDS})


def save(path, value, *, raw=False):
    path=Path(path).absolute()
    body=value if raw else encode(value)
    need(type(body) is bytes and not path.exists() and not path.is_symlink(),
         "fresh complete SOURCE output")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(body)==len(body),"write all SOURCE bytes")
        stream.flush()
        os.fsync(stream.fileno())
    restored,fact=whole(path,max(16<<20,len(body)))
    need(restored==body,"whole SOURCE output readback")
    return fact


def imported(repository,pin,name):
    path=repository/pin["path"]
    body,fact=whole(path)
    need(fact["identity"]=={key:pin[key] for key in ("blob_sha","bytes","sha256")},
         "complete imported fixed Python identity")
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(body,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(whole(path)[1]==fact,"complete imported Python unchanged")
    return module


def admit(repository,input_path,input_sha256):
    repository=Path(repository).absolute()
    need(repository.resolve(strict=True)==repository,"canonical SOURCE repository")
    body,fact=whole(input_path)
    need(fact["identity"]["sha256"]==input_sha256,"explicit complete input SHA256")
    config=decode(body)
    D=imported(repository,config["program"],"stopped_diagnostic_consumer_under_test")
    context=D.load_sources(repository,input_path,input_sha256)
    need(context["fact"]==fact and context["config"]==config,"same complete input admission")
    own=config["source_controls"]
    need(own in config["files"] and repository/own["path"]==Path(__file__).resolve(strict=True),
         "actual complete current SOURCE program")
    C=imported(repository,config["roles"]["physical_common"],"stopped_original_physical")
    need(config["source_contract"]["controls"]==CONTROL_COUNT
         and config["source_contract"]["unchanged_emitter_controls"]==EMITTER_CONTROL_COUNT,
         "fixed actual control populations")
    return D,C,context


def source_fixture(value):
    value["controlled_SOURCE_fixture"]=True
    value["actual_native_execution"]=False
    value["actual_Torch_execution"]=False
    value["numerical_qualification_granted"]=False
    return value


def new_scope(output,name):
    scope=output/"fixtures"/name
    scope.mkdir(parents=True,exist_ok=False)
    return scope


def suite_fixture(plans,kind,backend="native",form=None):
    if kind=="scalar":
        value=dict(schema="heptatorch.public.arg-reduce.scalar-index.actual-suite.v1",
            paired_cases=[dict(name=row["name"],status="PASS",observed={})
                          for row in plans["scalar"]["paired_cases"]],
            native_only_controls=[dict(name=name,status="PASS",observed={})
                                  for name in plans["scalar"]["native_only_controls"]]
                                  if backend=="native" else [])
    elif kind=="public":
        value=dict(schema="heptatorch.f64.mean-ad.public-entry-suite.v1",
            public_paired=[dict(name=row["name"],status="PASS",observed={})
                           for row in plans["public"]["public_paired"]],
            public_native_only=[dict(name=row["name"],status="PASS",observed={})
                                for row in plans["public"]["public_native_only"]]
                                if backend=="native" else [],
            public_call_form=form,
            complete_original_AD_suite_report=suite_fixture(plans,"mean",backend))
    else:
        need(kind=="mean","known SOURCE fixture family")
        value=dict(schema="heptatorch.f64.mean-ad.actual-suite.v1",
            paired=[dict(name=name,status="PASS",observed={})
                    for name in plans["mean"]["expected_case_names"]],
            native_only=[dict(name=name,status="PASS",observed={})
                         for name in plans["mean"]["expected_native_only_names"]]
                         if backend=="native" else [])
    value.update(status="CONTROLLED_SOURCE_FIXTURE_CASE_ROWS",backend=backend,
                 errors=[],diagnostics=[],progress_errors=[],checkpoints=[])
    return source_fixture(value)


def read_fixture(D,scope,name,value):
    path=scope/name
    fact=save(path,value)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    raw,got=reader.read(path,fact)
    need(D.decode(raw)==value and D.fact_equal(got,fact),"complete real suite file roundtrip")
    return reader,D.decode(raw)


def outer_fixture(C,context,scope,family):
    key,kind,collection,outer,selected_key=family
    target=scope/collection
    target.mkdir(parents=True,exist_ok=True)
    outer_path=scope/outer
    stderr=C.write_bytes(outer_path/"collector.stderr",
                        b"Controlled SOURCE fixture only; no process or native request.\n")
    stdout=C.write_bytes(outer_path/"collector.stdout",b"")
    manifest=source_fixture(dict(
        schema="heptatorch.controlled-source.original-stream-manifest.v1",
        complete_streams=dict(stderr=stderr,stdout=stdout)))
    manifest_fact=C.write(outer_path/"stream-manifest.json",manifest)
    selected=copy.deepcopy(context["config"]["collectors"][key])
    argv=["/usr/bin/python3.12","-I","-S","-B",selected["driver"]["path"],
          "collect","--output",str(target),selected["fixture_argument"],selected["fixture"]["sha256"]]
    if kind=="public":
        argv.extend(["--call-form",key.removeprefix("public_mean_")])
    if selected["fixture_path_argument"] is not None:
        argv.extend([selected["fixture_path_argument"],selected["fixture"]["path"]])
    receipt=source_fixture(dict(
        schema="heptatorch.collector.outer-supervision.receipt.v1",
        phase="original-collector",started=True,status="CONTROLLED_SOURCE_STOPPED_FIXTURE",
        cwd=str(context["repository"]),
        stream_writer_tree_quiescent=True,running_descendants_after_cleanup=[],
        complete_cleanup_errors=[],complete_original_cleanup_errors=[],
        fixed_context=dict(selected_collector=selected,no_original_case_or_guard_changes=True,
            original_collector_output=str(target),original_child_timeouts_seconds=[600,600,600],
            original_argv=list(argv)),
        fixed_limits=dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60),
        argv=list(argv),
        complete_stream_sealing=dict(status="COMPLETE_ORIGINAL_RAW_STREAMS",
            complete_error=None,complete_manifest=dict(fact=manifest_fact,value=manifest))))
    return outer_path/"outer-receipt.json",receipt,stderr


def event(J,writer,opcodes):
    started=writer.start(list(opcodes))
    ended=dict(ordinal=started["ordinal"],opcodes=list(opcodes),status="SUCCESS",
               controlled_SOURCE_fixture=True,actual_native_request=False)
    writer.finish(ended)
    return ended


def checkpoint(C,writer,folder,sequence,label,raw,pointer):
    need(type(raw) is bytes and raw,"nonempty controlled byte fixture")
    owner_file=C.write_bytes(folder/"owners"/("%04d.bin"%sequence),raw)
    snapshot=writer.snapshot()
    journal_raw,journal_fact=C.whole(writer.path,snapshot["identity"])
    need(writer.snapshot()==snapshot and snapshot["open_ordinal"] is None,
         "actual original writer committed prefix")
    receipt=dict(sequence=sequence,label=label,
        owner=dict(pointer=pointer,length=len(raw),live=1,identity=C.identity(raw)),
        owner_file=owner_file,
        journal_prefix=dict(identity=snapshot["identity"],
                            writer_snapshot=snapshot,file=journal_fact),
        original_Owner_read=False,native_request_sent=False,
        controlled_SOURCE_fixture=True,actual_native_Owner=False)
    receipt["receipt_file"]=C.write(folder/"checkpoints"/("%04d.json"%sequence),receipt)
    return receipt


def checkpoint_fixture(C,J,scope,name,*,after_bytes=None,pointer_after=4096,
                       unfinished=False,all_six=None):
    folder=scope/"original-files"
    folder.mkdir(parents=True,exist_ok=False)
    writer=J.EventJournal(folder/"request-events.jsonl")
    rows=[]
    expected={}
    names=[name] if all_six is None else list(all_six)
    try:
        for ordinal,case in enumerate(names):
            event(J,writer,[1])
            before=checkpoint(C,writer,folder,2*ordinal,case+"/before-index",
                              b"controlled SOURCE byte fixture",4096)
            middle=[event(J,writer,[13,96]),event(J,writer,[98])]
            after=checkpoint(C,writer,folder,2*ordinal+1,case+"/after-index",
                b"controlled SOURCE byte fixture" if after_bytes is None else after_bytes,
                pointer_after)
            expected[case]=middle
            rows.extend([dict(name=before["label"],receipt=before),
                         dict(name=after["label"],receipt=after)])
            event(J,writer,[41])
        if unfinished:
            writer.start([98])
        else:
            event(J,writer,[96])
        final_snapshot=writer.snapshot()
    finally:
        writer.close()
    return dict(rows=rows,expected=expected,journal=folder/"request-events.jsonl",
                final_snapshot=final_snapshot,controlled_SOURCE_fixture=True)


def verified_pair(D,context,reader,fixture,side="native-a"):
    local=dict(context)
    local["whole_journal_cache"]={}
    evidence=[]
    for ordinal,row in enumerate(fixture["rows"]):
        wrapped=dict(pointer="/checkpoints/"+str(ordinal),complete_original_row=row)
        checked=D.verify_checkpoint(reader,local,wrapped,"scalar")
        evidence.append(dict(side=side,evidence=checked))
    pairs=D.scalar_index_pairs(reader,local,evidence)
    return local,evidence,pairs


def rejection(call,fragment,exception=ValueError):
    try:
        call()
    except exception as error:
        need(fragment in str(error),"specific rejection boundary: "+str(error))
        return dict(type=type(error).__name__,message=str(error),
                    complete_traceback="".join(traceback.format_exception(error)),
                    expected_boundary=fragment)
    except BaseException as error:
        raise AssertionError("wrong rejection type: "+repr(error)) from error
    raise AssertionError("controlled invalid input was accepted: "+fragment)


def rewrite(path,raw):
    path=Path(path)
    need(type(raw) is bytes and path.is_file() and not path.is_symlink(),
         "controlled pre-existing regular test file")
    with path.open("wb") as stream:
        need(stream.write(raw)==len(raw),"all controlled mutation bytes")
        stream.flush()
        os.fsync(stream.fileno())
    return whole(path)[1]


def selected_from_file(D,context,output,name,value,kind,**expected):
    scope=new_scope(output,name)
    reader,restored=read_fixture(D,scope,"suite.json",value)
    selected=D.select_failure_rows(restored,kind,context["plans"],**expected)
    need(reader.recheck(),"entire controlled original suite and copy retained")
    fact=save(scope/"selected.json",selected)
    return selected,fact


def check_selection(D,C,context,output):
    plans=context["plans"]
    scalar=plans["scalar"]["paired_cases"]
    positives=[row["name"] for row in scalar if row["kind"]=="index-positive"]
    need(len(positives)==6 and positives==[row["name"] for row in scalar[:6]],
         "fixed first six original scalar index-positive names")
    tests=[]

    value=suite_fixture(plans,"scalar")
    failed=scalar[0]["name"]
    expected_refusal=next(row["name"] for row in scalar if row["kind"]=="index-refusal")
    value["paired_cases"][0]["status"]="FAIL"
    value["errors"]=[dict(case=failed,phase="source-fixture",error="controlled failure")]
    value["diagnostics"]=[dict(name=expected_refusal,exception_type="TypeError",
                               message="controlled expected refusal"),
                          dict(name=failed+"/failed",message="controlled failure")]
    selected,fact=selected_from_file(D,context,output,"selection-failure",value,"scalar",
                                     expected_backend="native")
    need(selected["exact_selected_case_names"]==[failed]
         and [row["complete_original_row"] for row in selected["complete_failed_rows"]]
             ==[value["paired_cases"][0]]
         and selected["complete_original_errors"]["diagnostics"]==value["diagnostics"],
         "only real failure rows selected and all expected-refusal diagnostics retained")
    tests.append(dict(name="exact-scalar-failure-versus-expected-refusal",kind="positive",evidence=fact))

    value=suite_fixture(plans,"scalar")
    value["diagnostics"]=[dict(name=row["name"],exception_type=row.get("expected_exception","TypeError"),
                               message="controlled expected refusal")
                          for row in scalar if row["kind"].endswith("refusal")]
    selected,fact=selected_from_file(D,context,output,"selection-refusals",value,"scalar")
    need(selected["exact_selected_case_names"]==[] and selected["complete_failed_rows"]==[]
         and selected["complete_original_errors"]["diagnostics"]==value["diagnostics"],
         "successful expected refusal diagnostics are not failures")
    tests.append(dict(name="successful-refusal-rows-are-not-failed-cases",kind="positive",evidence=fact))

    value=suite_fixture(plans,"scalar")
    value["checkpoints"]=[dict(name=name+suffix,receipt=dict(controlled_SOURCE_fixture=True))
        for name in positives for suffix in ("/before-index","/after-index")]
    selected,fact=selected_from_file(D,context,output,"selection-six-positive",value,"scalar")
    need(selected["exact_selected_case_names"]==[]
         and selected["explicitly_observed_index_positive_cases"]==sorted(positives)
         and selected["positive_observations_are_not_failures"] is True
         and [row["complete_original_row"] for row in selected["selected_checkpoints"]]
             ==value["checkpoints"],"six PASS pairs observed separately from failure names/status")
    tests.append(dict(name="six-PASS-index-pairs-remain-observations-not-failures",
                      kind="positive",evidence=fact))

    value=suite_fixture(plans,"public",form="tensor")
    public_name=value["public_paired"][0]["name"]
    mean_name=value["complete_original_AD_suite_report"]["paired"][0]["name"]
    value["public_paired"][0]["status"]="FAIL"
    nested=value["complete_original_AD_suite_report"]
    nested["paired"][0]["status"]="FAIL"
    nested["errors"]=[dict(case=mean_name,phase="source-fixture",error="controlled nested failure")]
    nested["checkpoints"]=[dict(case=mean_name,label="source-fixture",status="OBSERVED",
                               complete_original_checkpoint=dict(controlled_SOURCE_fixture=True))]
    selected,fact=selected_from_file(D,context,output,"selection-nested-71",value,"public",
                                     expected_backend="native",expected_form="tensor")
    need(selected["exact_selected_case_names"]==[public_name]
         and selected["original_mean_suite"]["exact_selected_case_names"]==[mean_name]
         and len(nested["paired"])==71
         and selected["original_mean_suite"]["selected_checkpoints"][0]["complete_original_row"]
             ==nested["checkpoints"][0],"separate full public and nested original71 failure populations")
    tests.append(dict(name="public-failure-and-nested-original71-failure-kept-separate",
                      kind="positive",evidence=fact))

    for label,kind,mutate,expected,fragment in (
        ("wrong-suite-backend","scalar",lambda v:v.update(backend="torch"),
         dict(expected_backend="native"),"suite belongs to its original child backend"),
        ("wrong-public-call-form","public",lambda v:v.update(public_call_form="functional"),
         dict(expected_backend="native",expected_form="tensor"),
         "suite belongs to its fixed public call form"),
        ("reordered-original-case-prefix","scalar",
         lambda v:v["paired_cases"].reverse(),{},
         "whole actual case prefix follows unchanged original plan")):
        value=suite_fixture(plans,kind,form="tensor" if kind=="public" else None)
        mutate(value)
        scope=new_scope(output,label)
        reader,restored=read_fixture(D,scope,"suite.json",value)
        error=rejection(lambda:D.select_failure_rows(restored,kind,plans,**expected),fragment)
        tests.append(dict(name=label,kind="rejection",evidence=error,
                          complete_input_copies=reader.recheck()))
    return tests


def check_checkpoints(D,C,context,output):
    J=context["modules"]["journal"]
    name=context["plans"]["scalar"]["paired_cases"][0]["name"]
    tests=[]
    for label,kwargs in (
        ("equal-complete-owner-and-later-journal",{}),
        ("complete-owner-bytes-and-fields-differ",dict(after_bytes=b"changed complete SOURCE bytes",
                                                     pointer_after=8192)),
        ("pointer-only-owner-difference",dict(pointer_after=8192)),
        ("later-unfinished-original-journal-record",dict(unfinished=True))):
        scope=new_scope(output,label)
        fixture=checkpoint_fixture(C,J,scope,name,**kwargs)
        reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
        local,evidence,pairs=verified_pair(D,context,reader,fixture)
        need(len(pairs)==1 and pairs[0]["status"]=="COMPLETE_ORIGINAL_INDEX_CHECKPOINT_PAIR",
             "complete actual-file checkpoint pair")
        pair=pairs[0]
        before=fixture["rows"][0]["receipt"]
        after=fixture["rows"][1]["receipt"]
        expected_fields={key:dict(before=before["owner"][key],after=after["owner"][key])
                         for key in before["owner"] if before["owner"][key]!=after["owner"][key]}
        need(pair["changed_owner_fields"]==expected_fields
             and pair["complete_Owner_bytes_equal"]==(kwargs.get("after_bytes") is None)
             and pair["complete_original_requests_between_checkpoints"]==fixture["expected"][name]
             and pair["numerical_qualification_granted"] is False
             and pair["raw_frame_correspondence_requalified_here"] is False,
             "all original Owner fields and exact between-prefix events retained")
        whole_journal=local["whole_journal_cache"][str(fixture["journal"])][1]
        need(whole_journal["records"]>evidence[-1]["evidence"]["original_prefix_records"],
             "later appended journal records were actually read")
        need(whole_journal["open_ordinal"]==fixture["final_snapshot"]["open_ordinal"]
             and whole_journal["all_complete_records_read"] is True,
             "whole final journal terminal or explicit unmatched-start state")
        if label=="pointer-only-owner-difference":
            need(set(pair["changed_owner_fields"])=={"pointer"}
                 and pair["complete_Owner_bytes_equal"] is True,"pointer inequality not hidden by equal bytes")
        fact=save(scope/"pair-result.json",source_fixture(dict(pair=pair,whole_journal=whole_journal)))
        tests.append(dict(name=label,kind="positive",evidence=fact,
                          complete_copies=reader.recheck()))

    for label,target,fragment in (
        ("changed-saved-journal-prefix","journal","exact saved prefix within stopped complete journal"),
        ("changed-saved-checkpoint-receipt","receipt","complete original saved fact"),
        ("changed-checkpoint-owner-bytes","owner","complete original saved fact")):
        scope=new_scope(output,label)
        fixture=checkpoint_fixture(C,J,scope,name)
        row=fixture["rows"][0]
        receipt=row["receipt"]
        path=(fixture["journal"] if target=="journal" else
              Path(receipt["receipt_file" if target=="receipt" else "owner_file"]["path"]))
        original,unused=whole(path)
        changed=(bytes([original[0]^1])+original[1:]) if target!="receipt" else original+b" "
        changed_fact=rewrite(path,changed)
        reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
        local=dict(context,whole_journal_cache={})
        error=rejection(lambda:D.verify_checkpoint(reader,local,
            dict(pointer="/checkpoints/0",complete_original_row=row),"scalar"),fragment)
        tests.append(dict(name=label,kind="rejection",evidence=error,
                          controlled_changed_file=changed_fact))

    scope=new_scope(output,"incomplete-and-duplicate-checkpoint-pairs")
    fixture=checkpoint_fixture(C,J,scope,name)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    local,evidence,pairs=verified_pair(D,context,reader,fixture)
    incomplete=D.scalar_index_pairs(reader,local,evidence[:1])
    need(len(incomplete)==1 and incomplete[0]["status"]=="INCOMPLETE_ORIGINAL_CHECKPOINT_PAIR"
         and set(incomplete[0]["complete_available_checkpoints"])=={"before"},
         "incomplete original pair remains explicit")
    error=rejection(lambda:D.scalar_index_pairs(reader,local,evidence+[evidence[0]]),
                    "unique original index checkpoint")
    fact=save(scope/"pair-boundaries.json",source_fixture(dict(incomplete=incomplete,
                                                              duplicate_rejection=error)))
    tests.append(dict(name="incomplete-pair-preserved-and-duplicate-pair-rejected",
                      kind="positive-and-rejection",evidence=fact))
    return tests


def check_stopped_guards(D,C,context,output):
    tests=[]
    family=D.FAMILIES[3]
    for label in ("exact-stopped-collector-binding","running-writer-tree",
                  "wrong-original-output","wrong-driver-argv","changed-sealed-stderr"):
        scope=new_scope(output,label)
        path,value,stderr=outer_fixture(C,context,scope,family)
        fragment=None
        if label=="running-writer-tree":
            value["stream_writer_tree_quiescent"]=False
            value["running_descendants_after_cleanup"]=[dict(controlled_SOURCE_fixture=True)]
            fragment="original writer process tree stopped before diagnostic reads"
        elif label=="wrong-original-output":
            value["fixed_context"]["original_collector_output"]=str(scope/"other-output")
            fragment="exact selected collector output and unchanged limits"
        elif label=="wrong-driver-argv":
            value["argv"][4]="controlled-wrong-driver.py"
            value["fixed_context"]["original_argv"]=list(value["argv"])
            fragment="whole invoked driver and fixture digest match fixed selected pins"
        C.write(path,value)
        if label=="changed-sealed-stderr":
            rewrite(Path(stderr["path"]),b"changed controlled stderr\n")
            fragment="complete original saved fact"
        reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
        if fragment is None:
            got=D.guard_outer(reader,family,context)
            need(got["complete_outer"]==value
                 and got["complete_collector_stderr"]==
                     "Controlled SOURCE fixture only; no process or native request.\n",
                 "complete exact stopped receipt and stderr admitted")
            evidence=save(scope/"guard-result.json",source_fixture(got))
            kind="positive"
        else:
            evidence=rejection(lambda:D.guard_outer(reader,family,context),fragment)
            kind="rejection"
        tests.append(dict(name=label,kind=kind,evidence=evidence))
    return tests


def check_file_bounds(D,C,context,output):
    tests=[]
    scope=new_scope(output,"oversized-selected-file")
    target=scope/"oversized.bin"
    with target.open("xb") as stream:
        stream.truncate(D.MEMBER_LIMIT+1)
        stream.flush()
        os.fsync(stream.fileno())
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    error=rejection(lambda:reader.read(target),"fixed selected byte bounds")
    need(target.stat().st_size==D.MEMBER_LIMIT+1 and reader.bytes_reserved==0,
         "oversized member refused before selection or copying")
    tests.append(dict(name="over16MiB-complete-member-refused",kind="rejection",evidence=error))

    scope=new_scope(output,"selected-links")
    original=scope/"original.bin"
    save(original,b"controlled complete file",raw=True)
    symbolic=scope/"symbolic.bin"
    symbolic.symlink_to(original)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    symlink_error=rejection(lambda:reader.read(symbolic),"canonical bounded single-link file")
    hard=scope/"hard.bin"
    os.link(original,hard)
    hard_error=rejection(lambda:reader.read(hard),"canonical bounded single-link file")
    need(original.stat().st_nlink==hard.stat().st_nlink==2,"actual hard link created")
    tests.append(dict(name="real-symlink-and-hardlink-refused",kind="rejection",
                      evidence=dict(symlink=symlink_error,hardlink=hard_error)))

    scope=new_scope(output,"changed-cached-file")
    path=scope/"input.bin"
    save(path,b"original SOURCE bytes",raw=True)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    initial=reader.read(path)
    rewrite(path,b"modified SOURCE bytes")
    error=rejection(lambda:reader.read(path),"previous original still physically identical")
    need(Path(reader.rows["input.bin"]["complete_copy"]["path"]).read_bytes()==initial[0],
         "original complete copy retained after source mutation refusal")
    tests.append(dict(name="changed-previously-read-original-refused",kind="rejection",evidence=error))

    scope=new_scope(output,"wrong-diagnostic-output")
    error=rejection(lambda:D.Retained(scope,scope/"unrelated-output"),
                    "fresh separate diagnostics directory")
    need(not (scope/"unrelated-output").exists(),"invalid output not created")
    tests.append(dict(name="wrong-diagnostic-output-directory-refused",kind="rejection",evidence=error))
    return tests


def mean_fixture_checkpoints(C,J,child,labels):
    folder=child/"controlled-source-journal"
    folder.mkdir(parents=True,exist_ok=False)
    writer=J.EventJournal(folder/"request-events.jsonl")
    rows=[]
    try:
        event(J,writer,[1])
        for index,name in enumerate(labels):
            receipt=checkpoint(C,writer,folder,index,name+":controlled-source-checkpoint",
                               b"controlled mean SOURCE bytes",4096)
            rows.append(dict(case=name,label="controlled-source-checkpoint",status="OBSERVED",
                             complete_original_checkpoint=receipt))
            event(J,writer,[13,96])
        event(J,writer,[41])
    finally:
        writer.close()
    return rows


def check_complete_consumer(D,C,context,output):
    scope=new_scope(output,"complete-four-family-consumer")
    J=context["modules"]["journal"]
    plans=context["plans"]
    positive=[row["name"] for row in plans["scalar"]["paired_cases"] if row["kind"]=="index-positive"]
    for family in D.FAMILIES:
        key,kind,collection,unused,unused_key=family
        outer_path,receipt,unused_stderr=outer_fixture(C,context,scope,family)
        C.write(outer_path,receipt)
        for side in ("native-a","native-b","torch"):
            native=side!="torch"
            child=scope/collection/"children"/side
            suite_root=child/"scalar-index29" if kind=="scalar" else child
            suite_root.mkdir(parents=True,exist_ok=False)
            value=suite_fixture(plans,kind,"native" if native else "torch",
                                key.removeprefix("public_mean_") if kind=="public" else None)
            if kind=="scalar":
                if native:
                    fixture=checkpoint_fixture(C,J,suite_root,positive[0],all_six=positive)
                    value["checkpoints"]=fixture["rows"]
            elif kind=="mean":
                value["paired"][0]["status"]="FAIL"
                if native:
                    value["checkpoints"]=mean_fixture_checkpoints(C,J,child,
                                                                  [value["paired"][0]["name"]])
            else:
                value["public_paired"][0]["status"]="FAIL"
                nested=value["complete_original_AD_suite_report"]
                nested["paired"][0]["status"]="FAIL"
                if native:
                    rows=mean_fixture_checkpoints(C,J,child,
                        [value["public_paired"][0]["name"],nested["paired"][0]["name"]])
                    value["checkpoints"]=[rows[0]]
                    nested["checkpoints"]=[rows[1]]
            C.write(suite_root/"suite-report.json",value)
            progress=suite_root/("native-adapter/suite-progress.json" if native else
                ("torch-api/suite-progress.json" if kind=="scalar" else "suite-progress.json"))
            C.write(progress,value)
            if native:
                transport=child/"original-runtime"/"session"
                C.write_bytes(transport/"requests.frames.bin",b"")
                C.write_bytes(transport/"responses.frames.bin",b"")
                C.write(transport/"transport.json",source_fixture(dict(
                    frames=0,actual_transport_process=False,original_wire_frames_executed=False)))
    console=scope/"controlled-diagnostic-console.txt"
    local=dict(context,whole_journal_cache={})
    with console.open("x",encoding="ascii") as sink:
        with contextlib.redirect_stdout(sink):
            report=D.diagnose(local,scope,scope/"stopped-failure-diagnostics")
        sink.flush()
        os.fsync(sink.fileno())
    need(report["status"]=="COMPLETE_SELECTED_STOPPED_DIAGNOSTICS"
         and len(report["families"])==4 and report["diagnostic_errors"]==[]
         and report["qualification_granted"] is False
         and report["actual_native_execution_by_diagnostic"] is False
         and report["actual_Torch_execution_by_diagnostic"] is False
         and report["native_requests_sent"] is False,
         "full four-family diagnostic entry executes only ordinary file work")
    report_raw,report_fact=D.whole(scope/"stopped-failure-diagnostics/report.json")
    need(D.decode(report_raw)==report,"complete returned report equals saved report")
    index_raw,index_fact=D.whole(scope/"stopped-failure-diagnostics/console-index.json")
    emission=D.decode(index_raw)
    console_raw,console_fact=whole(console)
    need(emission["actual_console_bytes"]==len(console_raw)<=2<<20
         and emission["partial_JSON_payload_emitted"] is False,"bounded complete diagnostic console")
    suite_count=0
    for family in report["families"]:
        body,fact=D.whole(family["complete_diagnostic_file"]["path"])
        need(D.fact_equal(fact,family["complete_diagnostic_file"]),"entire retained family readback")
        value=D.decode(body)
        need(value["errors"]==[] and len(value["suites"])==3,"three complete fixture child suites")
        suite_count+=len(value["suites"])
        if family["key"]=="arg164_scalar29":
            need(len(value["complete_original_index_pairs"])==12
                 and all(pair["complete_Owner_bytes_equal"] is True
                         for pair in value["complete_original_index_pairs"]),
                 "six actual-file PASS checkpoint pairs per controlled native side")
            need(all(item["selection"]["exact_selected_case_names"]==[]
                     and item["selection"]["explicitly_observed_index_positive_cases"]==sorted(positive)
                     for suite in value["suites"] for item in suite["complete_read_reports"]),
                 "full consumer keeps fixed positive observations separate from failure names")
    need(suite_count==12,"four families times three controlled child suite files")
    return [dict(name="complete-consumer-four-families-twelve-controlled-suites",
        kind="positive",evidence=dict(report=report_fact,index=index_fact,console=console_fact),
        actual_original_EventJournal_files=True,controlled_SOURCE_fixture=True,
        actual_native_Owner=False,actual_native_frames=False)]


def check_final_budget(D,C,context,output):
    E=context["modules"]["emitter"]
    tests=[]
    scope=new_scope(output,"near-real-output-budget")
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    ceiling=D.OUTPUT_LIMIT-D.FINAL_RESERVED
    need(ceiling==83623936 and D.FINAL_RESERVED==17039360
         and D.FINAL_INDEX_LIMIT==262144 and D.OUTPUT_LIMIT==100663296,
         "unchanged96MiB total and exact final reservations")
    filler=[]
    remaining=ceiling
    index=0
    while remaining:
        size=min(remaining,D.MEMBER_LIMIT)
        filler.append(reader.save("capacity/%02d.bin"%index,b"x"*size))
        remaining-=size
        index+=1
    need(reader.output_bytes==ceiling,"actual saved nonfinal files reach exact ceiling")
    refusal=rejection(lambda:reader.save("capacity/one-byte-too-many.bin",b"x"),
                      "fresh bounded total output with final reservation")
    reserved_only=rejection(lambda:reader.save("wrong-final-name.bin",b"x",final=True),
                            "only the two explicit final outputs use the reserved budget")
    required_final=rejection(lambda:reader.save("report.json",b"{}",final=False),
                             "only the two explicit final outputs use the reserved budget")
    report=source_fixture(dict(schema=D.SCHEMA,status="CONTROLLED_SOURCE_FINAL_REPORT",
                              families=[],diagnostic_errors=[],padding=""))
    report["padding"]="z"*(D.MEMBER_LIMIT-len(D.encode(report)))
    need(len(D.encode(report))==D.MEMBER_LIMIT,"actual complete final report is exactly16MiB")
    console=scope/"final-console.txt"
    with console.open("x",encoding="ascii") as sink:
        with contextlib.redirect_stdout(sink):
            returned=D.finish_diagnostics(reader,report,[],E)
        sink.flush()
        os.fsync(sink.fileno())
    raw,final_fact=D.whole(reader.output/"report.json")
    index_raw,index_fact=D.whole(reader.output/"console-index.json")
    need(returned==report and raw==D.encode(report)
         and len(index_raw)<=D.FINAL_INDEX_LIMIT
         and reader.output_bytes==ceiling+len(raw)+len(index_raw)<=D.OUTPUT_LIMIT,
         "full final report and complete console index both survive near output limit")
    need(D.decode(index_raw)["entries"][0]["mode"]=="index-only",
         "oversized console payload represented by whole-file index")
    tests.append(dict(name="real-nonfinal-ceiling-reserves-full16MiB-report-and-index",
        kind="positive-and-rejection",evidence=dict(nonfinal_files=filler,final_report=final_fact,
        final_console_index=index_fact,nonfinal_refusal=refusal,final_name_refusal=reserved_only,
        final_flag_refusal=required_final,actual_output_bytes=reader.output_bytes)))

    scope=new_scope(output,"oversized-derived-report")
    value=source_fixture(dict(schema=D.SCHEMA,status="CONTROLLED_SOURCE_OVERSIZE",
        families=[],diagnostic_errors=[],padding="q"*D.MEMBER_LIMIT))
    input_fact=save(scope/"oversized-derived-source-fixture.json",value)
    raw,unused=whole(input_fact["path"],D.MEMBER_LIMIT+4096)
    need(len(raw)>D.MEMBER_LIMIT,"actual oversized derived fixture file")
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    with (scope/"console.txt").open("x",encoding="ascii") as sink:
        with contextlib.redirect_stdout(sink):
            returned=D.finish_diagnostics(reader,decode(raw),[],E)
    final_raw,final_fact=D.whole(reader.output/"report.json")
    need(returned==D.decode(final_raw)
         and returned["status"]=="FINAL_DIAGNOSTIC_REPORT_EXCEEDED_MEMBER_LIMIT"
         and returned["complete_derived_report_retained"] is False
         and returned["unretained_complete_derived_report_identity"]==identity(raw)
         and returned["qualification_granted"] is False
         and (reader.output/"console-index.json").is_file(),
         "oversized derived report refused whole with explicit complete small failure index")
    tests.append(dict(name="oversized-derived-report-retains-explicit-small-refusal",
        kind="positive",evidence=dict(controlled_oversized_input=input_fact,final_report=final_fact)))

    scope=new_scope(output,"real-console-write-failure")
    sink_path=scope/"readonly-console.txt"
    save(sink_path,b"",raw=True)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    value=source_fixture(dict(schema=D.SCHEMA,status="CONTROLLED_SOURCE_CONSOLE_FAILURE",
                              families=[],diagnostic_errors=[]))
    with sink_path.open("r",encoding="ascii") as sink:
        with contextlib.redirect_stdout(sink):
            error=rejection(lambda:D.finish_diagnostics(reader,value,[],E),"write",OSError)
    final_raw,final_fact=D.whole(reader.output/"report.json")
    index_raw,index_fact=D.whole(reader.output/"console-index.json")
    index=D.decode(index_raw)
    need(D.decode(final_raw)==value and index["status"]=="CONSOLE_EMISSION_FAILED"
         and index["complete_final_report_retained"] is True
         and index["qualification_granted"] is False
         and index["complete_error"]["type"]=="UnsupportedOperation",
         "actual emitter write failure remains failure after complete final index retention")
    tests.append(dict(name="actual-readonly-console-write-failure-keeps-final-index",
        kind="rejection",evidence=dict(error=error,final_report=final_fact,index=index_fact)))
    return tests



def extract_workflow_programs(raw):
    lines=raw.decode("utf-8").splitlines(keepends=True)
    result=[]
    index=0
    while index<len(lines):
        command=lines[index].strip()
        previous=index-1
        while previous>=0 and lines[previous].rstrip().endswith("\\"):
            command=lines[previous].strip()+"\n"+command
            previous-=1
        python=re.search(r"\bpython(?:3(?:\.\d+)?)?\b",command) is not None
        if python:
            need(re.search(r"(?:^|\s)-c(?:\s|$)",command) is None,
                 "no undeclared Python -c workflow program")
        marker=re.search(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1",lines[index])
        if marker is None:
            index+=1
            continue
        end=index+1
        while end<len(lines) and lines[end].strip()!=marker.group(2):
            end+=1
        need(end<len(lines),"every actual workflow heredoc has its complete terminator")
        if python:
            indentation=lines[end][:-len(lines[end].lstrip())]
            body_lines=lines[index+1:end]
            need(all(line.startswith(indentation) for line in body_lines),
                 "complete workflow Python indentation")
            source="".join(line[len(indentation):] for line in body_lines)
            result.append(dict(start_line=index+2,end_line=end,
                               source=source,identity=identity(source.encode())))
        index=end+1
    return result

def priority_fixture(D,C,context,output,name,*,omit=None,malformed=None,unstopped=None):
    scope=new_scope(output,name)
    comparisons=[]
    for family in D.FAMILIES:
        key,kind,collection,unused,unused_selected=family
        outer_path,receipt,unused_stderr=outer_fixture(C,context,scope,family)
        if key==unstopped:
            receipt["stream_writer_tree_quiescent"]=False
        C.write(outer_path,receipt)
        if kind not in ("mean","public"):
            continue
        for filename in ("comparison-a.json","comparison-b.json"):
            path=scope/collection/filename
            label=(key,filename)
            if label==omit:
                comparisons.append(dict(key=key,name=filename,path=str(path),created=False))
                continue
            value=source_fixture(dict(schema="controlled-source-comparison-only",
                status="CONTROLLED_SOURCE_FAILURE",key=key,name=filename,
                actual_comparator_executed=False,actual_numeric_result=False))
            fact=(C.write_bytes(path,b"{controlled SOURCE invalid JSON\n") if label==malformed
                  else C.write(path,value))
            comparisons.append(dict(key=key,name=filename,path=str(path),created=True,
                                    original_fact=fact))
    need(len(comparisons)==6,"all six fixed comparison paths constructed or explicitly absent")
    return scope,comparisons


def check_priority_evidence(D,C,context,output):
    tests=[]
    scope,files=priority_fixture(D,C,context,output,"priority-complete-six-and-four")
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    value=D.priority_original_evidence(reader,context)
    need(value["status"]=="COMPLETE_AVAILABLE_PRIORITY_ORIGINALS_RETAINED"
         and value["whole_comparison_count"]==6 and value["missing_comparison_count"]==0
         and value["unread_or_unretained_comparison_count"]==0
         and value["all_six_original_comparisons_whole_retained"] is True
         and value["ordinary_suite_or_checkpoint_read"] is False
         and len(value["stopped_collectors"])==4 and value["complete_errors"]==[],
         "six real complete fixture comparisons and four stopped stderr before any suite")
    expected=[(row["key"],row["name"]) for row in files]
    need([(row["key"],row["name"]) for row in value["comparison_files"]]==expected,
         "fixed complete comparison population and order")
    expected_roles=[("complete-priority-"+row["key"]+"-"+row["name"].removesuffix(".json"),
        "raw/"+Path(row["path"]).relative_to(scope).as_posix()) for row in files]
    need(value["console_roles"][:6]==expected_roles and len(value["console_roles"])==10,
         "all six whole comparison console roles precede four original stderr roles")
    for actual,wanted in zip(value["comparison_files"],files,strict=True):
        original,fact=D.whole(wanted["path"])
        copied,copy_fact=D.whole(actual["complete_copy"]["path"])
        need(original==copied and fact==wanted["original_fact"]==actual["complete_original_file_fact"]
             and copy_fact==actual["complete_copy"]
             and actual["complete_original_file_identity"]==D.identity(original),
             "complete unchanged original comparison and retained raw copy")
    complete=reader.recheck()
    tests.append(dict(name="priority-six-comparisons-four-primary-stderr-before-suites",
        kind="positive",evidence=dict(priority=value,complete_readback=complete),
        actual_native=False,original_numeric_result=False))

    scope,files=priority_fixture(D,C,context,output,"priority-original64MiB-budget")
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    value=D.priority_original_evidence(reader,context)
    need(value["whole_comparison_count"]==6 and not value["complete_errors"],
         "six small complete comparisons are retained before large suite-shaped files")
    filler=[]
    remaining=D.SELECTED_LIMIT-reader.bytes_reserved
    ordinal=0
    while remaining:
        size=min(remaining,D.MEMBER_LIMIT)
        path=scope/"large-suite-fixtures"/("%02d.bin"%ordinal)
        original=C.write_bytes(path,b"s"*size)
        raw,saved=reader.read(path)
        need(saved==original and len(raw)==size,"real whole large selected fixture")
        filler.append(saved)
        remaining-=size
        ordinal+=1
    need(reader.bytes_reserved==D.SELECTED_LIMIT==67108864,"unchanged exact64MiB selected limit")
    for row in files:
        raw,saved=reader.read(row["path"],row["original_fact"])
        need(saved["identity"]==D.identity(raw),"cached comparison re-read still whole and identical")
    for family in D.FAMILIES:
        D.guard_outer(reader,family,context)
    need(reader.bytes_reserved==D.SELECTED_LIMIT,"whole cached priorities never reserve bytes twice")
    late=scope/"unread-after-budget.bin"
    late_fact=C.write_bytes(late,b"x")
    refused=rejection(lambda:reader.read(late),"fixed selected byte bounds",ValueError)
    need("unread-after-budget.bin" not in reader.rows
         and reader.bytes_reserved==D.SELECTED_LIMIT,
         "extra ordinary file is refused and never recorded as completely read")
    tests.append(dict(name="priority-six-whole-files-survive-original64MiB-exhaustion",
        kind="positive-and-rejection",evidence=dict(priority=value,large_files=filler,
        unread_original_fact=late_fact,complete_refusal=refused,
        complete_selected_file_facts=reader.recheck()),
        original_budget_raised=False,unread_file_claimed_whole=False))

    omitted=("public_mean_functional","comparison-b.json")
    scope,files=priority_fixture(D,C,context,output,"priority-explicit-absent-original",omit=omitted)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    value=D.priority_original_evidence(reader,context)
    missing=[row for row in value["comparison_files"] if row["status"]=="MISSING_ORIGINAL_COMPARISON"]
    need(value["whole_comparison_count"]==5 and value["missing_comparison_count"]==1
         and value["all_six_original_comparisons_whole_retained"] is False
         and len(missing)==1 and (missing[0]["key"],missing[0]["name"])==omitted
         and missing[0]["complete_original_file_read"] is False
         and missing[0]["complete_copy_retained"] is False
         and missing[0]["complete_original_file_identity"] is None,
         "absent original has explicit absence and no invented identity or complete read")
    tests.append(dict(name="priority-absent-comparison-remains-explicitly-unread",
        kind="positive",evidence=dict(priority=value,complete_readback=reader.recheck()),
        all_six_original_comparisons_claimed=False))

    malformed=("core_mean","comparison-a.json")
    scope,files=priority_fixture(D,C,context,output,"priority-invalid-complete-JSON",malformed=malformed)
    console=scope/"controlled-priority-console.txt"
    local=dict(context,whole_journal_cache={})
    with console.open("x",encoding="ascii") as sink:
        with contextlib.redirect_stdout(sink):
            report=D.diagnose(local,scope,scope/"stopped-failure-diagnostics")
        sink.flush()
        os.fsync(sink.fileno())
    value=report["priority_original_evidence"]
    invalid=[row for row in value["comparison_files"] if row["status"]=="WHOLE_RAW_RETAINED_JSON_REFUSED"]
    need(len(invalid)==1 and (invalid[0]["key"],invalid[0]["name"])==malformed
         and invalid[0]["complete_original_file_read"] is True
         and invalid[0]["complete_copy_retained"] is True
         and invalid[0]["complete_original_JSON_object_decoded"] is False
         and value["status"]=="PRIORITY_ORIGINAL_EVIDENCE_INCOMPLETE"
         and report["status"]=="PARTIAL_OR_UNAVAILABLE_STOPPED_DIAGNOSTICS"
         and value["complete_errors"][0] in report["diagnostic_errors"]
         and report["qualification_granted"] is False,
         "whole invalid original is preserved and parse refusal cannot become diagnostic PASS")
    original,fact=D.whole(invalid[0]["path"])
    copied,copy_fact=D.whole(invalid[0]["complete_copy"]["path"])
    need(original==copied and fact==invalid[0]["complete_original_file_fact"]
         and copy_fact==invalid[0]["complete_copy"],"all malformed original bytes kept")
    final_raw,final_fact=D.whole(scope/"stopped-failure-diagnostics/report.json")
    need(D.decode(final_raw)==report,"complete partial final report retains priority failure")
    tests.append(dict(name="priority-complete-invalid-JSON-retained-with-failure",
        kind="rejection",evidence=dict(priority=value,final_report=final_fact,
        complete_original=invalid[0]["complete_original_file_fact"],
        complete_saved_raw=invalid[0]["complete_copy"])))

    failed="public_mean_tensor"
    scope,files=priority_fixture(D,C,context,output,"priority-unproven-process-stop",unstopped=failed)
    reader=D.Retained(scope,scope/"stopped-failure-diagnostics")
    value=D.priority_original_evidence(reader,context)
    blocked=[row for row in value["comparison_files"] if row["key"]==failed]
    need(len(blocked)==2 and all(row["status"]=="NOT_READ_WITHOUT_COMPLETE_STOPPED_PROOF"
         and row["complete_original_file_read"] is False
         and row["complete_copy_retained"] is False for row in blocked)
         and value["status"]=="PRIORITY_ORIGINAL_EVIDENCE_INCOMPLETE"
         and value["unread_or_unretained_comparison_count"]==2
         and all(Path(row["path"]).relative_to(scope).as_posix() not in reader.rows for row in blocked),
         "original stopped process-tree guard precedes both comparison reads")
    tests.append(dict(name="priority-unproven-stop-refuses-both-comparison-reads",
        kind="rejection",evidence=dict(priority=value,complete_readback=reader.recheck())))
    need(len(tests)==5,"five complete priority SOURCE controls")
    return tests


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()
         and not output.is_symlink(),"fresh canonical SOURCE output")
    output.mkdir(mode=0o700)
    report=dict(schema=SCHEMA,status="ENTERED",source_only=True,actual_CPython=False,
        actual_file_IO=True,actual_native=False,actual_Torch=False,actual_HIA=False,
        actual_Runtime_constructed=False,actual_Tensor_operations=False,actual_native_Owner=False,
        native_requests_sent=False,numerical_qualification_granted=False,
        old_failure_reclassified=False,controlled_SOURCE_fixtures=True,
        controlled_fixture_files_intentionally_modified=True,
        repository_original_files_modified=False,controls=[],complete_errors=[],
        complete_primary=None,complete_compiled_files=[],complete_compiled_workflow_programs=[],
        actual_consumer_controls=0,actual_unchanged_emitter_controls=0)
    save(output/"source-entered.json",report)
    context=None
    try:
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
             and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and __debug__ and not sys.flags.optimize,"isolated CPython3.12 -I -S -B")
        report["actual_CPython"]=True
        D,C,context=admit(args.repository,args.input,args.input_sha256)
        config=context["config"]
        report["complete_source_input"]=context["fact"]
        report["fixed_limits"]=config["limits"]
        report["complete_compiled_files"]=[pin for pin in config["files"] if pin["path"].endswith(".py")]
        need(len(config["files"])==config["source_contract"]["files"]
             and len(report["complete_compiled_files"])==config["source_contract"]["python_files"],
             "exact complete fixed-input and Python populations")
        manifest_pin=config["workflow_python"]
        need(manifest_pin in config["files"],"complete embedded-program manifest input")
        manifest_raw,unused=whole(context["repository"]/manifest_pin["path"])
        manifest=decode(manifest_raw)
        need(manifest["schema"]=="heptatorch.unified7.stopped-failure.workflow-python.v1"
             and manifest["program_count"]==len(manifest["programs"])
             ==config["source_contract"]["workflow_python_programs"]==2,
             "all actual workflow Python programs are declared")
        workflow_path=context["repository"]/config["workflow_path"]
        workflow_raw,workflow_fact=whole(workflow_path)
        actual_programs=extract_workflow_programs(workflow_raw)
        need(len(actual_programs)==len(manifest["programs"])==2,
             "every actual workflow Python body belongs to the complete manifest")
        for actual,item in zip(actual_programs,manifest["programs"],strict=True):
            body=actual["source"].encode()
            need(actual["source"]==item["source"] and identity(body)==item["identity"],
                 "whole actual workflow body equals the fixed manifest")
            compile(body,"<stopped-source-workflow:"+item["role"]+">","exec",dont_inherit=True,optimize=0)
            report["complete_compiled_workflow_programs"].append(dict(
                role=item["role"],identity=item["identity"],
                start_line=actual["start_line"],end_line=actual["end_line"]))
        report["complete_workflow_file"]=workflow_fact
        report["whole_bound_ancestral_workflow_programs_match_manifest"]=True
        report["complete_bound_ancestral_workflow_path"]=config["workflow_path"]
        report["actual_native_workflow_compilation_requires_separate_complete_layout_gate"]=True
        groups=(
            ("selection",check_selection),("checkpoints",check_checkpoints),
            ("stopped-guards",check_stopped_guards),("file-bounds",check_file_bounds),
            ("complete-consumer",check_complete_consumer),("final-budget",check_final_budget),
            ("priority-originals",check_priority_evidence))
        for label,call in groups:
            try:
                results=call(D,C,context,output)
                for result in results:
                    result.update(status="PASS",controlled_SOURCE_fixture=True,
                                  actual_native=False,actual_Torch=False,
                                  numerical_qualification_granted=False)
                report["controls"].extend(results)
                save(output/"groups"/(label+".json"),source_fixture(
                    dict(status="PASS_CONTROLLED_SOURCE_GROUP",controls=results)))
            except BaseException as error:
                failure=dict(stage=label,type=type(error).__name__,message=str(error),
                             complete_traceback="".join(traceback.format_exception(error)))
                report["complete_errors"].append(failure)
                save(output/"groups"/(label+".json"),source_fixture(
                    dict(status="FAIL_CONTROLLED_SOURCE_GROUP",complete_error=failure)))
        try:
            emitter_parent=output/"emitter"
            emitter_parent.mkdir()
            context["modules"]["emitter"].controls(emitter_parent)
            raw,fact=whole(emitter_parent/"emitter-source-controls/report.json")
            value=decode(raw)
            need(value["status"]=="PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
                 and value["passed_controls"]==2 and value["actual_CPython"] is True
                 and value["actual_file_IO"] is True and value["actual_native"] is False
                 and value["actual_Torch"] is False,"unchanged original emitter controls")
            report["complete_emitter_report"]=value
            report["complete_emitter_report_file"]=fact
            report["actual_unchanged_emitter_controls"]=2
        except BaseException as error:
            report["complete_errors"].append(dict(stage="unchanged-emitter-controls",
                type=type(error).__name__,message=str(error),
                complete_traceback="".join(traceback.format_exception(error))))
        readback=[]
        for row in context["records"]:
            body,fact=D.whole(row["fact"]["path"])
            need(fact==row["fact"] and D.pin_equal(D.identity(body),row["pin"]),
                 "every complete fixed source unchanged after controls")
            readback.append(row)
        need(D.whole(args.input)[1]==context["fact"],"complete input physical readback")
        need(whole(workflow_path)[1]==workflow_fact,"whole current workflow physically unchanged")
        report["complete_fixed_source_readback"]=readback
        report["actual_consumer_controls"]=len(report["controls"])
        names=[row["name"] for row in report["controls"]]
        need(len(names)==len(set(names)),"unique concrete controls")
        report["actual_original_EventJournal_writer"]=all(name in names for name in (
            "equal-complete-owner-and-later-journal","later-unfinished-original-journal-record",
            "complete-consumer-four-families-twelve-controlled-suites"))
        report["fixed_six_PASS_observations_are_separate"]=(
            "six-PASS-index-pairs-remain-observations-not-failures" in names
            and "complete-consumer-four-families-twelve-controlled-suites" in names)
        report["real_final_output_reservation_exercised"]=(
            "real-nonfinal-ceiling-reserves-full16MiB-report-and-index" in names)
        need(config["source_contract"]["original_consumer_controls"]==ORIGINAL_CONTROL_COUNT
             and config["source_contract"]["priority_controls"]==PRIORITY_CONTROL_COUNT
             and names[-PRIORITY_CONTROL_COUNT:]==PRIORITY_CONTROL_NAMES
             and len(names[:-PRIORITY_CONTROL_COUNT])==ORIGINAL_CONTROL_COUNT,
             "complete original28 and additional5 priority controls remain distinct")
        report["actual_original_consumer_controls"]=ORIGINAL_CONTROL_COUNT
        report["actual_priority_controls"]=PRIORITY_CONTROL_COUNT
        report["complete_original_control_names"]=names[:-PRIORITY_CONTROL_COUNT]
        report["complete_priority_control_names"]=names[-PRIORITY_CONTROL_COUNT:]
        need(report["actual_consumer_controls"]==CONTROL_COUNT
             and report["actual_unchanged_emitter_controls"]==EMITTER_CONTROL_COUNT
             and not report["complete_errors"],"every concrete SOURCE control passed")
        report["status"]=PASS
    except BaseException as error:
        report["status"]="FAIL_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS"
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
                                        complete_traceback="".join(traceback.format_exception(error)))
    final=save(output/"source-report.json",report)
    need(decode(whole(final["path"])[0])==report,"complete final SOURCE report readback")
    print(json.dumps(dict(schema=SCHEMA,status=report["status"],source_only=True,
        consumer_controls=report["actual_consumer_controls"],
        unchanged_emitter_controls=report["actual_unchanged_emitter_controls"],
        actual_native=False,actual_Torch=False,numerical_qualification_granted=False),sort_keys=True),
        flush=True)
    if report["status"]!=PASS:
        raise RuntimeError("stopped diagnostic SOURCE controls failed; complete source-report.json retained")


if __name__=="__main__":
    main()
