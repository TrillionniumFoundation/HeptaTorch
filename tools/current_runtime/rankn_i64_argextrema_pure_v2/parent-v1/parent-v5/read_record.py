#!/usr/bin/env python3
"""Full independent recorded replay of all135318 fixed I64 axes cases."""
import argparse,ast,difflib,hashlib,importlib.util,json,math,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRODUCER=HERE.with_name("rankn_i64_dims_reduce_qualification_v3")
PRODUCER_CONTRACT="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef"
PREVIOUS_PURE_CONTRACT="1155d57028ce147b31575ddb7867067dff8c19a9b2b713b09cbd4825a1491e4d"
PREVIOUS_PAGE_PURE_CONTRACT="08460beceade49b0ba545b8ec46cb05d5cc3f130db0985911c057d0278df72c7"
PREVIOUS_PAGINATION_PURE_CONTRACT="478eb731791ff9bc8709fe551dd2b8e632258950fb3a04b9cc3cc7f886c146da"
PRODUCER_ADMIT="c08b6b4151e7ad7f006240b412d672b08bbd5d9fe4bbc00a7a338c0d86910717"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
    with Path(path).open("x")as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name,pin=None):
    raw=Path(path).read_bytes();need(pin is None or sha(raw)==pin,"full source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def recover_page_binding(previous,current,migration):
    need(type(previous)is dict and type(current)is dict and type(migration)is dict,
         "complete page-binding source records")
    need(migration["schema"]=="heptatorch.dims152.pure-v3-page-binding-inverse.v1"
         and migration["before_contract_sha256"]==PREVIOUS_PURE_CONTRACT
         and migration["producer_before_sha256"]=="bbd88a1817d88b289c52733a7c0da1da1d0d7a7c5b8c9908cd4908efcce5523a"
         and migration["producer_after_sha256"]==PRODUCER_CONTRACT,
         "exact prior and current pure/producer source identities")
    need(set(current)==set(previous["local_inputs"]),"every complete prior pure source present")
    expected={"read_record.py","source_controls.py","README.md","producer-source-contract.json","framework-derivation.json"}
    need(set(migration["edits"])==expected,"only declared full page-binding source changes")
    recovered={}
    for name,row in previous["local_inputs"].items():
        now=current[name]
        need(type(now)is str,"complete UTF8 source text")
        if name in migration["edits"]:
            edit=migration["edits"][name]
            need(set(edit)=={"before_sha256","after_sha256","before_bytes","after_bytes","mode","ndiff"}
                 and edit["before_sha256"]==row["sha256"]and edit["before_bytes"]==row["bytes"]
                 and edit["mode"]==row["mode"]and sha(now.encode())==edit["after_sha256"]
                 and len(now.encode())==edit["after_bytes"],"exact complete changed-source pins")
            prior="".join(difflib.restore(edit["ndiff"],1))
            need("".join(difflib.restore(edit["ndiff"],2))==now and prior!=now,
                 "whole v2/v3 page-binding bidirectional inverse")
        else:prior=now
        need(sha(prior.encode())==row["sha256"]and len(prior.encode())==row["bytes"],
             "every complete original v2 source recovered")
        recovered[name]=prior
    return recovered

def recover_pagination_binding(previous,current,migration):
    need(type(previous)is dict and type(current)is dict and type(migration)is dict,
         "complete pagination source records")
    need(migration["schema"]=="heptatorch.dims152.pure-v4-pagination-inverse.v1"
         and migration["before_contract_sha256"]==PREVIOUS_PAGE_PURE_CONTRACT
         and migration["producer_contract_sha256"]==PRODUCER_CONTRACT,
         "exact prior pure and unchanged producer identity")
    need(set(current)==set(previous["local_inputs"]),"every prior v3 source present")
    expected={"read_record.py","source_controls.py","README.md","evidence.py","framework-derivation.json"}
    need(set(migration["edits"])==expected,"only explicit full pagination/source derivation changes")
    recovered={}
    for name,row in previous["local_inputs"].items():
        now=current[name];need(type(now)is str,"complete UTF8 source text")
        if name in migration["edits"]:
            edit=migration["edits"][name]
            need(set(edit)=={"before_sha256","after_sha256","before_bytes","after_bytes","mode","ndiff"}
                 and edit["before_sha256"]==row["sha256"]and edit["before_bytes"]==row["bytes"]
                 and edit["mode"]==row["mode"]and sha(now.encode())==edit["after_sha256"]
                 and len(now.encode())==edit["after_bytes"],"whole v4 changed-file identity")
            prior="".join(difflib.restore(edit["ndiff"],1))
            need("".join(difflib.restore(edit["ndiff"],2))==now and prior!=now,"whole v3/v4 bidirectional inverse")
        else:prior=now
        need(sha(prior.encode())==row["sha256"]and len(prior.encode())==row["bytes"],
             "every original complete v3 file recovered")
        recovered[name]=prior
    return recovered

def recover_transport_binding(previous,current,migration):
    need(type(previous)is dict and type(current)is dict and type(migration)is dict,
         "complete exact-transport source records")
    need(migration["schema"]=="heptatorch.dims152.pure-v5-transport-inverse.v1"
         and migration["before_contract_sha256"]==PREVIOUS_PAGINATION_PURE_CONTRACT
         and migration["producer_contract_sha256"]==PRODUCER_CONTRACT,
         "complete prior pure/current producer identity")
    need(set(current)==set(previous["local_inputs"]),"every complete v4 source retained")
    need(set(migration["edits"])=={"read_record.py","source_controls.py","README.md","framework-derivation.json"},
         "only declared source transport-binding changes")
    recovered={}
    for name,row in previous["local_inputs"].items():
        now=current[name];need(type(now)is str,"complete UTF8 source")
        if name in migration["edits"]:
            edit=migration["edits"][name]
            need(set(edit)=={"before_sha256","after_sha256","before_bytes","after_bytes","mode","ndiff"}
                 and edit["before_sha256"]==row["sha256"]and edit["before_bytes"]==row["bytes"]
                 and edit["mode"]==row["mode"]and sha(now.encode())==edit["after_sha256"]
                 and len(now.encode())==edit["after_bytes"],"exact complete changed source pins")
            prior="".join(difflib.restore(edit["ndiff"],1))
            need("".join(difflib.restore(edit["ndiff"],2))==now and now!=prior,"full v4/v5 inverse")
        else:prior=now
        need(sha(prior.encode())==row["sha256"]and len(prior.encode())==row["bytes"],
             "every complete original v4 file recovered")
        recovered[name]=prior
    return recovered

def verify_sources(expected):
    raw=(HERE/"source-contract.json").read_bytes();need(sha(raw)==expected,"explicit immutable pure-source contract")
    c=json.loads(raw)
    need(c["schema"]=="heptatorch.rankn-i64-dims1409.pure-contract.v1"
         and c["producer_contract_sha256"]==PRODUCER_CONTRACT
         and c["cases"]==135318 and c["geometries"]==1045 and c["success"]==83672
         and c["rejected"]==51646 and c["protocol_refusals"]==117 and c["late_failure_transactions"]==8
         and c["native_executed_by_reader"]is False and c["requires_actual_successful_native_job"]is True,
         "whole fixed pure contract and no execution transfer")
    need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
         ==set(c["local_inputs"])|{"source-contract.json"},"exact complete pure source census")
    for name,row in c["local_inputs"].items():
        data=(HERE/name).read_bytes();need(len(data)==row["bytes"] and sha(data)==row["sha256"]\
             and (HERE/name).stat().st_mode&0o7777==row["mode"],"whole pure input "+name)
    need(sha((HERE/"producer-source-contract.json").read_bytes())==PRODUCER_CONTRACT,"complete actual producer contract")
    deriv=json.loads((HERE/"framework-derivation.json").read_bytes())
    for name,item in deriv["full_file_inverses"].items():
        before=(HERE/item["before_path"]).read_text();after=(HERE/name).read_text()
        need(sha(before.encode())==item["before_sha256"] and sha(after.encode())==item["after_sha256"],
             "complete frozen before and new after source")
        delta=item["ndiff"]
        need("".join(difflib.restore(delta,1))==before and "".join(difflib.restore(delta,2))==after,
             "whole original framework and new source bidirectional inverse")
    old=(HERE/"origins/physical_replay.py").read_text();new=(HERE/"evidence.py").read_text()
    def body(text,name):
        node=next(x for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)and x.name==name)
        return ast.get_source_segment(text,node)
    for name in deriv["preserved_complete_functions"]:
        need(body(old,name)==body(new,name),"whole frozen evidence I/O function: "+name)
    transport_previous_raw=(HERE/"origins/pure-v4-source-contract.json").read_bytes()
    need(sha(transport_previous_raw)==PREVIOUS_PAGINATION_PURE_CONTRACT,"complete frozen v4 source contract")
    transport_previous=json.loads(transport_previous_raw)
    transport_migration=json.loads((HERE/"transport-binding-derivation.json").read_bytes())
    transport_current={name:(HERE/name).read_text()for name in transport_previous["local_inputs"]}
    v4_sources=recover_transport_binding(transport_previous,transport_current,transport_migration)
    need(all(c["local_inputs"][name]["mode"]==row["mode"]for name,row in transport_previous["local_inputs"].items()),
         "all original v4 modes retained")
    pagination_previous_raw=v4_sources["origins/pure-v3-source-contract.json"].encode()
    need(sha(pagination_previous_raw)==PREVIOUS_PAGE_PURE_CONTRACT,"complete frozen v3 source contract")
    pagination_previous=json.loads(pagination_previous_raw)
    pagination_migration=json.loads(v4_sources["pagination-derivation.json"])
    pagination_current={name:v4_sources[name]for name in pagination_previous["local_inputs"]}
    v3_sources=recover_pagination_binding(pagination_previous,pagination_current,pagination_migration)
    need(all(c["local_inputs"][name]["mode"]==row["mode"]for name,row in pagination_previous["local_inputs"].items()),
         "every v3 source mode unchanged")
    previous_raw=v3_sources["origins/pure-v2-source-contract.json"].encode()
    need(sha(previous_raw)==PREVIOUS_PURE_CONTRACT,"complete frozen v2 source contract")
    previous=json.loads(previous_raw)
    page_migration=json.loads(v3_sources["page-binding-derivation.json"])
    current={name:v3_sources[name]for name in previous["local_inputs"]}
    prior_sources=recover_page_binding(previous,current,page_migration)
    need(all(c["local_inputs"][name]["mode"]==row["mode"]for name,row in previous["local_inputs"].items()),
         "all original v2 source modes unchanged")
    migration=json.loads(prior_sources["authority-adapter-derivation.json"])
    old_contract=json.loads(prior_sources["origins/pure-v1-source-contract.json"])
    need(sha(prior_sources["origins/pure-v1-source-contract.json"].encode())==migration["before_contract_sha256"],
         "whole frozen v1 contract")
    for name,row in old_contract["local_inputs"].items():
        now=prior_sources[name]
        if name in migration["edits"]:
            edit=migration["edits"][name]
            prior="".join(difflib.restore(edit["ndiff"],1))
            need("".join(difflib.restore(edit["ndiff"],2))==now and sha(now.encode())==edit["after_sha256"],
                 "complete v2 authority adapter forward inverse")
        else:prior=now
        need(sha(prior.encode())==row["sha256"] and len(prior.encode())==row["bytes"],
             "every complete original v1 source recovered")
    return c
def execution_guard(event,args):
    denied=("subprocess.","socket.","ctypes.","os.exec","os.spawn","os.posix_spawn")
    if event in("os.fork","os.forkpty","os.system")or event.startswith(denied):
        raise AssertionError("pure replay forbids process/network/foreign execution: "+event)
    if event=="import"and str(args[0]).split(".")[0]=="torch":
        raise AssertionError("pure replay never imports Torch")
    if event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):
        p=os.fsdecode(args[0]);need(not(p=="/proc"or p.startswith("/proc/")),"pure replay never reads process memory")

def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site no-pyc assertions-enabled interpreter")
    need(a.record.is_dir()and not a.output.exists()and a.output!=a.record and a.record not in a.output.parents,
         "separate new pure output")
    contract=verify_sources(a.expected_contract_sha256)
    replay=load(HERE/"replay.py","dims152_complete_recorded_sessions",contract["local_inputs"]["replay.py"]["sha256"])
    E=replay.E
    sys.addaudithook(execution_guard)
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="source-and-reference"
    try:
        admit=load(PRODUCER/"admit.py","dims152_pure_original_admit",PRODUCER_ADMIT)
        profile,ledger,pc=admit.admit(PRODUCER_CONTRACT)
        reference,recipes,expected=admit.reference_binding(pc,ledger)
        gate=admit.module(PRODUCER/"gate.py","dims152_pure_original_gate",pc["local_inputs"]["gate.py"]["sha256"],ledger)
        native=gate.native;wire,observe=native.framework()
        record_report=E.jsonfile(a.record/"report.json",a.expected_native_report_sha256)
        authority=E.verify_finished_native_authority(a.authority,a.expected_authority_sha256,a.expected_native_job_id,
                     record_report,a.record,PRODUCER,PRODUCER_CONTRACT,admit.NATIVE)
        catalog=E.jsonfile(a.record/"records.json",record_report["records_sha256"])
        need(set(catalog)=={"schema","files"}and catalog["schema"]=="heptatorch.rankn-i64-dims1409.complete-record-census.v1",
             "whole original pre-report evidence census")
        census=catalog["files"];need(type(census)is dict and len(census)==record_report["record_files"],"all original members")
        for name,row in census.items():E.inside(a.record,name);E.validate_file_record(row)
        transport=load(HERE/"transport.py","dims152_exact_H_transport",contract["local_inputs"]["transport.py"]["sha256"])
        transport_manifest=E.jsonfile(HERE/"h-transport-metadata.json",contract["local_inputs"]["h-transport-metadata.json"]["sha256"])
        transport_binding,transport_identity=transport.bind(a.record,a.authority,transport_manifest,
          a.expected_native_job_id,a.expected_native_report_sha256,a.expected_authority_sha256,set(census))
        transport_names={transport_binding["path"]}
        names=set(census)|{"records.json","report.json"}|transport_names
        if a.record in a.authority.parents:names.add(a.authority.relative_to(a.record).as_posix())
        need(E.file_census(a.record)==names,"no omitted or unbound native artifact or transport entry")
        def bound(name):
            need(name in census,"root record bound")
            row=census[name];path=E.inside(a.record,name);raw=E.read(path,row["sha256"])
            E.compare_file_record(E.FILES[str(path)],row);return raw
        need(json.loads(bound("source-proof.json"))==E.json_roundtrip(profile),"whole fresh source/build proof")
        need(json.loads(bound("reference-binding.json"))==E.json_roundtrip(reference),"whole fixed reference provenance")
        before=json.loads(bound("inputs-before.json"));after=json.loads(bound("inputs-after.json"))
        need(before==after and set(before)==set(ledger),"all original inputs unchanged and full fresh domain")
        for path,row in before.items():
            E.validate_file_record(row)
            need({k:row[k]for k in("bytes","sha256","mode")}=={k:ledger[path][k]for k in("bytes","sha256","mode")},
                 "all actual source/reference bytes and modes equal fresh bound inputs")
        processes=json.loads(bound("native-processes.json"))
        need(set(processes)=={"schema","processes"}and processes["schema"]=="heptatorch.rankn-i64-dims1409.native-processes.v1",
             "whole process table schema")
        process_rows=processes["processes"]
        need(type(process_rows)is list and len(process_rows)==1046
             and [r["name"]for r in process_rows]==["geometry-%04d"%i for i in range(1045)]+["protocol-controls"],
             "exact1045 numerical children followed by protocol child")
        owner_manifest=json.loads(bound("owner-manifest.json"))
        need(set(owner_manifest)=={"schema","objects"}and owner_manifest["schema"]=="heptatorch.rankn-i64-dims1409.complete-owner-manifest.v1",
             "whole complete Owner manifest schema")
        actual_pin=census["actual.jsonl"]
        need(actual_pin["sha256"]==record_report["actual_sha256"],"actual stream bound by report")
        actual=E.iter_jsonline_records(a.record/"actual.jsonl",actual_pin["sha256"],actual_pin["bytes"])
        totals=gate.counters();reconstructed_processes=[];reconstructed_objects=[];last=-1
        def replay_child(row):
            session=replay.ReplaySession(a.record,row,census,admit.NATIVE)
            run=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.record/row["name"],session=session,persist=False)
            return session,run
        def finish_child(session,run,final,geometry_index):
            run.finish();reconstructed_processes.append(session.check_reconstruction(run,final,geometry_index))
            for item in run.owner_objects.values():
                reconstructed_objects.append(dict(item,path=session.row["name"]+"/"+item["file"]))
        for group in admit.reference_groups(expected):
            index=group[0]["spec"]["geometry"]["index"];name="geometry-%04d"%index;stage=name
            need(index==len(reconstructed_processes),"every original geometry exactly once")
            session,run=replay_child(process_rows[index])
            state=gate.begin_geometry(run,group[0],totals)
            for batch in gate.batches(group):
                results=gate.execute_batch(state,run,batch,totals)
                for row in results:
                    need(row["index"]==last+1,"every case remains in original order")
                    row["process"]=name
                    try:raw,observed=next(actual)
                    except StopIteration:raise AssertionError("actual stream truncated before fixed denominator")
                    replay.compare_actual_row(raw,observed,row);last+=1
            final=gate.finish_geometry(state,run,totals);finish_child(session,run,final,index)
            if index%16==0 or index==1044:
                print(json.dumps(dict(stage="pure152",geometries=index+1,cases=totals["cases"],
                                     success=totals["success"],rejected=totals["rejected"])),flush=True)
        try:next(actual)
        except StopIteration:pass
        else:raise AssertionError("extra actual result beyond fixed reference")
        E.compare_file_record(E.FILES[str(a.record/"actual.jsonl")],actual_pin)
        need(last==135317 and totals["cases"]==135318 and totals["geometries"]==1045
             and totals["success"]==83672 and totals["rejected"]==51646
             and totals["output_releases"]==83672 and totals["input_releases"]==1045
             and totals["full_owner_refusals"]==51646 and totals["successful_batches"]==7928
             and totals["by_operation"]==reference["counts"]["by_operation"],"complete original numeric denominator and lifetimes")
        stage="protocol-controls";session,run=replay_child(process_rows[1045])
        final=gate.protocol_controls(run,recipes.geometries(),totals);finish_child(session,run,final,None)
        need(totals["protocol_refusals"]==117 and totals["late_failure_transactions"]==8,"all original protocol/late rollback controls")
        need(E.canonical(dict(schema=processes["schema"],processes=reconstructed_processes))
             ==bound("native-processes.json"),"complete regenerated process manifest")
        need(E.canonical(dict(schema=owner_manifest["schema"],objects=reconstructed_objects))
             ==bound("owner-manifest.json"),"complete regenerated Owner manifest")
        timing=json.loads(bound("timing.json"))
        need(set(timing)=={"seconds"}and type(timing["seconds"])in(int,float)
             and math.isfinite(timing["seconds"])and timing["seconds"]>=0,"separate observed timing only")
        expected_report=dict(schema="heptatorch.rankn-i64-dims1409.native-qualification.v1",
          status="PASS_ALL135318_FIXED_I64_DIMENSIONS_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS",
          source_contract_sha256=PRODUCER_CONTRACT,source_sha256=admit.SOURCE,functions=1409,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=census["source-proof.json"]["sha256"],
          reference_binding_sha256=census["reference-binding.json"]["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          counts=totals,native_processes=len(reconstructed_processes),
          frames=sum(x["frames"]for x in reconstructed_processes),
          owner_observations=sum(x["owner_observations"]for x in reconstructed_processes),
          owner_objects=len(reconstructed_objects),rollback_bytes=sum(x["rollback_bytes"]for x in reconstructed_processes),
          readonly_bytes=sum(x["readonly_bytes"]for x in reconstructed_processes),
          actual_sha256=actual_pin["sha256"],records_sha256=record_report["records_sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False)
        need(record_report==expected_report,"entire native report reconstructed without omitted fields")
        seen={Path(path).relative_to(a.record).as_posix()for path in E.FILES if a.record in Path(path).parents}
        need(seen==names-transport_names and E.file_census(a.record)==names,
             "every original native file read completely; only separately bound H metadata remains")
        final_transport,final_identity=transport.bind(a.record,a.authority,transport_manifest,
          a.expected_native_job_id,a.expected_native_report_sha256,a.expected_authority_sha256,set(census))
        need(final_transport==transport_binding and final_identity==transport_identity,
             "exact reserved transport metadata inode remains unchanged throughout replay")
        for name,row in census.items():E.compare_file_record(E.FILES[str(a.record/name)],row)
        admit.finish_inputs(ledger)
        verify_sources(a.expected_contract_sha256)
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"native-authority-verification.json",authority)
        dump(a.output/"bound-H-transport-metadata.json",dict(entry=transport_binding,stable_physical_identity=transport_identity))
        dump(a.output/"complete-evidence-files.json",E.FILES)
        dump(a.output/"fresh-input-census.json",ledger)
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        report=dict(schema="heptatorch.rankn-i64-dims1409.independent-pure.v1",
          status="PASS_COMPLETE135318_REPLAY_AND_ALL_PHYSICAL_EVIDENCE",
          pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=PRODUCER_CONTRACT,
          source_sha256=admit.SOURCE,functions=1409,build_sha256=admit.BUILD,native_sha256=admit.NATIVE,
          actual_native_job_id=a.expected_native_job_id,actual_native_report_sha256=a.expected_native_report_sha256,
          actual_authority_sha256=a.expected_authority_sha256,reference_observations_sha256=admit.OBS_SHA,
          counts=totals,native_processes=len(reconstructed_processes),frames=expected_report["frames"],
          owner_observations=expected_report["owner_observations"],owner_objects=len(reconstructed_objects),
          rollback_bytes=expected_report["rollback_bytes"],readonly_bytes=expected_report["readonly_bytes"],
          record_files=len(census),out_of_band_H_transport_entries=1,verified_H_transport_metadata=transport_binding,
          all_complete_requests_responses_owners_consumed=True,
          fixed_reference_order_and_whole_report_reconstructed=True,
          all_source_and_record_bytes_modes_unchanged=True,native_executed_here=False,
          subprocess_executed_here=False,Torch_executed_here=False,HIA_interpreter_used=False,
          OOM_qualified=False,full_upstream_contract_qualified=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/"failure.json",dict(status="FAIL_COMPLETE_I64_DIMS_PURE",stage=stage,
          traceback=traceback.format_exc(),original_record_unchanged=True,native_executed_here=False))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--record",type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--authority",type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--expected-native-job-id",required=True)
    p.add_argument("--expected-native-report-sha256",required=True)
    p.add_argument("--expected-authority-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True)
    main(p.parse_args())
