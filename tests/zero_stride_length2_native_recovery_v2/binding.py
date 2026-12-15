"""Whole frozen source identities and conservative storage admission for recovery."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time
import types
HERE=Path(__file__).resolve().parent
FILES=("README.md","binding.py","live.py","run.py","admission.py")
PRIOR_PINS={
 "README.md":"50d13f18a04ccea1f77df57af193a7a3defb157566d0a6e24ff31c86d860fb6d",
 "binding.py":"a896d41dc236b3903876611026c5ba9ffb26ccff3414415804bfb2e854250215",
 "live.py":"1754d9951ebb6ec6625b5056816d932bc2dd1cc97524c19bf230355ecf821229",
 "run.py":"5771565b1830e9c964d337d192c11185810e847588061dc9e68a6eadfe44eabf",
}
SUPPORT_SHA="068b5f842b2294710b7728db23fcb1e6999c5681f9dc302d65bb1262a4367397"
ADMISSION_SHA="8a77d0a699d42cad91105b7413a3c3933133755d9d54c3d86af507ab2577a740"
PARALLEL_PINS={
 "README.md":"b88ab43221ccb3c0a8ec952215e33598192be67fe6413f0fd16407c62615c6f5",
 "run.py":"66abba6fc487a5c1a44cad01a5975db275b226e556b69c3b2121b457741f7f08",
 "worker.py":"d2afd8bbf106486199b211d9ecf5a4dba54e9fbb6f26395d54e0452f56a96c0a",
}
DATA_RESERVE=10*1024**3
BATCH_BUDGET=256*1024**2
CONTROL_RESERVE=1024**3
def need(value,message):
    if not value:raise AssertionError(message)
def context(producer,parallel_driver,admission_path,prior_driver):
    producer=Path(producer).resolve(strict=True)
    path=producer/"boundary/support.py";raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==SUPPORT_SHA,"whole frozen f735 boundary support")
    B=types.ModuleType("support");B.__file__=str(path);sys.modules["support"]=B
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),B.__dict__)
    driver=Path(parallel_driver).resolve(strict=True)
    need({str(p.relative_to(driver)) for p in driver.rglob("*") if p.is_file()}==set(PARALLEL_PINS),"whole original parallel driver population")
    for name,pin in PARALLEL_PINS.items():need(B.identity(driver/name)["sha256"]==pin,"whole unchanged parallel source")
    W=B.load(driver/"worker.py","recovery_original_parallel_driver",PARALLEL_PINS["worker.py"])
    frozen=W.verify_frozen(producer);parallel=W.inventory()
    _,parallel_admission=W.adapt(B.read(producer/"boundary/live.py"))
    parallel_admission.update(driver_files=parallel,frozen_boundary_files=frozen)
    sys.path.insert(0,str(producer/"boundary"))
    G=B.load(producer/"boundary/gate.py","gate",W.FROZEN["gate.py"])
    L=B.load(producer/"boundary/live.py","recovery_original_live_library",W.FROZEN["live.py"])
    C=B.context(producer/"core",producer/"profile.py",producer/"inherited")
    scope=C.inventory()
    producer_files={"boundary/"+name:pin for name,pin in frozen.items()}
    producer_files.update(scope)
    producer_files.update({name:B.identity(producer/name) for name in ("model.py","supervisor.py")})
    admission_path=Path(admission_path).resolve(strict=True)
    A=B.load(admission_path,"recovery_independent_complete_batch_admission",ADMISSION_SHA)
    need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(FILES),"whole recovery driver population")
    own={name:B.identity(HERE/name) for name in FILES}
    prior_driver=Path(prior_driver).resolve(strict=True)
    need({str(p.relative_to(prior_driver)) for p in prior_driver.rglob("*") if p.is_file()}==set(PRIOR_PINS),"whole frozen interrupted recovery v1 source population")
    prior_files={name:B.identity(prior_driver/name) for name in PRIOR_PINS}
    need(all(prior_files[name]["sha256"]==pin for name,pin in PRIOR_PINS.items()),"whole published interrupted recovery source")
    V=B.load(HERE/"admission.py","complete_interrupted_recovery_admission",own["admission.py"]["sha256"])
    return types.SimpleNamespace(B=B,C=C,G=G,L=L,A=A,W=W,producer=producer,driver=driver,
        admission_path=admission_path,producer_files=producer_files,scope=scope,
        V=V,prior_driver=prior_driver,prior_files=prior_files,
        parallel_admission=parallel_admission,own=own,frozen=frozen,parallel=parallel)
def inventory(context):
    c=context;B=c.B
    need(c.C.inventory()==c.scope and c.W.verify_frozen(c.producer)==c.frozen
        and c.W.inventory()==c.parallel,"all whole frozen numerical, Owner, source and parallel producers unchanged")
    need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(FILES)
        and {name:B.identity(HERE/name) for name in FILES}==c.own,"whole current recovery source unchanged")
    need(B.identity(c.admission_path)["sha256"]==ADMISSION_SHA,"whole independent batch-admission source unchanged")
    for name,pin in c.producer_files.items():need(B.identity(c.producer/name)==pin,"whole original staged producer unchanged")
    need({str(p.relative_to(c.prior_driver)) for p in c.prior_driver.rglob('*') if p.is_file()}==set(PRIOR_PINS)
        and {name:B.identity(c.prior_driver/name) for name in PRIOR_PINS}==c.prior_files,
        'whole previous recovery source remains unchanged')
    return dict(recovery=c.own,admission=B.identity(c.admission_path),original_producer=c.producer_files,
        previous_recovery_source=c.prior_files,
        original_parallel=c.parallel,complete_original_byte_inverse=c.parallel_admission)
def capacity(output,control,workers=8):
    output=Path(output).resolve(strict=True);control=Path(control).resolve(strict=True)
    need(output.is_relative_to(Path("/data")),"all new large recovery outputs use the verified data filesystem")
    need(workers==8,"fixed eight-worker total reservation margin")
    began=time.monotonic();last=0
    while True:
        data_free=shutil.disk_usage(output).free;control_free=shutil.disk_usage(control).free
        if data_free>=DATA_RESERVE+workers*BATCH_BUDGET and control_free>=CONTROL_RESERVE:
            return dict(data_free_bytes=data_free,control_free_bytes=control_free,
                retained_data_reserve_bytes=DATA_RESERVE,per_batch_budget_bytes=BATCH_BUDGET,
                concurrent_worker_margin_bytes=workers*BATCH_BUDGET,control_reserve_bytes=CONTROL_RESERVE)
        need(time.monotonic()-began<14400,"bounded wait for complete raw evidence storage capacity")
        if time.monotonic()-last>=30:
            print(json.dumps(dict(status="WAITING_AT_BATCH_BOUNDARY_FOR_EVIDENCE_CAPACITY",
                data_free_bytes=data_free,control_free_bytes=control_free,
                data_required_bytes=DATA_RESERVE+workers*BATCH_BUDGET,
                control_required_bytes=CONTROL_RESERVE),sort_keys=True),flush=True)
            last=time.monotonic()
        time.sleep(5)

def bind_history(c,incident_path,quiescence_path,args):
    B=c.B
    incident=B.document(B.read(incident_path));quiet=B.document(B.read(quiescence_path))
    need(incident["schema"]=="heptatorch.length2-boundary215.enospc-attempt.v1"
        and incident["status"]=="FAILED_OR_TERMINAL_UNCONFIRMED_WORKER_ATTEMPT"
        and incident["full29920_qualification_complete"] is False
        and incident["source_sha256"]==B.SOURCE_SHA and incident["native_sha256"]==B.NATIVE_SHA,
        "actual failed historical attempt retained without qualification")
    need(len(incident["workers"])==8 and [x["worker"] for x in incident["workers"]]==list(range(8)),
        "all eight historical worker identities retained")
    ids=[]
    for row in incident["workers"]:
        request=row["request"];launch=B.document(row["launch_raw"]["content"][0]["text"]);job=launch["job"]
        old_output=Path(args.old_record).resolve(strict=True).parent.parent/("worker-"+str(row["worker"]))
        expected=["-I","-S","-B",str(Path(args.parallel_driver).resolve(strict=True)/"run.py"),
            "--first",str(Path(args.first).resolve(strict=True)),"--repository",str(Path(args.repository).resolve(strict=True)),
            "--binary",str(Path(args.binary).resolve(strict=True)),"--build-report",str(Path(args.build_report).resolve(strict=True)),
            "--reference",str(Path(args.reference).resolve(strict=True)),"--output",str(old_output),
            "--worker-id",str(row["worker"]),"--workers","8"]
        need(request["host"]==job["host"]=="desktop" and request["executable"]==job["executable"]==str(Path(sys.executable).resolve())
            and request["args"]==job["args"]==expected and job["id"]==row["job_id"]
            and job["execution_mode"]=="operator" and job["launch_state"]=="launched"
            and job["launch_error"] is None and job["cwd"] is None and job["env_keys"]==[]
            and launch["launch"]["ok"] is True and launch["local_record_pending"] is False,
            "whole exact actually launched historical worker command and output directory")
        state=B.document(row["status_raw"]["content"][0]["text"])
        need(state["job_id"]==row["job_id"] and state["state"] in ("failed","finalizing"),
            "historical failed/unknown authority is not rewritten as successful")
        for page_raw in row["output_pages_raw"]:
            page=B.document(page_raw["content"][0]["text"])
            need(page["job_id"]==row["job_id"],"all retained historical stream pages have the exact job identity")
            for channel in ("stdout","stderr"):
                item=page[channel];raw=bytes.fromhex(item["bytes_hex"])
                need(raw==item["text"].encode() and item["offset"]==0
                    and item["next_offset"]==len(raw)==item["size"] and item["eof"] is True,
                    "whole available historical log bytes, without inventing unavailable terminal authority")
        ids.append(row["job_id"])
    need(quiet["status"]=="READ_ONLY_OWN_FAILED_JOB_CGROUP_PROBE"
        and [x["job_id"] for x in quiet["rows"]]==ids,"explicit current quiescence observation of all original runtime units")
    for row in quiet["rows"]:
        state=row["unit_state"]
        need(row["query_exit_code"]==0 and row["all_discovered_groups_empty"] is True
            and state["MainPID"]==state["ControlPID"]=="0"
            and state["ActiveState"]=="inactive" and state["SubState"]=="dead"
            and state["LoadState"]=="not-found" and state["ControlGroup"]==""
            and row["groups"]==[],"no currently existing original runtime unit or owned descendant cgroup")
    prior=c.V.bind_history(c,args.previous_incident,args)
    return dict(incident=B.identity(incident_path),quiescence=B.identity(quiescence_path),interrupted_recovery=prior,
        original_job_ids=ids,old_failed_and_unknown_authorities_preserved=True,
        no_old_whole_worker_success_claimed=True,current_own_unit_quiescence_observed=True)
