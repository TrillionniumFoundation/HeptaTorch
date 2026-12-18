#!/usr/bin/env python3
"""Read the complete existing224 capture with every original custody and provenance predicate; execute no Torch."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def admit(environment,reference_package,reference_root,gate_inputs):
    global HERE
    HERE=Path(reference_package).resolve(strict=True)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated supervisor")
    a=types.SimpleNamespace(environment=Path(environment).resolve(strict=True),environment_sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0",source_manifest_sha256="379695cc5282a4855c69b225a04c4c47cc87eff0faa374e0960618ae7575aa19")
    out=Path(reference_root).resolve(strict=True)
    archived_outer=json.loads(gate_inputs.bind(out/"report.json",dict(bytes=17403,sha256="e64c5eea5584831fda998d1dcf18adcbbdb7d8df762a135189b233be4e096929")))
    result={"schema":"heptatorch.public-float-cumsum.fixed-custody.v1","status":"FAIL",
            "native_executed":False,"native_qualified":False,"full_pytorch_rewrite_complete":False}
    try:
        raw=a.environment.read_bytes()
        need(pin(raw)=={"bytes":1744,"sha256":a.environment_sha256} and a.environment_sha256=="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","fixed complete actual environment")
        env=json.loads(raw);package=Path(env["root"]).parent/"fixed_torch_ci_v2"
        basis=package/"run.py"
        need(pin(basis.read_bytes())=={"bytes":7674,"sha256":"3e9906ce56ac98d9c498fbefb3576663bf9745f8d387291e3905666189c3512c"},"whole original coordinator")
        gate_inputs.bind(package/"common.py",dict(bytes=4977,sha256="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"))
        original=load(basis,"amsgrad_original_reference_coordinator");T=original.common
        original_read=T.read
        def read_bound(path,expected=None):
            raw=original_read(path,expected)
            need(type(raw) is bytes and gate_inputs.bind(path,expected)==raw,"every immutable original read in current full input ledger")
            return raw
        T.read=read_bound
        fixed_sources=T.source_manifest(package,env["source_manifest_sha256"])
        source_raw=T.read(HERE/"source-index.json")
        need(pin(source_raw)["sha256"]==a.source_manifest_sha256,"explicit complete new reference source index")
        source=json.loads(source_raw)
        need({p.name for p in HERE.iterdir()}==set(source["files"])|{"source-index.json"},"exact complete reference package")
        inputs={str(HERE/"source-index.json"):T.identity(HERE/"source-index.json"),str(a.environment):T.identity(a.environment)}
        for name,want in source["files"].items():
            path=HERE/T.safe(name);T.read(path,want);inputs[str(path)]=T.identity(path)
        pins=T.load_pins(package)
        custody=T.module(package/"custody.py","amsgrad_original_custody",{"bytes":8581,"sha256":"80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189"})
        process=T.module(package/"basis-process.py","amsgrad_original_process",{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"})
        prefix=Path(env["private_prefix"]).resolve(strict=True);repository=Path(env["reference_repository"]).resolve(strict=True)
        command=[str(prefix/pins["python"]["path"]),"-B",str(HERE/"collect.py"),"--environment",str(a.environment.resolve()),
                 "--environment-sha256",a.environment_sha256,"--output",str(out/"actual-provenance")]
        directory=out/"process"
        intent={"argv":command,"cwd":str(repository),"timeout_seconds":1200}
        lock_path=prefix/"strict-oracle.lock";lock_before=T.identity(lock_path)
        need(lock_before["nlink"]==1,"exact existing original private lock")
        receipt=json.loads(T.read(directory/"runner.json"))
        before_raw=gate_inputs.bind(out/"complete-private-before.json",T.simple(archived_outer["before"]))
        after_raw=gate_inputs.bind(out/"complete-private-after.json",T.simple(archived_outer["after"]))
        need(before_raw==after_raw,"every byte of the full original captured before/after custody")
        original.equal_files(out/"complete-private-before.json",out/"complete-private-after.json")
        current_custody=custody.verify(a.environment,a.environment_sha256)
        need(current_custody==json.loads(before_raw),"all actual17467 files and12567 official members still match the entire captured custody")
        del current_custody,before_raw,after_raw
        need(T.identity(lock_path)==lock_before,"original full lock unchanged")
        need(receipt is not None and T.complete_receipt(receipt,command) and not result.get("actual_process_error"),"complete original child terminal")
        need(json.loads(T.read(directory/"runner.json"))==receipt and json.loads(T.read(directory/"request-intent.json"))==intent,"entire actual original request and receipt")
        for channel in ("stdout","stderr"):
            need(T.simple(T.identity(directory/("runner."+channel)))=={"bytes":receipt[channel+"_bytes"],"sha256":receipt[channel+"_sha256"]},"full original child stream")
        provenance_raw=T.read(out/"actual-provenance/report.json");provenance=json.loads(provenance_raw)
        data_raw=T.read(out/"actual-provenance/cumsum-report.json");data=json.loads(data_raw)
        actual=provenance["actual_process"]
        need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==str(repository)
             and actual["flags"]=={"isolated":0,"no_site":0,"dont_write_bytecode":1,"optimize":0}
             and actual["python"]==T.identity(prefix/pins["python"]["path"]) and provenance["environment"]==pin(raw)
             and provenance["audit"]=={"process_attempts":0},"same actual private Python and all eleven predicates")
        cases_raw=T.read(HERE/"cases.json");plan=json.loads(cases_raw);cases=plan["cases"]
        need(data["status"]=="OBSERVED_FIXED_TORCH_PUBLIC_CUMSUM" and data["cases"]==len(cases)==len(data["rows"])==plan["expected_case_count"]
             and data["calls"]==len(cases) and data["snapshots"]==sum(row["snapshot_count"] for row in data["rows"])==plan["expected_snapshot_count"] and data["actual_process"]==actual
             and data["original_eleven_report"]==pin(provenance_raw) and data["case_source"]==pin(cases_raw)
             and data["source_manifest"]==pin(source_raw) and data["rng_unchanged"] and data["inputs_unchanged"]
             and data["audit"]==data["original_audit"]=={"process_attempts":0},"complete actual cumsum traces in original proven process")
        for wanted,observed in zip(cases,data["rows"],strict=True):
            need(observed["spec"]==wanted and observed["name"]==wanted["name"] and observed["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION"
                 and observed["accepted"]==(not wanted["expected_error"]) and observed["input_before"]==observed["input_after"]
                 and observed["snapshot_count"]==(2 if wanted["expected_error"] else 3),"every complete declared cumsum trace")
        need(data["original_tensor_fields"]==plan["original_tensor_fields"] and len(data["original_tensor_fields"])==14 and data["observer"]==source["files"]["observer.py"] and data["runtime_profile"]["cpu_capability"]=="AVX2"
             and data["runtime_profile"]["threads"]==1,"all original fourteen fields and actual CPU observations")
        T.unchanged(provenance["inputs"]);T.unchanged(data["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)
        result.update(status="PASS_FIXED_TORCH_PUBLIC_CUMSUM_AND_FULL_CUSTODY",cases=len(cases),snapshots=data["snapshots"],calls=data["calls"],
            process=receipt,request_intent=intent,actual_eleven_report=pin(provenance_raw),actual_cumsum_report=pin(data_raw),
            environment=pin(raw),source_manifest=pin(source_raw),private_files=17467,official_members=12567,
            before=T.identity(out/"complete-private-before.json"),after=T.identity(out/"complete-private-after.json"),
            entire_before_after_custody_equal=True,lock_released_before_native_join=True,fixed_sources=fixed_sources,
            inputs=inputs,all_inputs_unchanged=True,runtime_profile=data["runtime_profile"],Torch_executed=True)
    except BaseException:result["error"]=traceback.format_exc()
    need(result.get("status")=="PASS_FIXED_TORCH_PUBLIC_CUMSUM_AND_FULL_CUSTODY" and not result.get("error"),"complete original reference admission: "+str(result.get("error")))
    need(result==archived_outer,"whole original successful capture summary rebuilt from complete records")
    return data,dict(status="PASS_COMPLETE_EXISTING224_REFERENCE_AND_CURRENT_CUSTODY",original_outer=pin(gate_inputs.bind(out/"report.json")),full_raw=pin(data_raw),cases=224,snapshots=660,private_files=17467,official_members=12567,original_eleven_predicates=True,entire_original_capture_summary_equal=True,current_complete_custody_matches_capture=True,Torch_executed=False,native_executed=False)
