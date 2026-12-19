#!/usr/bin/env python3
"""Run unchanged projection/partition/portable builders twice within their original limits."""
import argparse,hashlib,json,stat,subprocess,sys,time
from pathlib import Path
SOURCE=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,obj):
 with path.open("x") as stream:stream.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source","base","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--compiler",type=Path,required=True);p.add_argument("--linker",type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 source=a.source.resolve(strict=True);base=a.base.resolve(strict=True);out=a.output.absolute()
 assert pin(source.read_bytes())==SOURCE
 package=base/"package";frozen=package/"capacity/frozen-builder/tools/current_runtime";inputs=base/"inputs"
 project=package/"project.py";partition=package/"capacity/partition.py";builder=frozen/"integrated_is_set_to1317_v1/build_portable.py";portable=frozen/"linker_image16_v1/portable.py"
 compiler=a.compiler.resolve(strict=True);linker=a.linker.resolve(strict=True)
 admitted={str(path):pin(path.read_bytes()) for path in (source,project,partition,builder,portable,compiler,linker,frozen/"integrated_is_set_to1317_v1/rng03.hepta",frozen/"integrated_is_set_to1317_v1/owners.hepta")}
 out.mkdir(exist_ok=False,parents=True);phases=[]
 def run(name,args):
  before=time.monotonic();argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  phase=out/(name+"-control");phase.mkdir();save(phase/"request.json",dict(argv=argv,timeout_seconds=1200,env={"PATH":""}))
  result=subprocess.run(argv,capture_output=True,timeout=1200,env={"PATH":""})
  (phase/"stdout.bin").write_bytes(result.stdout);(phase/"stderr.bin").write_bytes(result.stderr)
  terminal=dict(name=name,args=argv,returncode=result.returncode,timeout_seconds=1200,seconds=time.monotonic()-before,stdout=pin(result.stdout),stderr=pin(result.stderr),both_eof=True)
  save(phase/"terminal.json",terminal);phases.append(terminal);save(out/("phases-through-"+name+".json"),phases)
  print(json.dumps(terminal,sort_keys=True),flush=True);assert result.returncode==0,name
 run("project",[project,"--source",source,"--source-sha256",SOURCE["sha256"],"--builder",builder,"--output",out/"reachable"])
 run("partition",[partition,"--runtime",out/"reachable/aggregate.hepta","--rng",frozen/"integrated_is_set_to1317_v1/rng03.hepta","--owners",frozen/"integrated_is_set_to1317_v1/owners.hepta","--name","scalar67-leafview-ad3836","--prefix","joint3836v1","--output",out/"partition"])
 assert len(json.loads((out/"partition/manifest.json").read_bytes())["units"])==31,"original 31-unit boundary"
 for name in ("native-first","native-second"):
  run(name,[portable,"--manifest",out/"partition/manifest.json","--source-root",out/"partition","--compiler",compiler,"--linker",linker,"--output",out/name])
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
 assert len(json.loads((out/"partition/manifest.json").read_bytes())["units"])==31,"original 31-unit boundary"
 for name in ("native-first","native-second"):
  report=json.loads((out/name/"build.json").read_bytes())
  assert report["link_exit"]==0 and report["all_inputs_unchanged"] and not report["objects_reused"]
  assert report["native_bytes"]<=16*1024*1024
  receipts.append(dict(path=name+"/build.json",**pin((out/name/"build.json").read_bytes())))
 for path,want in admitted.items():assert pin(Path(path).read_bytes())==want
 native=pin((out/"native-first/heptatorch").read_bytes());projected=pin((out/"reachable/aggregate.hepta").read_bytes())
 report=dict(schema="heptatorch.joint3836.paired-native.v1",status="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY",source=SOURCE,projected_source=projected,native=native,products=rows,products_count=len(rows),all_products_whole_bytes_and_modes_identical=True,build_reports=receipts,inputs=admitted,all_inputs_unchanged=True,unchanged_portable_builders=True,original_phase_timeout_seconds=1200,original_native_image_limit_bytes=16777216,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 save(out/"paired.json",report)
 print(json.dumps({k:v for k,v in report.items() if k not in ("products","inputs")},sort_keys=True),flush=True)
if __name__=="__main__":main()
