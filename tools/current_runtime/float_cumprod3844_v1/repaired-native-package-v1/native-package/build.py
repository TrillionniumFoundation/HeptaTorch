#!/usr/bin/env python3
"""Run unchanged projection/partition/portable builders twice within their original limits."""
import argparse,hashlib,json,stat,subprocess,sys,time
from pathlib import Path
SOURCE=dict(bytes=12608599,sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
PROJECTION_LOCK=dict(bytes=2889,sha256="f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
def projection_inputs(root,canonical):
 lock_raw=(root/"source-lock.json").read_bytes();assert pin(lock_raw)==PROJECTION_LOCK
 lock=json.loads(lock_raw);rows=lock["files"];assert len(rows)==13
 expected={r["path"]for r in rows}|{"source-lock.json"}
 assert len(expected)==14 and not any(p.is_symlink()for p in root.rglob("*"))
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==expected
 records=[(root/r["path"],{k:r[k]for k in("bytes","sha256")})for r in rows]+[(root/"source-lock.json",PROJECTION_LOCK),(canonical,CANONICAL)]
 ledger={}
 for path,want in records:
  before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
  raw=path.read_bytes();after=path.lstat()
  assert all(getattr(before,k)==getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
  assert len(raw)==before.st_size and pin(raw)==want
  ledger[str(path)]=want
 return ledger
def save(path,obj):
 with path.open("x") as stream:stream.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source","parent-source","base","output","projection-package","canonical-source","repair-package"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--compiler",type=Path,required=True);p.add_argument("--linker",type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 source=a.source.resolve(strict=True);base=a.base.resolve(strict=True);out=a.output.absolute()
 assert pin(source.read_bytes())==SOURCE
 package=base/"package";frozen=package/"capacity/frozen-builder/tools/current_runtime";inputs=base/"inputs"
 projection_root=a.projection_package.resolve(strict=True);canonical=a.canonical_source.resolve(strict=True)
 project=projection_root/"project.py";partition=package/"capacity/partition.py";builder=frozen/"integrated_is_set_to1317_v1/build_portable.py";portable=frozen/"linker_image16_v1/portable.py"
 compiler=a.compiler.resolve(strict=True);linker=a.linker.resolve(strict=True)
 admitted={str(path):pin(path.read_bytes()) for path in (source,project,partition,builder,portable,compiler,linker,frozen/"integrated_is_set_to1317_v1/rng03.hepta",frozen/"integrated_is_set_to1317_v1/owners.hepta")}
 admitted.update(projection_inputs(projection_root,canonical))
 repair=a.repair_package.resolve(strict=True);checker=Path(__file__).with_name("check_repaired.py")
 admitted.update({str(p):pin(p.read_bytes())for p in repair.rglob("*")if p.is_file()})
 admitted[str(checker)]=pin(checker.read_bytes());admitted[str(a.parent_source.resolve(strict=True))]=pin(a.parent_source.read_bytes())
 assert pin(a.parent_source.read_bytes())==dict(bytes=12592828,sha256="215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1")
 out.mkdir(exist_ok=False,parents=True);phases=[]
 def run(name,args):
  before=time.monotonic();argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  phase=out/(name+"-control");phase.mkdir();save(phase/"request.json",dict(argv=argv,timeout_seconds=1200,env={"PATH":""}))
  result=subprocess.run(argv,capture_output=True,timeout=1200,env={"PATH":""})
  (phase/"stdout.bin").write_bytes(result.stdout);(phase/"stderr.bin").write_bytes(result.stderr)
  terminal=dict(name=name,args=argv,returncode=result.returncode,timeout_seconds=1200,seconds=time.monotonic()-before,stdout=pin(result.stdout),stderr=pin(result.stderr),both_eof=True)
  save(phase/"terminal.json",terminal);phases.append(terminal);save(out/("phases-through-"+name+".json"),phases)
  print(json.dumps(terminal,sort_keys=True),flush=True);assert result.returncode==0,name
 run("project",[project,"--source",source,"--source-sha256",SOURCE["sha256"],"--builder",builder,"--output",out/"reachable","--canonical-source",canonical,"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"]])
 run("partition",[partition,"--runtime",out/"reachable/aggregate.hepta","--rng",frozen/"integrated_is_set_to1317_v1/rng03.hepta","--owners",frozen/"integrated_is_set_to1317_v1/owners.hepta","--name","original35_joint3836_retain800_v1","--prefix","retain800v1","--output",out/"original-partition"])
 run("repair",[repair/"repair.py","--capacity-basis",package/"capacity","--original-partition",out/"original-partition","--runtime",out/"reachable/aggregate.hepta","--output",out/"repaired"])
 run("complete-source",[checker,"--source",source,"--parent-source",a.parent_source.resolve(strict=True),"--projection-package",projection_root,"--projection",out/"reachable","--repair",out/"repaired","--canonical",canonical,"--output",out/"complete-source.json"])
 assert len(json.loads((out/"repaired/partition/manifest.json").read_bytes())["units"])==31,"original 31-unit boundary"
 for name in ("native-first","native-second"):
  run(name,[portable,"--manifest",out/"repaired/partition/manifest.json","--source-root",out/"repaired/partition","--compiler",compiler,"--linker",linker,"--output",out/name])
 def products(directory):
  return {p.name:p for p in directory.iterdir() if p.is_file() and (p.suffix in (".o",".hepta") or p.name in ("link.request.bin","manifest.json","heptatorch"))}
 first,second=products(out/"native-first"),products(out/"native-second")
 assert set(first)==set(second) and "heptatorch" in first and "link.request.bin" in first and "manifest.json" in first
 assert len(first)==66,"all original 66 complete products"
 rows=[]
 for name in sorted(first):
  raw=first[name].read_bytes();assert raw==second[name].read_bytes(),name
  mode=stat.S_IMODE(first[name].stat().st_mode);assert mode==stat.S_IMODE(second[name].stat().st_mode),name
  rows.append(dict(path=name,mode=mode,**pin(raw)))
 receipts=[]
 assert len(json.loads((out/"repaired/partition/manifest.json").read_bytes())["units"])==31,"original 31-unit boundary"
 for name in ("native-first","native-second"):
  report=json.loads((out/name/"build.json").read_bytes())
  assert report["link_exit"]==0 and report["all_inputs_unchanged"] and not report["objects_reused"]
  assert report["native_bytes"]<=16*1024*1024
  receipts.append(dict(path=name+"/build.json",**pin((out/name/"build.json").read_bytes())))
 for path,want in admitted.items():assert pin(Path(path).read_bytes())==want
 native=pin((out/"native-first/heptatorch").read_bytes());projected=pin((out/"reachable/aggregate.hepta").read_bytes())
 report=dict(schema="heptatorch.cumprod3844-retain800.paired-native.v1",status="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY",source=SOURCE,projected_source=projected,projection_package=PROJECTION_LOCK,canonical=CANONICAL,native=native,products=rows,products_count=len(rows),all_products_whole_bytes_and_modes_identical=True,build_reports=receipts,inputs=admitted,all_inputs_unchanged=True,unchanged_portable_builders=True,original_phase_timeout_seconds=1200,original_native_image_limit_bytes=16777216,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 save(out/"paired.json",report)
 print(json.dumps({k:v for k,v in report.items() if k not in ("products","inputs")},sort_keys=True),flush=True)
if __name__=="__main__":main()
