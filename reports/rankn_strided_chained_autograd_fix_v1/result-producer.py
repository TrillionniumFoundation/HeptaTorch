#!/usr/bin/env python3
"""Publish complete fixed 1032 and unchanged 2260 qualification from actual files."""
import argparse,gzip,hashlib,importlib.util,json,sys
from pathlib import Path
SOURCE="140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
ELF="862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80"
POPULATION="6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729"
EMPTY=hashlib.sha256(b"").hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(path):
    path=Path(path);need(path.is_file() and not path.is_symlink(),("regular complete original",str(path)))
    digest=hashlib.sha256();size=0
    with path.open("rb") as stream:
        while True:
            raw=stream.read(1024*1024)
            if not raw:break
            size+=len(raw);digest.update(raw)
    return dict(bytes=size,sha256=digest.hexdigest())
def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--base",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated no-site no-bytecode qualification")
    B=args.base.resolve(strict=True);C3=B/"chain2414-candidate03";C4=B/"chain2414-candidate04-metadata"
    inputs={}
    def read(path):
        path=Path(path);pin=identity(path);value=json.loads(path.read_bytes())
        need(identity(path)==pin,"entire report stable while decoding");inputs[str(path)]=pin;return value
    def checked_process(path,stdout,stderr,expected=0):
        p=read(path)
        code=p.get("exit_code",p.get("returncode"))
        need(code==expected and p.get("stdout_EOF",p.get("stdout_eof")) is True and
             p.get("stderr_EOF",p.get("stderr_eof")) is True and
             not p.get("timed_out",False) and not p.get("cleanup_performed",False),
             ("actual terminating process and both EOF",str(path)))
        need(identity(stdout)==p["stdout"] and identity(stderr)==p["stderr"],"complete original process streams")
        if expected==0:need(p["stderr"]==dict(bytes=0,sha256=EMPTY),"no successful-stage stderr")
        inputs[str(stdout)]=p["stdout"];inputs[str(stderr)]=p["stderr"]
        return dict(path=str(path),identity=inputs[str(Path(path))],**p)
    def census(root,expected):
        root=Path(root)
        actual={p.relative_to(root).as_posix():identity(p) for p in sorted(root.rglob("*")) if p.is_file()}
        need(actual==expected,("complete unchanged source evidence census",str(root)))
        return dict(files=len(actual),bytes=sum(x["bytes"] for x in actual.values()),
                    canonical_sha256=hashlib.sha256(json.dumps(actual,sort_keys=True,separators=(",",":")).encode()).hexdigest())
    gate3=load_module(C3/"source/tests/rankn_strided_chained_autograd_fix_v1/native.py","qualification_original2414_capture")
    gate4=load_module(C4/"source/tests/rankn_strided_chained_autograd_fix_v1/native.py","qualification_corrected2414_record")
    build3=gate3.bind(C3/"paired-v1/native-first/heptatorch",C3/"paired-v1/report.json")
    build4=gate4.bind(C4/"paired-v1/native-first/heptatorch",C4/"paired-v1/report.json")
    for b in (build3,build4):
        need(b["functions"]==2414 and b["source_sha256"]==SOURCE and b["native_sha256"]==ELF,"actual fixed source and machine code")
    metadata=read(C4/"metadata-correction.json")
    need(metadata["status"]=="PASS_PARENT_METADATA_CORRECTED_WITH_IDENTICAL_COMPLETE_HIA" and
         all(metadata[k] is True for k in ("complete_emitter_inverse","entire_aggregate_source_unchanged",
              "entire_generated_HIA_unchanged","entire_nonparent_emission_metadata_unchanged")) and
         metadata["original_execution_records_modified"] is False and metadata["numerical_qualification_transferred"] is False,
         "complete preserved metadata correction and exact source bridge")
    shared_products={}
    for name in ("runtime.hepta","heptatorch"):
        values=[identity(c/"paired-v1"/side/name) for c in (C3,C4) for side in ("native-first","native-second")]
        need(all(v==values[0] for v in values),"all four complete cold products byte-identical")
        shared_products[name]=values[0]
    need(shared_products["runtime.hepta"]["sha256"]==SOURCE and shared_products["heptatorch"]["sha256"]==ELF,"all source and ELF identities")
    actual=B/"actual-reference-v1";actual_top=read(actual/"report.json")
    need(actual_top["status"]=="PASS_COMPLETE1032_ACTUAL_CHAIN_REFERENCE_AND_PRIVATE_CUSTODY" and
         actual_top["cases"]==1032 and actual_top["population_sha256"]==POPULATION and actual_top["inputs_unchanged"] is True,
         "fresh complete1032 actual fixed Torch observation")
    actual_processes={}
    for label in ("environment-before","actual-reference","reference-reader","environment-after"):
        actual_processes[label]=checked_process(actual/(label+".process.json"),actual/(label+".stdout"),actual/(label+".stderr"))
    env_before=read(actual/"environment-before.json");env_after=read(actual/"environment-after.json")
    need(env_before==env_after,"entire original before/after private environment reports")
    need(read(actual/"inputs-before.json")==read(actual/"inputs-after.json"),"whole collector and custody producers unchanged")
    baseline=read(B/"baseline2398-chain1032-v1/report.json")
    baseline_pure=read(B/"baseline2398-chain1032-read-v1/report.json")
    need(baseline["status"]=="OPEN_OLD2398_CHAINED_AS_STRIDED_DIFFERENTIAL" and
         baseline_pure["status"]=="PASS_COMPLETE_OLD2398_CHAIN_FAILURE_RAW_READBACK" and
         baseline_pure["original_report"]==identity(B/"baseline2398-chain1032-v1/report.json"),
         "whole original old2398 failure remains a failure")
    regression=read(C4/"regressions2260-v1/report.json")
    regression_read=read(C4/"regressions2260-readback-v1/report.json")
    need(regression["status"]=="PASS_ALL_UNCHANGED2260_NATIVE_REGRESSIONS" and
         regression["total_cases"]==2260 and regression["total_backward_success"]==9040 and
         regression_read["status"]=="PASS_COMPLETE_OLD2260_PURE_AND_SIX_NEGATIVE_CONTROLS","all original2260 native and pure stages")
    plans=[("chain1032",C3/"native1032-v1",C3/"pure1032-v1",C3/"negative1032-v1",1032,build3)]
    for label,count in (("original2088",2088),("layout112",112),("version60",60)):
        plans.append((label,C4/"regressions2260-v1"/(label+"-native"),
            C4/"regressions2260-readback-v1"/(label+"-pure"),C4/"regressions2260-readback-v1"/(label+"-negative"),count,regression["build"]))
    groups={};total=dict(cases=0,backward_success=0,gradient_clear=0,frames=0,owner_observations=0,
        rollback_frames=0,complete_owner_bytes_read=0,complete_original_files=0,negative_controls=0)
    for label,npath,rpath,xpath,count,bound in plans:
        n=read(npath/"report.json");r=read(rpath/"report.json");x=read(xpath/"report.json")
        need(n["status"].startswith("PASS_") and r["status"].startswith("PASS_") and x["status"].startswith("PASS_"),"every complete gate passed")
        need(n["build"]==n["post_execution_build"]==r["build"]==x["build"]==bound,"whole gate source and paired build proof equality")
        need(n["reference"]==r["reference"]==x["reference"],"identical whole actual oracle and custody bindings")
        key="cases_attempted" if label=="chain1032" else "cases"
        need(n["counts"][key]==count and n["counts"]["backward_success"]==4*count and
             n["counts"]["gradient_clear"]==count and n["counts"]["actual_mismatches"]==0 and
             r["counts"]==n["counts"],"complete actual fixed denominators and zero differences")
        if label=="chain1032":
            need(n["counts"]==n["required_counts"] and n["failures"]==[] and n["counts"]["capture_failures"]==0,"all exact1032 original counters")
        need(r["original_report"]==x["original_native_report"]==identity(npath/"report.json") and
             r["original_inventory"]==x["original_inventory"],"whole original native evidence identity joins")
        actual_census=census(npath,r["original_inventory"])
        need(actual_census["files"]==r["complete_original_files"] and actual_census["bytes"]==r["complete_original_bytes"],"all literal original files counted")
        need(x["original_evidence_unchanged"] is True and x["comparator_source_changed"] is False and len(x["controls"])==2,"both unchanged-reader evidence controls")
        negative=[]
        for control in x["controls"]:
            need(control["exit_code"]==1 and control["stdout_EOF"] is True and control["stderr_EOF"] is True and
                 control["status"].startswith("PASS_CHANGED_"),"actual rejected changed evidence with both EOF")
            changed=set(control["changed_files"])
            required={"cases.jsonl.gz","report.json"} if control["control"]=="changed-case-observation" else {"report.json"}
            need(changed==required and set(control["private_inventory"])==set(r["original_inventory"]),"only fixed private controls and complete census")
            differing={p for p in r["original_inventory"] if r["original_inventory"][p]!=control["private_inventory"][p]}
            need(differing==required and control["unchanged_files"]==len(r["original_inventory"])-len(required),"every other byte unchanged")
            private=Path(control["argv"][control["argv"].index("--native")+1])
            private_census=census(private,control["private_inventory"])
            dirname=private.parent
            need(identity(dirname/"stdout.bin")==control["stdout"] and identity(dirname/"stderr.bin")==control["stderr"] and
                 control["expected_reason"] in (dirname/"stderr.bin").read_text(),"exact complete rejection streams and unchanged predicate")
            negative.append(dict(control=control["control"],exit_code=1,changed_files=sorted(required),
                unchanged_files=control["unchanged_files"],private_census=private_census,expected_reason=control["expected_reason"],
                stdout=control["stdout"],stderr=control["stderr"]))
        rows=[]
        with gzip.open(npath/"cases.jsonl.gz","rb") as stream:
            for raw in stream:rows.append(json.loads(raw))
        need(len(rows)==count and len({v["id"] for v in rows})==count and identity(npath/"cases.jsonl.gz")==n["complete_cases"],"all original case records through gzip EOF")
        reclaimed=None
        if label=="chain1032":
            need(all(v["all_owners_reclaimed"] is True and v["actual_differences"]==[] and
                 v["status"]=="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED_CASE" for v in rows),"complete1032 original reclaim and value predicates")
            reclaimed=count
        for key2 in ("frames","owner_observations","rollback_frames"):
            need(r[key2]==n[key2],"all native and full replay frame counters");total[key2]+=r[key2]
        total["cases"]+=count;total["backward_success"]+=n["counts"]["backward_success"]
        total["gradient_clear"]+=n["counts"]["gradient_clear"];total["negative_controls"]+=2
        total["complete_owner_bytes_read"]+=r["complete_owner_bytes_read"];total["complete_original_files"]+=r["complete_original_files"]
        groups[label]=dict(native_directory=str(npath),native_report=identity(npath/"report.json"),
            pure_directory=str(rpath),pure_report=identity(rpath/"report.json"),negative_directory=str(xpath),
            negative_report=identity(xpath/"report.json"),population_sha256=n["population_sha256"],counts=n["counts"],
            frames=n["frames"],owner_observations=n["owner_observations"],rollback_frames=n["rollback_frames"],
            complete_owner_bytes_read=r["complete_owner_bytes_read"],complete_original_census=actual_census,
            every_case_all_owners_reclaimed=reclaimed,negative_controls=negative,
            actual_reference=n["reference"]["reference_report"],actual_oracle_sources=n["reference"]["sources"])
    need(total["cases"]==3292 and total["backward_success"]==13168 and total["gradient_clear"]==3292 and
         total["negative_controls"]==8,"whole combined actual population counts")
    processes={}
    processes["chain1032-native"]=checked_process(C3/"native1032-v1-supervision/process.json",C3/"native1032-v1-supervision/stdout.bin",C3/"native1032-v1-supervision/stderr.bin")
    for label in ("pure1032","negative1032"):
        p=C3/"readback1032-v1-supervision"
        processes[label]=checked_process(p/(label+".process.json"),p/(label+".stdout.bin"),p/(label+".stderr.bin"))
    for label in ("original2088","layout112","version60"):
        p=C4/"regressions2260-v1"
        processes[label+"-native"]=checked_process(p/(label+".process.json"),p/(label+".stdout.bin"),p/(label+".stderr.bin"))
        p=C4/"regressions2260-readback-v1"
        for mode in ("pure","negative"):
            name=label+"-"+mode
            processes[name]=checked_process(p/(name+".process.json"),p/(name+".stdout.bin"),p/(name+".stderr.bin"))
    need(gate3.bind(C3/"paired-v1/native-first/heptatorch",C3/"paired-v1/report.json")==build3 and
         gate4.bind(C4/"paired-v1/native-first/heptatorch",C4/"paired-v1/report.json")==build4,"final complete source and all cold products rechecked")
    for p,pin in inputs.items():need(identity(p)==pin,"all report and stream originals unchanged")
    proof=dict(schema="heptatorch.chained-as-strided2414.complete-local-qualification.v1",
        status="PASS_NATIVE_CHAIN1032_AND_UNCHANGED2260_FULL_READBACK_EIGHT_NEGATIVE_CONTROLS",
        source=shared_products["runtime.hepta"],native=shared_products["heptatorch"],functions=2414,total=total,groups=groups,
        original_capture_build=build3["paired_build_report"],corrected_metadata_build=build4["paired_build_report"],
        metadata_correction=dict(path=str(C4/"metadata-correction.json"),identity=identity(C4/"metadata-correction.json"),
            complete_emitter_inverse=True,all_generated_HIA_unchanged=True,all_four_source_and_ELF_products_equal=True,
            original_capture_keeps_candidate03_sources=True,numerical_capture_relabelled_as_candidate04=False),
        actual1032=dict(report=identity(actual/"report.json"),population_sha256=POPULATION,actual_counts=actual_top["actual_counts"],
            private_environment=actual_top["private_environment"],processes=actual_processes),
        original_failure=dict(native_report=identity(B/"baseline2398-chain1032-v1/report.json"),
            pure_report=identity(B/"baseline2398-chain1032-read-v1/report.json"),status=baseline["status"],
            counts=baseline["counts"],complete_original_files=baseline_pure["complete_original_files"],
            complete_owner_bytes_read=baseline_pure["complete_owner_bytes_read"],failure_relabelled_as_pass=False),
        preserved_candidate_failure_directories=[str(B/p) for p in ("chain2409-first-actual-probe-v1",
            "chain2409-native-stage-diagnostic-v1","chain2409-native-stage-diagnostic-v2","chain2411-candidate01",
            "chain2412-candidate02","chain2412-native-release-diagnostic-v1","chain2412-native-release-diagnostic-v2")],
        actual_processes=processes,complete_report_and_stream_inputs=inputs,producer=identity(__file__),
        dtype_ids=[0],ranks=[5,64],maximum_chain_depth=8,contiguous_root_and_intermediate_only=True,
        overlapping_intermediate_inputs=False,nonleaf_retained_gradients=False,create_graph=False,
        native_resource_OOM_executed=False,original60015_contract_changed=False,
        complete_semantic_predicates_changed=False,host_tensor_arithmetic=False,
        library_archive_saved=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:json.dump(proof,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=proof["status"],total=total,report=identity(args.output))),flush=True)
if __name__=="__main__":main()
