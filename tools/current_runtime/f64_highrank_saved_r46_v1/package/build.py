#!/usr/bin/env python3
"""Cold-compile all 44 units and compare all 45 ELF products plus the complete link request."""
import argparse,json,struct,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portable import WATCH,encoded,need,pin,put,read,source_inputs,stable,tree
p=argparse.ArgumentParser(allow_abbrev=False)
for n in("inputs-sha256","reconstructed","compiler","linker","output"):p.add_argument("--"+n,required=True)
a=p.parse_args();P=Path(__file__).resolve().parent;index,C=source_inputs(P,a.inputs_sha256);R=Path(a.reconstructed).absolute();S=json.loads(read(R/"SOURCE_PROOF.json"));D=R/"candidate";need(S["status"]=="PASS_COMPLETE_SOURCE_AND_CLIENT_INVERSE"and S["source62"]==C["after_source62"]and S["limits"]==C["limits"],"complete reconstructed contract")
source=tree(D,C["after_source62"]);tree(R/"client14",C["active_client14"]);tree(R/"original57-client14",C["original57_client14"])
compiler=Path(a.compiler).absolute();linker=Path(a.linker).absolute();read(compiler,C["tools"]["compiler"]);read(linker,C["tools"]["linker"])
O=Path(a.output).absolute();need(not O.exists(),"fresh cold output");O.mkdir(parents=True);N=O/"native"
argv=[sys.executable,"-I","-B","-S",str(D/"tools/current_runtime/build.py"),"--manifest",str(D/"tools/current_runtime/source/manifest.json"),"--source-root",str(D/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(N)]
put(O/"REQUEST.json",encoded({"argv":argv,"source_inputs_sha256":a.inputs_sha256,"automatic_retry":False}));started=time.monotonic();result=subprocess.run(argv,capture_output=True,timeout=330,env={"PATH":""});process={"argv":argv,"exit_code":result.returncode,"stdout":put(O/"stdout.bin",result.stdout),"stderr":put(O/"stderr.bin",result.stderr),"stdout_EOF":True,"stderr_EOF":True,"seconds":time.monotonic()-started};put(O/"PROCESS.json",encoded(process));need(result.returncode==0 and not result.stderr,"actual cold builder completed")
raw=read(N/"build.json");B=json.loads(raw);need(B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==4148 and B["units_planned"]==44 and len(B["units"])==44 and len(B["processes"])==45 and not B["objects_reused"]and B["limits"]==C["limits"],"all actual cold processes")
processes={x["name"]:x for x in B["processes"]};need(len(processes)==45,"unique processes");manifest=json.loads(source["tools/current_runtime/source/manifest.json"]);units={x["name"]:x for x in manifest["units"]};objects=[];products={};external=0
need(read(N/"runtime.hepta")==source["tools/current_runtime/source/runtime.hepta"]and read(N/"manifest.json")==source["tools/current_runtime/source/manifest.json"],"full runtime/manifest reread")
for u in B["units"]:
 name=u["name"];b=read(N/(name+".o"),C["products"][name+".o"]);need(pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]},"compiler object identity")
 payload=source["tools/current_runtime/source/"+units[name]["path"]];need(read(N/(name+".hepta"))==payload,"full compiler source")
 rec=processes[name];need(rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and read(N/(name+".stderr"))==b"","complete compiler streams")
 need(rec["input_bytes"]==len(payload)and rec["input_sha256"]==pin(payload)["sha256"]and rec["stdout_bytes"]==len(b)and rec["stdout_sha256"]==pin(b)["sha256"],"full compiler input/output")
 off=struct.unpack_from("<Q",b,40)[0];width,count=struct.unpack_from("<HH",b,58)
 for i in range(count):
  row=struct.unpack_from("<IIQQQQIIQQ",b,off+i*width)
  if row[1]==4:need(row[9]==24 and row[5]%24==0,"whole ELF RELA");external+=row[5]//24
 objects.append(b);products[name+".o"]=pin(b)
request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects);need(read(N/"link.request.bin",C["link_request"])==request,"complete independently rebuilt link request")
image=read(N/"heptatorch",C["native"]);rec=processes["link"];need(rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and read(N/"link.stderr")==b"","complete linker streams")
need(rec["input_bytes"]==len(request)and rec["input_sha256"]==pin(request)["sha256"]and rec["stdout_bytes"]==len(image)and rec["stdout_sha256"]==pin(image)["sha256"],"linker input/output")
products["heptatorch"]=pin(image);need(products==C["products"]and len(products)==45 and external==21193,"all 45 expected products and external calls")
for name,original in(("stack-module-compiler",compiler),("stack-linker-session",linker)):need(read(N/"toolchain"/name)==read(original),"exact executable tool snapshot")
stable();report={"schema":"heptatorch.f64-highrank.portable-cold.r46.v1","status":"PASS_PORTABLE_COLD45_EXACT46_COMPARISONS","functions":4148,"units":44,"processes":45,"external_calls":21193,"native":{"path":str(N/"heptatorch"),**pin(image)},"build":{"path":str(N/"build.json"),**pin(raw)},"all45_ELF_products_match_qualified_image":True,"complete_link_request_matches":True,"all44_compiler_inputs_and_streams_reread":True,"all14limits_unchanged":True,"all_bound_bytes_and_nine_fields_unchanged":True,"products":products,"process":process,"inputs":WATCH,"behavior_reexecuted":False,"full_pytorch_rewrite_complete":False};rp=put(O/"REPORT.json",encoded(report));print(json.dumps({"status":report["status"],"report":rp,"native":report["native"],"build":report["build"]}),flush=True)
