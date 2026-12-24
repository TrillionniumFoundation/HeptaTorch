#!/usr/bin/env python3
"""Whole stopped-file failure diagnostics; never execute Tensor operations."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

SCHEMA = "heptatorch.unified7.stopped-failure-diagnostics.v1"
INPUT_SCHEMA = "heptatorch.unified7.stopped-failure-input.v1"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
MEMBER_LIMIT, SELECTED_LIMIT, OUTPUT_LIMIT = 16<<20, 64<<20, 96<<20
FINAL_INDEX_LIMIT = 256<<10
FINAL_RESERVED = MEMBER_LIMIT + FINAL_INDEX_LIMIT
FAMILIES = (
 ("core_mean","mean","mean/qualification","mean/collector-supervision","union_mean"),
 ("public_mean_tensor","public","public-collectors-source/mean/qualification-tensor",
  "public-collectors-source/mean/supervision-tensor","f64_mean_order_union_public_mean"),
 ("public_mean_functional","public","public-collectors-source/mean/qualification-functional",
  "public-collectors-source/mean/supervision-functional","f64_mean_order_union_public_mean"),
 ("arg164_scalar29","scalar","reduction-collectors-source/arg/qualification",
  "reduction-collectors-source/arg/collector-supervision","public4019_arg164_scalar29"))


def need(ok, label):
    if not ok:
        raise ValueError("stopped failure diagnostics: "+label)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())


def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"duplicate JSON field")
            result[key]=value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)


def pin_equal(got, wanted):
    need(type(wanted) is dict and {"bytes","sha256"}<=set(wanted),"complete identity")
    return all(got.get(k)==wanted[k] for k in ("bytes","sha256")) and (
        "blob_sha" not in wanted or got["blob_sha"]==wanted["blob_sha"])


def whole(path, limit=MEMBER_LIMIT):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and 0<=before.st_size<=limit,"canonical bounded single-link file")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,k)==getattr(opened,k) for k in FIELDS),"opened physical identity")
        raw=stream.read(before.st_size+1)
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k)==getattr(final,k)
         for k in FIELDS),"complete EOF and unchanged physical file")
    return raw,dict(path=str(path),identity=identity(raw),physical={k:getattr(final,k) for k in FIELDS})


def fact_equal(got,wanted):
    return got["path"]==wanted["path"] and got["physical"]==wanted["physical"] and (
        pin_equal(got["identity"],wanted["identity"]))


def relative(root,name):
    part=PurePosixPath(name)
    need(type(name) is str and name and str(part)==name and not part.is_absolute()
         and ".." not in part.parts and "\\" not in name,"normalized relative path")
    return Path(root)/name


def error_record(error):
    return dict(type=type(error).__name__,message=str(error),
                traceback="".join(traceback.format_exception(error)))


class Retained:
    def __init__(self,scope,output):
        self.scope,self.output=Path(scope).absolute(),Path(output).absolute()
        need(self.scope.resolve(strict=True)==self.scope and self.scope.is_dir(),"canonical stopped scope")
        need(self.output==self.scope/"stopped-failure-diagnostics" and not self.output.exists()
             and not self.output.is_symlink(),"fresh separate diagnostics directory")
        self.output.mkdir()
        self.rows,self.bytes_reserved,self.output_bytes={},0,0

    def save(self,name,raw,*,final=False):
        need(type(raw) is bytes and len(raw)<=MEMBER_LIMIT,"complete bounded output")
        need(final == (name in ("report.json","console-index.json")),
             "only the two explicit final outputs use the reserved budget")
        if name=="console-index.json":
            need(len(raw)<=FINAL_INDEX_LIMIT,"bounded complete final console index")
        ceiling=OUTPUT_LIMIT if final else OUTPUT_LIMIT-FINAL_RESERVED
        target=relative(self.output,name)
        need(not target.exists() and not target.is_symlink()
             and self.output_bytes+len(raw)<=ceiling,"fresh bounded total output with final reservation")
        self.output_bytes+=len(raw)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            need(stream.write(raw)==len(raw),"write all output bytes")
            stream.flush()
            os.fsync(stream.fileno())
        actual,fact=whole(target)
        need(actual==raw,"whole saved output readback")
        return fact

    def read(self,path,expected=None):
        path=Path(path).absolute()
        name=path.relative_to(self.scope).as_posix()
        need(path!=self.output and self.output not in path.parents,"no diagnostic input recursion")
        if name in self.rows:
            row=self.rows[name]
            raw,fact=whole(path)
            need(fact==row["original"],"previous original still physically identical")
        else:
            before=path.lstat()
            need(0<=before.st_size<=MEMBER_LIMIT
                 and self.bytes_reserved+before.st_size<=SELECTED_LIMIT,"fixed selected byte bounds")
            self.bytes_reserved+=before.st_size
            raw,fact=whole(path)
            copied=self.save("raw/"+name,raw)
            self.rows[name]=dict(relative_path=name,original=fact,complete_copy=copied)
        if expected is not None:
            need(fact_equal(fact,expected),"complete original saved fact")
        return raw,fact

    def optional(self,path):
        path=Path(path)
        return None if not path.exists() and not path.is_symlink() else self.read(path)

    def recheck(self):
        for name,row in self.rows.items():
            raw,fact=whole(self.scope/name)
            copied,copied_fact=whole(row["complete_copy"]["path"])
            need(fact==row["original"] and copied_fact==row["complete_copy"] and copied==raw,
                 "all whole original files and complete copies remain unchanged")
        return list(self.rows.values())


def load_sources(repository,input_path,input_sha256):
    repository=Path(repository).absolute()
    need(repository.resolve(strict=True)==repository,"canonical source checkout")
    raw,fact=whole(Path(input_path).absolute())
    need(fact["identity"]["sha256"]==input_sha256,"explicit whole input hash")
    config=decode(raw)
    need(config["schema"]==INPUT_SCHEMA and config["families"]==[list(x) for x in FAMILIES]
         and config["limits"]==dict(member=MEMBER_LIMIT,selected=SELECTED_LIMIT,
             output=OUTPUT_LIMIT,console=2<<20,reserved_final_report=MEMBER_LIMIT,
             reserved_final_console_index=FINAL_INDEX_LIMIT),"fixed diagnostic contract")
    records,bodies=[],{}
    for pin in config["files"]:
        need(pin["path"] not in bodies,"unique fixed source path")
        body,saved=whole(relative(repository,pin["path"]))
        need(pin_equal(saved["identity"],pin),"whole source identity")
        if pin["path"].endswith(".py"):
            compile(body,str(relative(repository,pin["path"])),"exec",dont_inherit=True,optimize=0)
        records.append(dict(pin=pin,fact=saved))
        bodies[pin["path"]]=body
    need(relative(repository,config["program"]["path"])==Path(__file__).resolve(strict=True)
         and config["program"] in config["files"],"complete current program")
    need(set(config["collectors"])=={x[0] for x in FAMILIES},"exact four fixed collector bindings")
    for key,kind,collection,outer,selected_key in FAMILIES:
        selected=config["collectors"][key]
        need(set(selected)=={"key","driver","fixture","fixture_argument","fixture_path_argument"}
             and selected["key"]==selected_key
             and selected["driver"] in config["files"] and selected["fixture"] in config["files"]
             and type(selected["fixture_argument"]) is str and selected["fixture_argument"].startswith("--"),
             "complete selected driver and fixture are whole fixed source inputs")
    modules={}
    for role in ("journal","emitter"):
        pin=config["roles"][role]
        need(pin in config["files"],"whole bound helper")
        module=types.ModuleType("stopped_failure_"+role)
        module.__file__=str(relative(repository,pin["path"]))
        exec(compile(bodies[pin["path"]],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
        modules[role]=module
    modules["emitter"].PREFIX="HEPTATORCH-STOPPED-FAILURES"
    plans={key:decode(bodies[pin["path"]]) for key,pin in config["plans"].items()}
    return dict(config=config,fact=fact,repository=repository,records=records,modules=modules,plans=plans)

def guard_outer(reader,family,context):
    key,kind,collection,outer,selected_key=family
    raw,fact=reader.read(reader.scope/outer/"outer-receipt.json")
    value=decode(raw)
    need(value["schema"]=="heptatorch.collector.outer-supervision.receipt.v1"
         and value["phase"]=="original-collector" and value["started"] is True
         and value["stream_writer_tree_quiescent"] is True
         and value["running_descendants_after_cleanup"]==[]
         and value["complete_cleanup_errors"]==[]
         and value["complete_original_cleanup_errors"]==[],
         "original writer process tree stopped before diagnostic reads")
    fixed=value["fixed_context"]
    expected=context["config"]["collectors"][key]
    need(fixed["selected_collector"]==expected
         and value["cwd"]==str(context["repository"])
         and fixed["no_original_case_or_guard_changes"] is True,
         "exact source-bound driver, fixture, collector and working directory")
    target=reader.scope/collection
    need(fixed["selected_collector"]["key"]==selected_key
         and fixed["original_collector_output"]==str(target)
         and fixed["original_child_timeouts_seconds"]==[600,600,600]
         and value["fixed_limits"]==dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60),
         "exact selected collector output and unchanged limits")
    argv=fixed["original_argv"]
    need(argv==value["argv"] and argv.count("--output")==1
         and argv[argv.index("--output")+1]==str(target),"complete original output argv")
    need(len(argv)>5 and argv[4]==expected["driver"]["path"]
         and argv.count(expected["fixture_argument"])==1
         and argv[argv.index(expected["fixture_argument"])+1]==expected["fixture"]["sha256"],
         "whole invoked driver and fixture digest match fixed selected pins")
    fixture_path_argument=expected.get("fixture_path_argument")
    if fixture_path_argument is not None:
        need(argv.count(fixture_path_argument)==1
             and argv[argv.index(fixture_path_argument)+1] in (
                 expected["fixture"]["path"],str(relative(context["repository"],expected["fixture"]["path"]))),
             "explicit fixed fixture path")
    seal=value["complete_stream_sealing"]
    need(seal["status"]=="COMPLETE_ORIGINAL_RAW_STREAMS" and seal["complete_error"] is None,
         "original complete stream seal")
    manifest=seal["complete_manifest"]
    saved,unused=reader.read(manifest["fact"]["path"],manifest["fact"])
    need(decode(saved)==manifest["value"],"whole original sealed stream manifest")
    stderr=manifest["value"]["complete_streams"]["stderr"]
    text,text_fact=reader.read(stderr["path"],stderr)
    return dict(complete_outer=value,complete_outer_fact=fact,
                complete_collector_stderr=text.decode("utf-8"),complete_collector_stderr_fact=text_fact)


def case_groups(value,kind,plans):
    if kind=="scalar":
        need(value["schema"]=="heptatorch.public.arg-reduce.scalar-index.actual-suite.v1",
             "original scalar suite schema")
        return (("paired_cases",[x["name"] for x in plans["scalar"]["paired_cases"]]),
                ("native_only_controls",plans["scalar"]["native_only_controls"]))
    if kind=="public":
        need(value["schema"]=="heptatorch.f64.mean-ad.public-entry-suite.v1",
             "original public mean suite schema")
        return (("public_paired",[x["name"] for x in plans["public"]["public_paired"]]),
                ("public_native_only",[x["name"] for x in plans["public"]["public_native_only"]]))
    need(kind=="mean" and value["schema"]=="heptatorch.f64.mean-ad.actual-suite.v1",
         "original core mean suite schema")
    return (("paired",plans["mean"]["expected_case_names"]),
            ("native_only",plans["mean"]["expected_native_only_names"]))


def matches_case(label,name):
    return type(label) is str and (label==name or label.startswith(name+"/") or label.startswith(name+":"))


def select_failure_rows(value,kind,plans,expected_backend=None,expected_form=None):
    need(value.get("backend") in ("native","torch"),"explicit original suite backend")
    if expected_backend is not None:
        need(value["backend"]==expected_backend,"suite belongs to its original child backend")
    if expected_form is not None:
        need(value.get("public_call_form")==expected_form,"suite belongs to its fixed public call form")
    groups=case_groups(value,kind,plans)
    names,selected,populations=set(),[],[]
    for field,expected in groups:
        rows=value[field]
        need(type(rows) is list and len(rows)<=len(expected)
             and [x["name"] for x in rows]==expected[:len(rows)],
             "whole actual case prefix follows unchanged original plan")
        populations.append(dict(field=field,expected=len(expected),present=len(rows),
            statuses=[dict(name=x["name"],status=x["status"]) for x in rows]))
        for index,row in enumerate(rows):
            if row["status"]!="PASS":
                names.add(row["name"])
                selected.append(dict(pointer="/"+field+"/"+str(index),complete_original_row=row))
    errors={key:copy.deepcopy(value[key]) for key in
            ("error","errors","diagnostics","progress_errors") if key in value}
    for item in errors.get("errors",[]):
        for unused,expected in groups:
            names.update(n for n in expected if matches_case(item.get("case"),n))
    # Expected refusal diagnostics are retained above but never mislabeled as failures.
    for item in errors.get("diagnostics",[]):
        label=item.get("name")
        if type(label) is str and label.endswith(("/failed","/native-control-failed")):
            for unused,expected in groups:
                names.update(n for n in expected if matches_case(label,n))
    observed_positive=set()
    if kind=="scalar":
        fixed_positive=[x["name"] for x in plans["scalar"]["paired_cases"] if x["kind"]=="index-positive"]
        need(len(fixed_positive)==6,"the unchanged six positive scalar index cases")
        present={x["name"] for x in value["paired_cases"]}
        observed_positive=set(fixed_positive)&present
    checkpoints=[]
    for index,row in enumerate(value.get("checkpoints",[])):
        label=row.get("case",row.get("name"))
        if any(matches_case(label,n) for n in names|observed_positive):
            checkpoints.append(dict(pointer="/checkpoints/"+str(index),complete_original_row=row))
    result=dict(schema=value["schema"],actual_status=value["status"],actual_backend=value["backend"],
        complete_population_statuses=populations,complete_failed_rows=selected,
        complete_original_errors=errors,selected_checkpoints=checkpoints,
        exact_selected_case_names=sorted(names),
        explicitly_observed_index_positive_cases=sorted(observed_positive),
        positive_observations_are_not_failures=True,numerical_qualification_granted=False)
    if kind=="public":
        original=value.get("complete_original_AD_suite_report")
        result["original_mean_suite"]=(select_failure_rows(original,"mean",plans,expected_backend=expected_backend)
                                       if type(original) is dict else None)
    return result

def verify_checkpoint(reader,context,row,kind):
    record=row["complete_original_row"]
    receipt=record["receipt"] if kind=="scalar" else record["complete_original_checkpoint"]
    raw,unused=reader.read(receipt["receipt_file"]["path"],receipt["receipt_file"])
    need(decode(raw)=={k:v for k,v in receipt.items() if k!="receipt_file"},
         "whole saved checkpoint excludes only its own recursive receipt fact")
    owner=receipt["owner"]
    need(set(owner)=={"pointer","length","live","identity"} and owner["live"]==1,
         "complete original live Owner record")
    owner_raw,owner_fact=reader.read(receipt["owner_file"]["path"],receipt["owner_file"])
    need(len(owner_raw)==owner["length"] and pin_equal(identity(owner_raw),owner["identity"]),
         "complete original Owner bytes and length")
    prefix=receipt["journal_prefix"]
    journal_raw,journal_fact=reader.read(prefix["file"]["path"])
    count=prefix["identity"]["bytes"]
    need(type(count) is int and 0<=count<=len(journal_raw)
         and pin_equal(identity(journal_raw[:count]),prefix["identity"]),
         "exact saved prefix within stopped complete journal")
    # Later events legitimately change the original file's size and times.
    writer=prefix["writer_snapshot"]
    need(writer["identity"]==prefix["identity"] and writer["closed"] is False
         and writer["failed"] is False and writer["open_ordinal"] is None
         and writer["started"]==writer["finished"]
         and writer["records"]==2*writer["finished"]
         and len(journal_raw[:count].splitlines())==writer["records"]
         and (count==0 or journal_raw[:count].endswith(b"\n")),
         "complete committed original checkpoint prefix")
    cache=context.setdefault("whole_journal_cache",{})
    path=journal_fact["path"]
    if path not in cache:
        full=context["modules"]["journal"].read_event_log(path,
            {k:journal_fact["identity"][k] for k in ("bytes","sha256")},require_terminal=False)
        need(full["all_complete_records_read"] is True,"entire original journal chain")
        cache[path]=(journal_fact,full)
    saved_fact,full=cache[path]
    need(saved_fact==journal_fact,"same complete stopped journal for every checkpoint")
    return dict(pointer=row["pointer"],complete_original_receipt=receipt,
        complete_owner_fact=owner_fact,whole_stopped_journal_fact=journal_fact,
        original_prefix_records=writer["records"],original_finished_requests=writer["finished"],
        whole_stopped_journal_records=full["records"],whole_stopped_open_ordinal=full["open_ordinal"])


def scalar_index_pairs(reader,context,evidence):
    grouped={}
    for item in evidence:
        side,checked=item["side"],item["evidence"]
        receipt=checked["complete_original_receipt"]
        label=receipt["label"]
        for suffix,which in (("/before-index","before"),("/after-index","after")):
            if label.endswith(suffix):
                key=(side,label[:-len(suffix)])
                need(which not in grouped.setdefault(key,{}),"unique original index checkpoint")
                grouped[key][which]=checked
    pairs=[]
    for (side,name),members in grouped.items():
        if set(members)!={"before","after"}:
            pairs.append(dict(side=side,name=name,status="INCOMPLETE_ORIGINAL_CHECKPOINT_PAIR",
                              complete_available_checkpoints=members))
            continue
        before,after=members["before"],members["after"]
        b,a=before["complete_original_receipt"],after["complete_original_receipt"]
        need(before["whole_stopped_journal_fact"]==after["whole_stopped_journal_fact"]
             and before["original_finished_requests"]<=after["original_finished_requests"],
             "same whole journal and ordered original index checkpoints")
        rb,unused=reader.read(b["owner_file"]["path"],b["owner_file"])
        ra,unused=reader.read(a["owner_file"]["path"],a["owner_file"])
        full=context["whole_journal_cache"][before["whole_stopped_journal_fact"]["path"]][1]
        events=full["complete_request_events"][before["original_finished_requests"]:
                                               after["original_finished_requests"]]
        pairs.append(dict(side=side,name=name,status="COMPLETE_ORIGINAL_INDEX_CHECKPOINT_PAIR",
            before=before,after=after,complete_Owner_bytes_equal=(rb==ra),
            changed_owner_fields={k:dict(before=b["owner"][k],after=a["owner"][k])
                                  for k in b["owner"] if b["owner"][k]!=a["owner"][k]},
            complete_original_requests_between_checkpoints=events,
            raw_frame_correspondence_requalified_here=False,numerical_qualification_granted=False))
    return pairs

def finish_diagnostics(reader,report,roles,emitter):
    raw=encode(report)
    if len(raw)>MEMBER_LIMIT:
        report=dict(schema=SCHEMA,status="FINAL_DIAGNOSTIC_REPORT_EXCEEDED_MEMBER_LIMIT",
            qualification_granted=False,actual_native_execution_by_diagnostic=False,
            original_files_modified=False,complete_derived_report_retained=False,
            unretained_complete_derived_report_identity=identity(raw),
            raw_selected_copies_created=len(reader.rows),selected_bytes_reserved=reader.bytes_reserved,
            original_full_archive_still_required=True,
            retained_family_files=[{k:row[k] for k in ("key","status","complete_diagnostic_file") if k in row}
                                   for row in report["families"]],
            omission="Oversized derived report refused whole; original selected copies and retained family files remain.")
        raw=encode(report)
    need(len(raw)<=MEMBER_LIMIT,"bounded complete final report or explicit refusal report")
    reader.save("report.json",raw,final=True)
    roles=[("complete-stopped-failure-diagnostic-index","report.json"),*roles]
    primary=None
    try:
        emission=emitter.emit_complete_or_index(reader.output,roles,sys.stdout.buffer)
    except BaseException as error:
        primary=error
        emission=dict(schema=SCHEMA,status="CONSOLE_EMISSION_FAILED",
                      complete_error=error_record(error),qualification_granted=False,
                      complete_final_report_retained=True,original_full_archive_still_required=True)
    index_raw=encode(emission)
    if len(index_raw)>FINAL_INDEX_LIMIT:
        index_raw=encode(dict(schema=SCHEMA,status="COMPLETE_CONSOLE_INDEX_EXCEEDED_RESERVED_LIMIT",
            qualification_granted=False,complete_generated_index_retained=False,
            unretained_complete_index_identity=identity(index_raw),
            complete_final_report_retained=True,original_full_archive_still_required=True))
    reader.save("console-index.json",index_raw,final=True)
    if primary is not None:
        raise primary
    return report


def priority_original_evidence(reader,context):
    """Read stopped proofs, original stderr and all six comparisons before suites."""
    evidence=dict(schema="heptatorch.unified7.priority-original-evidence.v1",
        source_only_projection=True,qualification_granted=False,
        actual_native_execution=False,original_comparator_or_failure_changed=False,
        original_selected_byte_limit=SELECTED_LIMIT,
        original_member_byte_limit=MEMBER_LIMIT,
        comparison_population=6,stopped_collector_population=4,
        comparison_files=[],stopped_collectors=[],complete_errors=[],
        console_roles=[],ordinary_suite_or_checkpoint_read=False)
    comparison_roles,stderr_roles=[],[]
    for family in (FAMILIES[0],FAMILIES[1],FAMILIES[2],FAMILIES[3]):
        key,kind,collection,unused,unused_selected=family
        stopped=dict(key=key,status="ENTERED")
        try:
            original=guard_outer(reader,family,context)
            stopped.update(status="WHOLE_STOPPED_PROOF_AND_STDERR_RETAINED",
                complete_outer_fact=original["complete_outer_fact"],
                complete_collector_stderr_fact=original["complete_collector_stderr_fact"])
            stderr_name=Path(original["complete_collector_stderr_fact"]["path"]).relative_to(
                reader.scope).as_posix()
            stderr_copy=reader.rows[stderr_name]["complete_copy"]
            stopped["complete_collector_stderr_copy"]=stderr_copy
            stderr_roles.append(("complete-priority-"+key+"-original-stderr","raw/"+stderr_name))
        except BaseException as error:
            stopped.update(status="STOPPED_PROOF_OR_STDERR_NOT_COMPLETELY_RETAINED",
                           complete_error=error_record(error))
            evidence["complete_errors"].append(dict(stage="priority-stopped-proof-and-stderr",
                key=key,complete_error=stopped["complete_error"]))
        evidence["stopped_collectors"].append(stopped)
        if kind not in ("mean","public"):
            continue
        for name in ("comparison-a.json","comparison-b.json"):
            target=reader.scope/collection/name
            row=dict(key=key,name=name,path=str(target),status="ENTERED",
                complete_original_file_read=False,complete_copy_retained=False,
                numeric_result_reclassified=False)
            if stopped["status"]!="WHOLE_STOPPED_PROOF_AND_STDERR_RETAINED":
                row["status"]="NOT_READ_WITHOUT_COMPLETE_STOPPED_PROOF"
                evidence["comparison_files"].append(row)
                continue
            try:
                saved=reader.optional(target)
                if saved is None:
                    row.update(status="MISSING_ORIGINAL_COMPARISON",
                        complete_original_file_identity=None,
                        no_complete_original_file_available=True)
                else:
                    raw,fact=saved
                    relative_name=target.relative_to(reader.scope).as_posix()
                    copied=reader.rows[relative_name]["complete_copy"]
                    row.update(status="WHOLE_ORIGINAL_COMPARISON_RETAINED",
                        complete_original_file_read=True,complete_copy_retained=True,
                        complete_original_file_identity=fact["identity"],
                        complete_original_file_fact=fact,complete_copy=copied)
                    comparison_roles.append(("complete-priority-"+key+"-"+name.removesuffix(".json"),
                                             "raw/"+relative_name))
                    value=decode(raw)
                    need(type(value) is dict,"complete original comparison JSON object")
                    row["complete_original_JSON_object_decoded"]=True
            except BaseException as error:
                row.update(status=("WHOLE_RAW_RETAINED_JSON_REFUSED" if row["complete_copy_retained"]
                    else "UNREAD_OR_UNRETAINED_ORIGINAL_COMPARISON"),
                    complete_error=error_record(error),complete_original_JSON_object_decoded=False)
                if not row["complete_copy_retained"]:
                    row["complete_original_file_identity"]=None
                evidence["complete_errors"].append(dict(stage="priority-original-comparison",
                    key=key,name=name,path=str(target),complete_error=row["complete_error"]))
            evidence["comparison_files"].append(row)
    need(len(evidence["comparison_files"])==6 and len(evidence["stopped_collectors"])==4,
         "complete six-comparison and four-stopped-collector priority population")
    evidence["whole_comparison_count"]=sum(
        row["complete_original_file_read"] and row["complete_copy_retained"]
        for row in evidence["comparison_files"])
    evidence["missing_comparison_count"]=sum(
        row["status"]=="MISSING_ORIGINAL_COMPARISON" for row in evidence["comparison_files"])
    evidence["unread_or_unretained_comparison_count"]=6-evidence["whole_comparison_count"]-evidence["missing_comparison_count"]
    evidence["all_six_original_comparisons_whole_retained"]=evidence["whole_comparison_count"]==6
    evidence["complete_unique_original_read_order"]=list(reader.rows)
    evidence["selected_bytes_after_priority"]=reader.bytes_reserved
    evidence["console_roles"]=comparison_roles+stderr_roles
    evidence["status"]=("COMPLETE_AVAILABLE_PRIORITY_ORIGINALS_RETAINED" if not evidence["complete_errors"]
        else "PRIORITY_ORIGINAL_EVIDENCE_INCOMPLETE")
    return evidence


def diagnose(context,scope,output):
    reader=Retained(scope,output)
    report=dict(schema=SCHEMA,status="ENTERED",actual_file_IO=True,
        actual_native_execution_by_diagnostic=False,actual_Torch_execution_by_diagnostic=False,
        native_requests_sent=False,original_files_modified=False,
        original_numeric_or_Owner_assertions_modified=False,qualification_granted=False,
        diagnostic_projection_only=True,original_full_archive_still_required=True,
        complete_source_input=context["fact"],limits=context["config"]["limits"],
        families=[],diagnostic_errors=[])
    priority=priority_original_evidence(reader,context)
    report["priority_original_evidence"]=priority
    report["diagnostic_errors"].extend(priority["complete_errors"])
    roles=list(priority["console_roles"])
    # Complete comparisons and original stderr are already retained under the same budget.
    for family in (FAMILIES[3],FAMILIES[1],FAMILIES[2],FAMILIES[0]):
        key,kind,collection,unused,selected_key=family
        result=dict(key=key,status="ENTERED",suites=[],comparison_reports=[],
                    checkpoint_evidence=[],errors=[],qualification_granted=False)
        try:
            result["stopped_original_collector"]=guard_outer(reader,family,context)
            root=reader.scope/collection
            for side in ("native-a","native-b","torch"):
                try:
                    child=root/"children"/side
                    native=side!="torch"
                    suite_root=child/"scalar-index29" if kind=="scalar" else child
                    progress=suite_root/("native-adapter/suite-progress.json" if native
                        else ("torch-api/suite-progress.json" if kind=="scalar" else "suite-progress.json"))
                    choices=[]
                    for path in (suite_root/"suite-report.json",progress):
                        try:
                            saved=reader.optional(path)
                            if saved is not None:
                                raw,fact=saved
                                value=decode(raw)
                                selection=select_failure_rows(value,kind,context["plans"],
                                    expected_backend="native" if native else "torch",
                                    expected_form=key.removeprefix("public_mean_") if kind=="public" else None)
                                choices.append(dict(path=str(path),complete_original_file_fact=fact,
                                                    selection=selection))
                        except BaseException as error:
                            result["errors"].append(dict(stage="complete-suite-file",side=side,
                                path=str(path),complete_error=error_record(error)))
                    need(choices,"whole original suite or retained progress exists for "+side)
                    result["suites"].append(dict(side=side,complete_read_reports=choices))
                    if not native:
                        continue
                    chosen=choices[0]["selection"]
                    checkpoints=[(kind,x) for x in chosen["selected_checkpoints"]]
                    if kind=="public" and chosen["original_mean_suite"] is not None:
                        checkpoints += [("mean",x) for x in chosen["original_mean_suite"]["selected_checkpoints"]]
                    for checkpoint_kind,row in checkpoints:
                        try:
                            checked=verify_checkpoint(reader,context,row,checkpoint_kind)
                            result["checkpoint_evidence"].append(dict(side=side,evidence=checked))
                        except BaseException as error:
                            result["errors"].append(dict(stage="whole-selected-checkpoint",side=side,
                                pointer=row["pointer"],complete_error=error_record(error)))
                    if checkpoints:
                        transport=child/"original-runtime"/"session"
                        for name in ("requests.frames.bin","responses.frames.bin","transport.json"):
                            try:
                                reader.read(transport/name)
                            except BaseException as error:
                                result["errors"].append(dict(stage="whole-original-session-file",
                                    side=side,name=name,complete_error=error_record(error)))
                except BaseException as error:
                    result["errors"].append(dict(stage="child",side=side,complete_error=error_record(error)))
            if kind in ("mean","public"):
                for name in ("comparison-a.json","comparison-b.json"):
                    try:
                        saved=reader.optional(root/name)
                        if saved is not None:
                            raw,fact=saved
                            result["comparison_reports"].append(dict(name=name,
                                complete_original_file_fact=fact,complete_original_report=decode(raw)))
                    except BaseException as error:
                        result["errors"].append(dict(stage="original-comparison-file",
                            name=name,complete_error=error_record(error)))
            if kind=="scalar":
                result["complete_original_index_pairs"]=scalar_index_pairs(
                    reader,context,result["checkpoint_evidence"])
            result["status"]="COMPLETE_SELECTED_STOPPED_DIAGNOSTICS" if not result["errors"] else "PARTIAL_DIAGNOSTICS"
        except BaseException as error:
            result["status"]="DIAGNOSTIC_RETENTION_FAILED"
            result["errors"].append(dict(stage="family",complete_error=error_record(error)))
        try:
            path="families/"+key+".json"
            fact=reader.save(path,encode(result))
            roles.append(("complete-"+key+"-stopped-diagnostics",path))
            report["families"].append(dict(key=key,status=result["status"],
                complete_diagnostic_file=fact,retention_errors=len(result["errors"]),
                observed_failed_cases=[dict(side=suite["side"],
                    reports=[dict(path=item["path"],names=item["selection"]["exact_selected_case_names"])
                             for item in suite["complete_read_reports"]]) for suite in result["suites"]]))
        except BaseException as error:
            report["families"].append(dict(key=key,status="DIAGNOSTIC_OUTPUT_NOT_RETAINED"))
            report["diagnostic_errors"].append(dict(stage="family-output",key=key,
                                                   complete_error=error_record(error)))
    try:
        report["complete_selected_originals_and_copies"]=reader.recheck()
        for row in context["records"]:
            unused,fact=whole(row["fact"]["path"])
            need(fact==row["fact"],"every whole fixed source remains unchanged")
        report["complete_source_readback"]=context["records"]
    except BaseException as error:
        report["diagnostic_errors"].append(dict(stage="whole-input-readback",complete_error=error_record(error)))
        report["complete_selected_originals_and_copies"]=list(reader.rows.values())
    report["selected_bytes_reserved"]=reader.bytes_reserved
    report["complete_selected_file_count"]=len(reader.rows)
    report["status"]=("COMPLETE_SELECTED_STOPPED_DIAGNOSTICS" if not report["diagnostic_errors"]
        and all(x["status"]=="COMPLETE_SELECTED_STOPPED_DIAGNOSTICS" for x in report["families"])
        else "PARTIAL_OR_UNAVAILABLE_STOPPED_DIAGNOSTICS")
    return finish_diagnostics(reader,report,roles,context["modules"]["emitter"])


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,
         "isolated CPython3.12 -I -S -B")
    context=load_sources(args.repository,args.input,args.input_sha256)
    diagnose(context,args.scope,args.output)


if __name__=="__main__":
    main()
