"""Verify the pinned R54 entry from an isolated repository layout."""
import hashlib,json,os,resource,signal,subprocess,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete created bytes")
 return dict(path=str(p),**pin(b))
def main(q):
 resource.setrlimit(resource.RLIMIT_CPU,(40,40));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
 t=time.monotonic();cpu=time.process_time();out=Path(q["output"]);need(out.is_absolute()and not out.exists()and all(not p.is_symlink()for p in(out,*out.parents)),"fresh test output");out.mkdir()
 source=Path(q["package_root"]);lr=(source/"tools/current_runtime/r50.py").read_bytes();need(pin(lr)==q["loader"],"original loader bytes")
 L=types.ModuleType("_original_loader");L.__file__=str(source/"tools/current_runtime/r50.py");exec(compile(lr,L.__file__,"exec"),L.__dict__)
 package=source/"runtime/current110_r54";ir=L.read_regular(package/"SOURCE_INDEX.json");cr=L.read_regular(package/"COMPOSITION_INDEX.json");transport=L.read_regular(package/"SOURCE.tar.xz.base64")
 need(pin(ir)==q["index"]and pin(cr)==q["composition"]and pin(transport)==q["transport"],"complete original package")
 er=q["entry_whole_utf8"].encode();need(pin(er)==q["entry"],"frozen entry")
 repo=out/"repository";loader=repo/"tools/current_runtime/r50.py";entry=repo/"tools/current_runtime/r54.py"
 put(loader,lr);put(entry,er);parts={("SOURCE.tar.xz.base64.%03d"%(i//1000000)):transport[i:i+1000000]for i in range(0,len(transport),1000000)}
 def make_package(path,index_raw=ir,mutant=None):
  put(path/"SOURCE_INDEX.json",index_raw);put(path/"COMPOSITION_INDEX.json",cr)
  for name,b in parts.items():
   if mutant=="missing-part"and name==sorted(parts)[-1]:continue
   if mutant=="changed-archive"and name==sorted(parts)[0]:
    b=b[:1000]+(b"A"if b[1000:1001]!=b"A"else b"B")+b[1001:]
   put(path/name,b)
 actual_package=repo/"runtime/current110_r54";make_package(actual_package)
 runs=[]
 def run(label,arguments,expected,error=None,output=None):
  command=[sys.executable,"-I","-S","-B",str(entry),*arguments];started=time.monotonic()
  process=subprocess.run(command,cwd=repo,env={},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
  row=dict(label=label,command=command,exit_code=process.returncode,elapsed_seconds=time.monotonic()-started,stdout=process.stdout.decode(),stderr=process.stderr.decode(),stdout_bytes=pin(process.stdout),stderr_bytes=pin(process.stderr),timeout_seconds=20)
  need(process.returncode==expected,"expected entry exit "+label)
  if expected==0:need(not process.stderr and json.loads(process.stdout)["status"]=="PASS_SOURCE_RESTORE","complete source-only entry")
  else:
   failure=json.loads(process.stderr);need(failure["status"]=="FAIL"and failure["error"]==error,"exact rejection "+label)
   need(output is not None and not output.exists(),"no rejected output created")
  runs.append(row)
 restored=out/"restored"
 run("fresh-checkout-source-restore",["--output",str(restored),"--source-only"],0)
 index=L.parse(ir);restored_pins={}
 for name,p in index["files"].items():
  b=L.read_regular(restored/"candidate"/name);need(pin(b)==p,"all110 actual entry member "+name);restored_pins[name]=pin(b)
 need(len(restored_pins)==110 and sum(x["bytes"]for x in restored_pins.values())==32993978,"full current population")
 original_report=L.parse(L.read_regular(restored/"REPORT.json"));provenance=L.parse(L.read_regular(restored/"R54_ENTRY.json"))
 need(original_report["status"]=="PASS_SOURCE_RESTORE"and original_report["all110_source_files_rechecked"]is True,"actual original restore")
 need(provenance["source_index"]==q["index"]and provenance["source_composition"]==q["composition"]and provenance["original_loader"]==q["loader"]and provenance["all110_members_verified_by_original_loader"]is True,"exact R54 entry provenance")
 for label,mutant,error in(("changed-archive","changed-archive","source archive identity mismatch"),("missing-part","missing-part","complete exact archive part set required"),("changed-index",None,"current R54 source index identity mismatch")):
  bad=out/label;make_package(bad,ir+b"\n"if label=="changed-index"else ir,mutant);target=out/(label+"-output")
  run(label,["--package",str(bad),"--output",str(target),"--source-only"],1,error,target)
 contained=actual_package/"refused-output"
 run("output-within-package",["--output",str(contained),"--source-only"],1,"output must be fresh and outside the original source package",contained)
 need(L.read_regular(package/"SOURCE_INDEX.json")==ir and L.read_regular(package/"COMPOSITION_INDEX.json")==cr and L.read_regular(package/"SOURCE.tar.xz.base64")==transport and L.read_regular(loader)==lr and L.read_regular(entry)==er,"complete initial files unchanged")
 for name,b in parts.items():need(L.read_regular(actual_package/name)==b,"all complete published parts unchanged")
 report=dict(schema="heptatorch.r54.portable-entry.actual-test.v1",status="PASS_FRESH110_ENTRY_AND4_REJECTIONS",entry=pin(er),original_loader=pin(lr),index=pin(ir),composition=pin(cr),archive=index["archive"],transport=pin(transport),published_parts={n:dict(path=str(actual_package/n),**pin(b))for n,b in parts.items()},isolated_repository=str(repo),positive=1,negative=4,all110_restored=restored_pins,all_source_bytes=32993978,all_original_package_files_unchanged=True,runs=runs,original_restore_report=original_report,entry_provenance=provenance,elapsed_seconds=time.monotonic()-t,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=40,alarm_seconds=60,outer_seconds=65,memory_bytes=1073741824),SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,full_pytorch_rewrite_complete=False)
 rr=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr,positive=1,negative=4),sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main(json.loads(sys.stdin.buffer.read()))
