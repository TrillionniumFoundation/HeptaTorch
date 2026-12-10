#!/usr/bin/env python3
"""One actual four-layer source seal followed by one independently rebuilt native pair."""
import hashlib,json,pathlib,subprocess,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch"
OWNED=ROOT/"tools/current_runtime/integrated_activation1083"
OUT=BASE/"integrated-activation1083/attempt-v1"
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
PARENT=BASE/"integrated-activation1063/attempt-v1/sealed-v1/aggregate.hepta"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
PINS={
 "project.py":"427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d",
 "source_controls.py":"903542dcc8762b1faa9124bef26894702ce0f63e27b344586bd391b586f4c095",
 "seal.py":"ede8424177e23cf139ed51b3a50896fcdaaa92c70327f5788b345c7ae1cc290e",
 "build_pair.py":"8ac573f090aa3ff9affbe7993746ca2b8e5b7bd43fd5ddb5ac4f4830e4ce0741",
 "build-driver-derivation.json":"3cf8cec19f204cf92501f29963b9d3071b3b5b0e40a7c13bc647679acbdc99fc",
 "qualify_mish.py":"7b72079abce7c32516afeb38ef8ea9b41e03708fc6b2c2a41ced1ddde59e239c",
 "read_mish_record.py":"35cf81c523705597cbcd40d73ca9cafdf2fef07bcce2e8186a01ef1177410855",
 "qualification-derivation.json":"1da3cef4972cf8c653233043c876b73abe00c67b399193b0221fcafc3a06d652",
}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def need(value,message):
 if not value:raise AssertionError(message)
OUT.mkdir(parents=True,exist_ok=False)
logs=OUT/"coordinator-logs";logs.mkdir();processes=[]
def unchanged():need(all(sha(OWNED/name)==digest for name,digest in PINS.items()),"all fixed actual source drivers unchanged")
def stage(name,argv,timeout):
 unchanged();command=[str(x) for x in argv];start=time.monotonic()
 stdout=logs/(name+".stdout");stderr=logs/(name+".stderr")
 print(json.dumps(dict(stage=name,status="RUNNING",argv=command)),flush=True)
 with stdout.open("xb") as out,stderr.open("xb") as err:
  child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=timeout,check=False)
 row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,
  timeout_seconds=timeout,timed_out=False,stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
  stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_EOF=True,stderr_EOF=True)
 processes.append(row);save(logs/(name+".process.json"),row);save(OUT/"coordinator-processes.json",processes)
 print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual source/cold dependency failed: "+name);unchanged()
try:
 unchanged()
 need(sha(PARENT)=="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14","entire actual1063 parent")
 stage("source-seal",[PURE,"-I","-S","-B",OWNED/"seal.py","--parent-source",PARENT,
  "--output-source",OUT/"sealed-v1/aggregate.hepta"],1800)
 need(sha(OUT/"sealed-v1/aggregate.hepta")==SOURCE,"entire preflighted four-layer candidate")
 proof=json.loads((OUT/"sealed-v1/aggregate.source-proof.json").read_bytes())
 need(proof["whole_actual_to_original800_source_chain_verified"] and proof["functions"]==1083,
      "full original800 source chain before any cold compiler invocation")
 stage("two-cold-build-pair",[PURE,"-I","-S","-B",OWNED/"build_pair.py","--parent-source",PARENT,
  "--fixed858-source",FIXED/"candidate/aggregate.hepta","--compiler",FIXED/"inputs/stack-module-compiler",
  "--linker",FIXED/"inputs/generator-session-linker","--output",OUT/"two-cold"],18000)
 pair=json.loads((OUT/"two-cold/report.json").read_bytes())
 need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["functions"]==1083
      and pair["source_sha256"]==SOURCE,"complete actual1083 independent cold pair")
 result=dict(status="PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY",functions=1083,
  source_sha256=SOURCE,source_contract_sha256=sha(OWNED/"source-contract.json"),
  native_sha256=pair["native_sha256"],pair_report_sha256=sha(OUT/"two-cold/report.json"),
  processes=processes,native_runtime_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
  native_runtime_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False))
 raise
