#!/usr/bin/env python3
"""One fixed execution of eight capacity-aware resources; original main/lifetime are not rerun."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
D=R/"tools/current_runtime/activation1173_resource_capacity_v2"
OUT=B/"activation1173-resource-capacity-native-v3"
COLD=B/"integrated-activation1173/cold-v1"
POOL=B/"native-activation-oracle-v1"
ORACLE=POOL/"oracle/bin/python"
PURE=POOL/"python-base/bin/python3.12"
LOCK=POOL/"strict-oracle.lock"
SOURCE="ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
PROJECT="b7278936f2c75c05f90c5dc088ee97d0f11ff0b0ccab39ea1334b48ac1d92a28"
NATIVE_CONTRACT="ef7656f8918d81371122cd69b5679cc3067274aa0d655a9f8f02818b3abc802d"
NATIVE="934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71"
BUILDS=("41f03e9e3584f94b794c2493bb13bdf7afb85f1420d9101a0a1494e31a29beb2","5802a49fb1d287f20f55f02e343a799a2f87f36a22e1de34a43f90db68d79774")
CONTRACT="a28c8cdf2235be5b23b4e1f2e1afcd1446559b6f6d2008e2cc3833faa7594ff2"
PRODUCER="f5984d705a9e3cc3def1b62444502970c78c65b70de56a1c9d798a558ee3bca7"
READER="9156491a0a1130716f1b775459c6b90531c6c19610ae1d84d12436c22838d492"
ENV_FIELDS=dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
TIMEOUT=10800
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def dump(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with Path(path).open("xb") as stream:stream.write(raw)
    return dict(path=str(path),bytes=len(raw),sha256=sha(raw))
def pin(path,expected):
    raw=Path(path).read_bytes()
    need(sha(raw)==expected,"entire fixed execution input: "+str(path))
    return raw
def preflight():
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and __debug__ and not sys.flags.optimize,
         "isolated unoptimized actual CPython3.12 -I -S -B coordinator")
    need(not OUT.exists(),"one new absent output, no automatic retry or reuse")
    terminal_raw=pin(COLD/"authoritative-terminal.json","e998172b3ff918936e557a9a57603421d0b6b3c6abbc8c162129b7b557d2cb5a")
    terminal=json.loads(terminal_raw)
    need(terminal["job_id"]=="1a2621fb4a5-10ced-5a56" and terminal["state"]=="succeeded"
         and terminal["exit_code"]==0 and not terminal["timed_out"] and not terminal["cancelled"],
         "only the actual successful1173 cold")
    need(all(terminal[k] is True for k in ("output_complete","output_durable","terminal_publication_confirmed"))
         and all(v is True for v in terminal["log_synced"].values())
         and all(v is False for v in terminal["log_truncated"].values())
         and all(v is None for v in terminal["log_errors"].values()),"complete original cold EOF")
    chain_raw=pin(COLD/"chain.json","8a73b8da94c8adc96e11a22b42448a312d58abcc079c2ca7714561c0334a6a31")
    chain=json.loads(chain_raw)
    need(chain["status"]=="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY"
         and chain["source_sha256"]==SOURCE and chain["project_sha256"]==PROJECT
         and chain["source_contract_sha256"]==NATIVE_CONTRACT and chain["functions"]==1173
         and chain["native_sha256"]==NATIVE and chain["build_sha256"]==list(BUILDS),
         "all fixed actual source and candidate identities")
    pair_raw=pin(COLD/"two-cold/report.json","b62bc51e1c30cb75a8f25aaf2a87432545653b5e8c6bdba90d2b9164984a6f4d")
    need(sha(pair_raw)==chain["pair_report_sha256"],"pair report independently pinned")
    for index,p in enumerate(BUILDS,1):
        pin(COLD/("two-cold/native-"+str(index))/"build.json",p)
        pin(COLD/("two-cold/native-"+str(index))/"heptatorch",NATIVE)
    own=json.loads(pin(D/"source-contract.json",CONTRACT))
    need(len(own["local_inputs"])==16 and own["operators"]==["gelu","celu"]
         and own["resource_cases_per_operator"]==4 and own["native_sha256"]==NATIVE,
         "exact17 source files and eight resource roles")
    for name,p in own["local_inputs"].items():pin(D/name,p)
    pin(D/"qualify.py",PRODUCER);pin(D/"read_record.py",READER)
    # H process metadata may be inherited; every child explicitly excludes all HEPTA_* keys.
    OUT.mkdir()
    for name,raw in (("cold-authoritative-terminal.json",terminal_raw),("cold-chain.json",chain_raw),("cold-pair.json",pair_raw)):
        with (OUT/name).open("xb") as stream:stream.write(raw)
    source=Path(__file__).read_bytes()
    with (OUT/"executed-coordinator.py").open("xb") as stream:stream.write(source)
    return sha(source)
def producer_argv(operator):
    argv=[str(ORACLE),"-I","-B",str(D/"qualify.py"),"--operator",operator,
        "--build",str(COLD/"two-cold/native-1"),"--second-build",str(COLD/"two-cold/native-2"),
        "--expected-first-build-sha256",BUILDS[0],"--expected-second-build-sha256",BUILDS[1],
        "--expected-native-sha256",NATIVE,"--expected-qualifier-sha256",PRODUCER,
        "--expected-fixture-contract-sha256",CONTRACT,"--oracle-lock",str(LOCK),
        "--output",str(OUT/operator/"actual")]
    if operator=="gelu":
        argv+=["--reference-directory",str(B/"gelu-native-draft-v1/reference-execution-v1"),
               "--complete-reference-directory",str(B/"gelu-native-draft-v1/complete-reference-execution-v1")]
    else:
        argv+=["--reference-directory",str(B/"celu-lifecycle-resources-v2/reference-v1")]
    return argv
def execute(operator,name,argv):
    log=OUT/operator/"logs";log.mkdir(exist_ok=True)
    started=time.monotonic();timed_out=False
    env={key:value for key,value in os.environ.items() if not key.startswith("HEPTA_")};env.update(ENV_FIELDS)
    need(not any(key.startswith("HEPTA_") for key in env),"all inherited Hepta overrides excluded from child environment")
    with (log/(name+".stdout")).open("xb") as out,(log/(name+".stderr")).open("xb") as err:
        proc=subprocess.Popen(argv,cwd=R,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
        dump(log/(name+".started.json"),dict(argv=argv,pid=proc.pid,timeout_seconds=TIMEOUT,environment=ENV_FIELDS))
        try:code=proc.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            timed_out=True
            os.killpg(proc.pid,signal.SIGTERM)
            try:code=proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid,signal.SIGKILL);code=proc.wait()
    row=dict(name=name,operator=operator,argv=argv,pid=proc.pid,exit_code=code,timed_out=timed_out,
             elapsed_seconds=time.monotonic()-started,timeout_seconds=TIMEOUT,stdout_EOF=True,stderr_EOF=True,
             environment=ENV_FIELDS)
    for stream in ("stdout","stderr"):
        raw=(log/(name+"."+stream)).read_bytes()
        row[stream+"_bytes"]=len(raw);row[stream+"_sha256"]=sha(raw)
    dump(log/(name+".process.json"),row)
    print(json.dumps(row,sort_keys=True),flush=True)
    return row
def branch(operator):
    directory=OUT/operator;directory.mkdir()
    rows=[]
    try:
        row=execute(operator,"actual-four-resources",producer_argv(operator));rows.append(row)
        need(row["exit_code"]==0 and not row["timed_out"],operator+" actual resources failed; preserve original result")
        report_path=directory/"actual/report.json";raw=report_path.read_bytes();report=json.loads(raw)
        need(report["status"]=="PASS_FOUR_CAPACITY_AWARE_RESOURCE_CASES_ONLY" and report["operator"]==operator
             and report["resource_cases"]==4 and report["native_processes"]==4
             and report["source_sha256"]==SOURCE and report["native_sha256"]==NATIVE
             and report["fixture_contract_sha256"]==CONTRACT and report["functions"]==1173
             and report["main_matrix_rerun"] is False and report["lifecycle_rerun"] is False
             and report["original_failed_qualification_reclassified"] is False,
             "complete bounded four-resource result only")
        reader=[str(PURE),"-I","-S","-B",str(D/"read_record.py"),"--directory",str(directory/"actual"),
                "--expected-report-sha256",sha(raw),"--expected-reader-sha256",READER,
                "--expected-fixture-contract-sha256",CONTRACT,"--output",str(directory/"pure")]
        row=execute(operator,"pure-four-resources",reader);rows.append(row)
        need(row["exit_code"]==0 and not row["timed_out"],operator+" pure resource replay failed")
        pure_raw=(directory/"pure/report.json").read_bytes();pure=json.loads(pure_raw)
        need(pure["operator"]==operator and pure["resource_cases"]==4 and pure["source_sha256"]==SOURCE
             and pure["native_sha256"]==NATIVE and pure["native_executed_by_reader"] is False
             and pure["Torch_executed_by_reader"] is False and pure["original_failed_qualification_reclassified"] is False,
             "exact same four resources with complete pure replay")
        result=dict(status="PASS_FOUR_ACTUAL_AND_PURE_RESOURCE_CASES_ONLY",operator=operator,
                    native_report_sha256=sha(raw),pure_report_sha256=sha(pure_raw),resource_cases=4,processes=rows)
        dump(directory/"chain.json",result);return result
    except BaseException:
        result=dict(status="FAIL",operator=operator,traceback=traceback.format_exc(),processes=rows,
                    retry_performed=False,old_qualification_reclassified=False)
        dump(directory/"failure.json",result);return result
def main():
    coordinator_sha=preflight()
    plan=dict(schema="heptatorch.activation1173.capacity8-execution-plan.v1",coordinator_sha256=coordinator_sha,
        source_sha256=SOURCE,native_sha256=NATIVE,fixture_contract_sha256=CONTRACT,producer_sha256=PRODUCER,
        reader_sha256=READER,functions=1173,resource_cases=8,oracle_python=str(ORACLE),oracle_lock=str(LOCK),
        producer_argv={operator:producer_argv(operator) for operator in ("gelu","celu")},
        pure_argv_rule=[str(PURE),"-I","-S","-B",str(D/"read_record.py"),
                       "--directory","<exact same operator actual directory>","--expected-report-sha256",
                       "<SHA256 of successful entire actual report>","--expected-reader-sha256",READER,
                       "--expected-fixture-contract-sha256",CONTRACT,"--output","<fresh same operator pure directory>"],
        environment=ENV_FIELDS,removed_inherited_environment_keys=sorted(key for key in os.environ if key.startswith("HEPTA_")),
        timeout_seconds_per_stage=TIMEOUT,parallel_source_admissions=2,
        shared_oracle_lock_preserved=True,adaptive_budget_or_native_retries=False,main_rerun=False,lifecycle_rerun=False)
    dump(OUT/"execution-plan.json",plan)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures={operator:pool.submit(branch,operator) for operator in ("gelu","celu")}
        results={operator:future.result() for operator,future in futures.items()}
    passed=all(r["status"]=="PASS_FOUR_ACTUAL_AND_PURE_RESOURCE_CASES_ONLY" for r in results.values())
    result=dict(status="PASS_EIGHT_CAPACITY_AWARE_RESOURCES_AND_COMPLETE_PURE_REPLAY_ONLY" if passed else "FAIL",
        resource_cases=8,results=results,source_sha256=SOURCE,native_sha256=NATIVE,functions=1173,
        fixture_contract_sha256=CONTRACT,coordinator_sha256=coordinator_sha,
        original_fixed_window_failures_unchanged=True,budget_adaptive_retries=False,main_rerun=False,lifecycle_rerun=False,
        full_pytorch_rewrite_complete=False)
    dump(OUT/("report.json" if passed else "failure.json"),result)
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())
