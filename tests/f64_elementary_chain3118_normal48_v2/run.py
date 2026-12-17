#!/usr/bin/env python3
"""A new physical cold/native48/pure cohort; all original numerical readers are unchanged."""
import argparse,hashlib,importlib.util,inspect,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")
SOURCE=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
NATIVE="3720d4a4107d363938f8febbf106273c1ac2a90f7370ae6359865af777729ffe"
PROCESS="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole file")
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"whole input stable")
 return dict(bytes=z.st_size,sha256=h)
def dump(p,x):
 with Path(p).open("x") as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def good(r):
 return r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r["forced_cleanup"] and not r["cleanup_errors"]
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated wrapper")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("repository","observer","project","parent","compiler","linker-image16","output","archive-directory"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args()
 for n in ("repository","observer","project","parent","compiler","linker_image16"):
  setattr(a,n,getattr(a,n).resolve(strict=True))
 need(not a.output.exists(),"new physical cohort, never overwrite an earlier actual");a.output.mkdir(parents=True)
 need(not a.archive_directory.exists(),"fresh persistent archive directory");a.archive_directory.mkdir(parents=True)
 original=a.project/"tests/current_runtime_process.py";need(pin(original)["sha256"]==PROCESS,"complete original9586")
 spec=importlib.util.spec_from_file_location("original9586",original);supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
 needed=json.loads((HERE/"observer15-inputs.json").read_bytes())
 need(len(needed)==15 and set(x.name for x in a.observer.iterdir())==set(needed),"entire immutable15 observer package, no extra files")
 for name,expected in needed.items():need(pin(a.observer/name)==expected,"whole original observer input "+name)
 need(pin(a.parent)==PARENT,"entire independent unified3112 source")
 fixed=[original,a.parent,a.compiler,a.linker_image16,HERE/"run.py",HERE/"observer15-inputs.json",*(a.observer/n for n in needed)]
 inputs={str(q):pin(q) for q in fixed};dump(a.output/"inputs.json",inputs)
 kw=dict(cwd=a.repository,mirror_stderr=False)
 processes=[]
 def child(label,script,args,timeout):
  d=a.output/(label+"-process");d.mkdir()
  command=[sys.executable,"-I","-S","-B",str(script),*map(str,args)]
  inspect.signature(supervisor.execute).bind(command,d,timeout,**kw)
  dump(a.output/(label+"-request.json"),dict(command=command,cwd=str(a.repository),timeout_seconds=timeout))
  receipt=supervisor.execute(command,d,timeout,**kw)
  dump(a.output/(label+"-receipt.json"),receipt);processes.append(dict(label=label,receipt=receipt))
  return receipt
 def capture(label,root,include):
  name="HeptaTorch_F64_ElementaryChain3118_"+label+"_Cloud_r113_v2.zip"
  args=["--root",root,"--output",a.archive_directory/name]
  for q in include:args += ["--include",q]
  receipt=child(label+"-capture",a.observer/"archive.py",args,600)
  need(good(receipt),"complete original "+label+" archive/readback")
  return dict(archive=pin(a.archive_directory/name),manifest=pin((a.archive_directory/name).with_suffix(".manifest.json")),readback=pin((a.archive_directory/name).with_suffix(".readback.json")))
 paired=a.output/"paired"
 cold=child("cold",a.repository/"tools/current_runtime/f64_elementary_chain3118_v1/build.py",[
  "--project",a.repository,"--parent",a.parent,"--compiler",a.compiler,"--linker-image16",a.linker_image16,
  "--output",paired,"--timeout","900"],2400)
 cold_archive=capture("Cold",paired,[a.repository,HERE,a.parent,original,a.output/"cold-request.json",a.output/"cold-receipt.json",a.output/"cold-process"])
 need(good(cold),"new physical two-cold build termination")
 pair=json.loads((paired/"report.json").read_bytes());build=paired/"native-first"
 need(pair["status"]=="PASS_F64_ELEMENTARY_CHAIN3118_PAIRED_COLD_BUILD_ONLY" and pair["complete_products_identical"] and pair["complete_parent_inverse"] and pair["all_inputs_unchanged"] and pair["functions"]==3118 and pair["paired_artifacts"]==184,"all original paired cold predicates")
 need(pin(build/"runtime.hepta")==SOURCE and pin(build/"heptatorch")["sha256"]==NATIVE and pair["source"]==SOURCE and pair["native_sha256"]==NATIVE,"entire new physical source and ELF match the previous observed cold bytes")
 for name in ("native-first","native-second"):
  need(pair["builds"][name]["units"]==59 and len(pair["builds"][name]["artifacts"])==184,"entire original cold products")
 native=a.output/"native"
 argv=["--project",a.project,"--build",build,"--reference",a.project/"reference/observations.jsonl.gz","--reference-report",a.project/"reference/report.json","--output",native,"--source-sha256",SOURCE["sha256"],"--native-sha256",NATIVE,"--functions","3118"]
 nr=child("native48",a.observer/"native.py",argv,2400)
 native_archive=capture("Native48",native,[a.observer,a.project/"tests",a.project/"tools",a.project/"reference",build/"runtime.hepta",build/"heptatorch",build/"build.json",paired/"report.json",HERE,a.output/"native48-request.json",a.output/"native48-receipt.json",a.output/"native48-process"])
 need(good(nr),"complete original normal48 collector termination")
 report=json.loads((native/"report.json").read_bytes())
 need(report["cases"]==48 and report["source_functions"]==3118 and report["all_complete_inputs_unchanged"],"entire actual48 original numerical population")
 pure=a.output/"pure"
 pr=child("pure48",a.observer/"pure.py",["--project",a.project,"--native",native,"--reference",a.project/"reference/observations.jsonl.gz","--reference-report",a.project/"reference/report.json","--output",pure],2400)
 pure_archive=capture("Pure48",pure,[HERE,a.output/"pure48-request.json",a.output/"pure48-receipt.json",a.output/"pure48-process"])
 need(good(pr),"complete independent pure48 termination")
 replay=json.loads((pure/"report.json").read_bytes())
 need(replay["cases"]==48 and replay["frames"]==report["frames"] and replay["original_observed_gaps"]==report["observed_gaps"] and replay["original_native_failures_preserved"]==report["failed"] and replay["process_events"]==0 and replay["Torch_import_events"]==0 and replay["native_children_started"]==0,"same complete actual48 decisions and no spawned processes")
 need(all(pin(Path(q))==v for q,v in inputs.items()),"all complete bound inputs unchanged")
 summary=dict(schema="heptatorch.f64-elementary-chain3118.cloud-normal48.v2",
  status="MATCHED_ALL_ORIGINAL48_FINITE_FIELDS_WITH_PURE" if not report["failed"] else "COMPLETE_ORIGINAL48_WITH_OPEN_DIFFERENCES",
  actual_argv=sys.orig_argv,source=SOURCE,native=pin(build/"heptatorch"),cold_archive=cold_archive,native_archive=native_archive,pure_archive=pure_archive,
  cases=48,failed=report["failed"],observed_gaps=report["observed_gaps"],frames=report["frames"],complete_Owner_observations=report["complete_Owner_observations"],
  native_report=pin(native/"report.json"),pure_report=pin(pure/"report.json"),original_predicates_unchanged=True,previous_cloud_raw_gap_not_relabelled=True,
  process_receipts=processes,complete_AD_owner_semantic_model=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 dump(a.output/"summary.json",summary)
 print(json.dumps({k:v for k,v in summary.items() if k not in ("process_receipts","actual_argv")},sort_keys=True),flush=True)
 need(not report["failed"],"actual finite numerical differences remain; complete original failures retained")
if __name__=="__main__":main()
