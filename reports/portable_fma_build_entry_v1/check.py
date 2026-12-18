import hashlib,json,os,shlex,stat,subprocess,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin);os.umask(0o022)
out=Path("/tmp/HeptaTorch-portable-fma-make-entry-H-v1");out.mkdir(exist_ok=False)
root=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
before=payload["original"].encode();after=payload["candidate"].encode();inverse=payload["inverse"]
need(pin(before)==inverse["original"] and pin(after)==inverse["derived"],"whole Make input identities")
append=inverse["appended_targets"].encode();insertion=inverse["variable_insertion"]
need(after.endswith(append),"exact target suffix")
restored=after[:-len(append)].replace((insertion["after"]+insertion["content"]).encode(),insertion["after"].encode(),1)
need(restored==before,"entire original Makefile inverse")
with (out/"Makefile").open("xb") as f:f.write(after)
save(out/"request.json",payload)
overrides=["UNIFIED3395_FMA_SOURCE_OUTPUT=/tmp/fma source path","UNIFIED3395_FMA_OUTPUT=/tmp/fma native path","UNIFIED_COMPILER=/tmp/compiler path","UNIFIED_LINKER=/tmp/linker path"]
records={}
for target,wanted in (("unified3395-fma-source",1),("unified3395-fma-runtime",2)):
 argv=["make","--no-print-directory","-n","-j4","-f",str(out/"Makefile"),target,*overrides]
 save(out/(target+"-request.json"),dict(argv=argv,cwd=str(root),timeout_seconds=30))
 result=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
 for channel,raw in (("stdout",result.stdout),("stderr",result.stderr)):
  with (out/(target+"."+channel)).open("xb") as f:f.write(raw)
 need(result.returncode==0 and result.stderr==b"","actual Make dry run")
 joined=result.stdout.decode().replace("\\\n"," ")
 commands=[shlex.split(line) for line in joined.splitlines() if line.strip()]
 need(len(commands)==wanted,"exact command population")
 need(commands[0]==["python3","-I","-S","-B","tools/current_runtime/portable_training_f32_tanh_vjp_v1/compose.py","--output","/tmp/fma source path"],"actual source invocation with quoted space")
 if wanted==2:
  need(commands[1]==["python3","-I","-S","-B","tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1/build.py","--source-work","/tmp/fma source path","--compiler","/tmp/compiler path","--linker","/tmp/linker path","--output","/tmp/fma native path"],"source precedes actual paired native invocation under parallel Make")
 records[target]=dict(exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),commands=commands)
need((out/"Makefile").read_bytes()==after,"Make input unchanged")
report=dict(status="PASS_COMPLETE_FMA_MAKE_INVERSE_AND_PARALLEL_DRY_RUN",original=pin(before),candidate=pin(after),whole_original_inverse=True,targets=records,native_or_source_producer_rerun=False,numerical_qualification_transferred=False)
save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
