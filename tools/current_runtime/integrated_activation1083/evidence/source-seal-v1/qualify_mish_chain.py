#!/usr/bin/env python3
"""Continue the one frozen1083 cold job with actual Mish execution and pure replay."""
import hashlib,json,os,pathlib,subprocess,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch"
OWNED=ROOT/"tools/current_runtime/integrated_activation1083"
ATTEMPT=BASE/"integrated-activation1083/attempt-v1"
OUTPUT=BASE/"integrated-activation1083/mish-qualification-v1"
POOL=BASE/"native-activation-oracle-v1"
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
CONTRACT="611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b"
QUALIFIER="7b72079abce7c32516afeb38ef8ea9b41e03708fc6b2c2a41ced1ddde59e239c"
READER="35cf81c523705597cbcd40d73ca9cafdf2fef07bcce2e8186a01ef1177410855"

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def need(value,message):
    if not value:raise AssertionError(message)

OUTPUT.mkdir(parents=True,exist_ok=False)
logs=OUTPUT/"coordinator-logs";logs.mkdir()
processes=[]
native_started=False
try:
    need(sha(OWNED/"source-contract.json")==CONTRACT
         and sha(OWNED/"qualify_mish.py")==QUALIFIER
         and sha(OWNED/"read_mish_record.py")==READER,"complete frozen source/producer/reader pins")
    dependency=dict(status="WAITING_FOR_ONE_ACTUAL_COLD_PAIR",job_id="1a26033b627-10ced-4146",
        path=str(ATTEMPT),source_sha256=SOURCE,automatic_native_retries=False)
    save(OUTPUT/"dependency.json",dependency);print(json.dumps(dependency),flush=True)
    started=time.monotonic()
    while not (ATTEMPT/"chain.json").exists():
        if (ATTEMPT/"failure.json").exists():
            raise RuntimeError("actual frozen1083 cold dependency failed; no native launch")
        if time.monotonic()-started>21600:
            raise TimeoutError("one actual cold dependency did not complete within21600 seconds")
        time.sleep(5)
    chain=json.loads((ATTEMPT/"chain.json").read_bytes())
    pair_root=ATTEMPT/"two-cold";pair=json.loads((pair_root/"report.json").read_bytes())
    need(chain["status"]=="PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY"
         and chain["source_sha256"]==SOURCE and chain["source_contract_sha256"]==CONTRACT
         and chain["pair_report_sha256"]==sha(pair_root/"report.json")
         and pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["functions"]==1083
         and pair["source_sha256"]==SOURCE and pair["native_sha256"]==chain["native_sha256"],
         "complete actual chain and cold pair before any numerical execution")
    builds=[pair_root/"native-1",pair_root/"native-2"]
    need([sha(p/"build.json") for p in builds]==pair["build_sha256"],"entire actual build receipts")
    env=dict(os.environ)
    env.update(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",ATEN_CPU_CAPABILITY="avx2",
        OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    def stage(name,argv,timeout):
        argv=[str(x) for x in argv]
        stdout=logs/(name+".stdout");stderr=logs/(name+".stderr");started=time.monotonic()
        print(json.dumps(dict(stage=name,status="RUNNING",argv=argv)),flush=True)
        with stdout.open("xb") as out,stderr.open("xb") as err:
            result=subprocess.run(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                timeout=timeout,check=False)
        row=dict(name=name,argv=argv,cwd=str(ROOT),exit_code=result.returncode,
            seconds=time.monotonic()-started,timeout_seconds=timeout,timed_out=False,
            stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
            stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_EOF=True,stderr_EOF=True)
        processes.append(row);save(logs/(name+".process.json"),row);save(OUTPUT/"coordinator-processes.json",processes)
        print(json.dumps(row,sort_keys=True),flush=True)
        need(result.returncode==0,"actual1083 Mish stage failed: "+name)
    native_started=True
    stage("strict-native-producer",[POOL/"oracle/bin/python","-I","-B",OWNED/"qualify_mish.py",
        "--build",builds[0],"--second-build",builds[1],"--output",OUTPUT/"qualification",
        "--oracle-lock",POOL/"strict-oracle.lock",
        "--expected-first-build-sha256",pair["build_sha256"][0],
        "--expected-second-build-sha256",pair["build_sha256"][1],
        "--expected-qualifier-sha256",QUALIFIER],14400)
    report_path=OUTPUT/"qualification/report.json"
    report=json.loads(report_path.read_bytes())
    need(report["status"]=="PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE"
         and report["functions"]==1083 and report["source_sha256"]==SOURCE
         and report["native_sha256"]==pair["native_sha256"],"complete actual producer result")
    stage("complete-pure-reader",[POOL/"python-base/bin/python3.12","-I","-S","-B",
        OWNED/"read_mish_record.py","--directory",OUTPUT/"qualification",
        "--expected-report-sha256",sha(report_path),"--output",OUTPUT/"readback"],14400)
    reader_path=OUTPUT/"readback/report.json";reader=json.loads(reader_path.read_bytes())
    need(reader["status"]=="PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
         and reader["source_sha256"]==SOURCE and reader["native_sha256"]==pair["native_sha256"],
         "complete pure replay of actual1083 numerical and physical execution")
    need(sha(OWNED/"source-contract.json")==CONTRACT and sha(OWNED/"qualify_mish.py")==QUALIFIER
         and sha(OWNED/"read_mish_record.py")==READER,"all original entry sources unchanged")
    result=dict(status="PASS_INTEGRATED1083_MISH_BOUNDED_QUALIFICATION",
        source_sha256=SOURCE,native_sha256=pair["native_sha256"],functions=1083,
        native_report_sha256=sha(report_path),reader_report_sha256=sha(reader_path),
        source_contract_sha256=CONTRACT,processes=processes,
        other_component_qualifications_transferred=False,full_pytorch_rewrite_complete=False)
    save(OUTPUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
    save(OUTPUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
        native_stage_started=native_started,processes=processes,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False))
    raise
