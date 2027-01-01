#!/usr/bin/env python3
"""Prepare the full original39 native harness against this new CI af72 image; never run it here."""
import argparse,ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib,re
from pathlib import Path
def boot(name,filename,expected):
 p=Path(__file__).with_name(filename);b=p.read_bytes()
 if (len(b),hashlib.sha256(b).hexdigest())!=expected:raise ValueError("complete fixed helper "+filename)
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
C=boot("_fixed_af72_common","AF72_CI_COMMON.py",(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"))
F=boot("_fixed_af72_formal","DERIVE_FORMAL_CONTROLS.v2.py",(8960,"523ba2e1cbe58c0dffcb6e858351307557ed1e5fd6c73a7908f7e72fdb4b4768"))

INPUTS={"ALL75_ASSETS.json":{"bytes":2635411,"sha256":"add5ef9642a69bb57cdccc16b1fc33910bab40fe21aae0ac801a5854c17b6e70","git_blob_sha":"0671a7df855a223920c4349df573340d852e3472"},"FIXED_CASES.json":{"bytes":27581,"sha256":"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090","git_blob_sha":"17084e07ec99dce87a8bc1802772fb97062d453d"},"TORCH_ORACLE.json":{"bytes":142371,"sha256":"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca","git_blob_sha":"239f0a9858aaf9a3b458b5fe536e65fed3d81ebb"}}
TEMPLATE={"bytes":28726,"sha256":"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"}
IO={"bytes":7836,"sha256":"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"}
PLACEHOLDER='PREPARATION={"bytes":0,"sha256":"0000000000000000000000000000000000000000000000000000000000000000"}'
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("repo","ci-root","chain-root","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("head","suffix","unit"):p.add_argument("--"+n,required=True)
 a=p.parse_args();a.repo=C.clean(a.repo);a.ci_root=C.clean(a.ci_root);a.chain_root=C.clean(a.chain_root);a.output=C.clean(a.output)
 C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated preparation")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 C.need(resource.getrlimit(resource.RLIMIT_CPU)==(120,120),"original120CPU inherited from actual service")
 def timeout(s,f):raise TimeoutError("original180-second preparation deadline")
 signal.signal(signal.SIGALRM,timeout);signal.alarm(180);start=time.monotonic();cpu=time.process_time()
 C.need(not a.output.exists(),"new39-input preparation identity");a.output.mkdir(parents=True)
 report={"schema":"heptatorch.af72.same-run-native22-preparation-protocol.v1","head":a.head,"status":"FAIL","native_or_source_VM_executed":False,"full_SOURCE":False,"runtime_qualified":False}
 rows=[];watch={};failure=None
 try:
  before=C.observed_group(a.unit,2147483648,180,120,19);report["resource_before"]=before
  own,_=C.committed(a.repo,a.head,C.PREFIX+"/PREPARE_NATIVE22_CI.v2.py");C.need(own==Path(__file__).read_bytes(),"entire actual preparation controller")
  chain_raw,chain_row=C.read(a.chain_root/"REPORT.json");chain=C.parse(chain_raw)
  C.need(chain["status"]=="PASS_EXPLICIT_9D_C9A_AF72_COMPLETE113_AND_FORMAL_CONTROLS"and chain["head"]==a.head and chain["native_executed"]is False,"this new complete source chain")
  package=Path(chain["package"]);formal=a.chain_root/"formal";expected,derivation=F.generate(a.repo,a.head,package,formal,Path(chain["c9a_package"]))
  for name,b in expected.items():
   actual,row=C.read(formal/name);C.need(actual==b and row==chain["formal"]["controls"][name],"same newly generated complete formal control");watch[str(formal/name)]=row
  R,_=C.module("_actual_af72_complete_CI_resource",formal/"CI_NATIVE22_RESOURCES.py",C.pin(expected["CI_NATIVE22_RESOURCES.py"]))
  admission=C.admit_ci(a,R,watch)
  assets=None
  for name,w in INPUTS.items():
   raw,_=C.committed(a.repo,a.head,C.PREFIX+"/dependencies/"+name,w);rows.append(C.put(a.output/"inputs"/name,raw))
   if name=="ALL75_ASSETS.json":assets=C.parse(raw)
  C.need(len(assets["files"])==75,"all75 complete original assets")
  whole75=[];seen=set()
  for x in assets["files"]:
   C.need(x["path"]not in seen,"unique original asset");seen.add(x["path"]);raw=x["utf8"].encode()
   C.need(C.pin(raw)==C.ident(x),"every complete original75 body")
   whole75.append({"path":x["path"],**C.pin(raw),"git_blob_sha":C.git(raw)})
  for label,prefix,count in(("owner-root",assets["root"]+"/repository/tests/f64_rankn_fill_cross40_v4/",25),("original-observer",assets["root"]+"/observer-r53-v1/",14)):
   selected={x["path"][len(prefix):]:x["utf8"].encode()for x in assets["files"]if x["path"].startswith(prefix)}
   C.need(len(selected)==count,"all and only original source closure");index=C.parse(selected["source-index.json"])
   C.need(set(selected)==set(index["files"])|{"source-index.json"},"whole indexed original39 population")
   for name,raw in selected.items():
    rel=Path(name);C.need(not rel.is_absolute()and ".."not in rel.parts,"contained original closure")
    if name!="source-index.json":C.need(C.pin(raw)==index["files"][name],"whole indexed original source")
    rows.append(C.put(a.output/label/name,raw))
  native,native_row=C.read(Path(admission["binary"]),C.NATIVE);C.need(native[:4]==b"\x7fELF"and Path(admission["binary"]).stat().st_mode&0o111,"whole executable ELF")
  source,source_row=C.read(Path(admission["source"]),C.SOURCE)
  mr,machine_row=C.read(a.ci_root/"machine/result/REPORT.json");m=C.parse(mr);rows.append(C.put(a.output/"inputs/MACHINE_REPORT.json",mr))
  packed,proof_row=C.read(Path(m["complete_machine_proof"]["compressed"]["path"]),m["complete_machine_proof"]["compressed"])
  wanted=m["complete_machine_proof"]["decoded"];C.need(0<wanted["bytes"]<=268435456,"original proof byte bound")
  d=zlib.decompressobj();raw=d.decompress(packed,wanted["bytes"]+1)
  C.need(d.eof and not d.unused_data and not d.unconsumed_tail and C.pin(raw)==wanted,"complete actual machine proof checksum and EOF")
  whole=C.parse(raw);C.need(len(whole["units"])==64 and whole["native"]==m["native"]and whole["original_limits"]==C.CAPS,"same all64 proof")
  rows.append(C.put(a.output/"inputs/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",packed))
  nr,native_report_row=C.read(a.ci_root/"native/result/REPORT.json");rows.append(C.put(a.output/"inputs/NATIVE_BUILD_REPORT.json",nr))
  definitions={x[1]:x[0]for x in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",source.decode(),re.M|re.S)}
  C.need(len(definitions)==4524,"whole actual4524 source")
  for name in("dtype_width","u1524_rankn_where_promoted_dtype","u1524_rankn_where_command","u1524_rankn_where_tensor"):
   C.need(name in definitions,"whole fixed source contract");rows.append(C.put(a.output/"source-contracts"/(name+".hepta"),definitions[name].encode()))
  original=C.read(a.output/"owner-root/observer-basis/probe.py")[0];old="width={0:4,4:8,5:2,6:2}[dtype]";new="width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]"
  text=original.decode();C.need(text.count(old)==1,"one exact original width observer");derived=text.replace(old,new)
  C.need(derived.count(new)==1 and derived.replace(new,old)==text,"complete reader inverse");ast.parse(derived)
  rows.append(C.put(a.output/"controls/DERIVED_RANKN_OWNER_READER.py",derived.encode()))
  rows.append(C.dump(a.output/"controls/OWNER_READER_SOURCE_RELATION.json",{"before":C.pin(original),"after":C.pin(derived.encode()),"before_utf8":text,"after_utf8":derived,"edits":[{"before":old,"after":new}],"whole_forward_inverse":True,"native_runtime_changed":False}))
  helper,_=C.committed(a.repo,a.head,C.PREFIX+"/NATIVE_IO_CAPTURE.py",IO);rows.append(C.put(a.output/"controls/NATIVE_IO_CAPTURE.py",helper))
  template,template_row=C.committed(a.repo,a.head,C.PREFIX+"/RUN_NATIVE22.template.py",TEMPLATE)
  for p in a.output.rglob("*.py"):ast.parse(C.read(p)[0],filename=str(p))
  plan=C.parse(C.read(a.output/"inputs/FIXED_CASES.json",INPUTS["FIXED_CASES.json"])[0]);oracle=C.parse(C.read(a.output/"inputs/TORCH_ORACLE.json",INPUTS["TORCH_ORACLE.json"])[0])
  C.need(len(plan["cases"])==len(oracle["cases"])==22 and plan["cases"][8]["left"]["strides"][0]==9223372036854775807,"same22 and exact2^63-1 boundary")
  C.need(oracle["status"]=="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"and sum(x["status"]=="RETURNED"for x in oracle["cases"])==20,"all original20 success plus2 errors")
  for row in [*watch.values(),native_row,source_row,machine_row,proof_row,native_report_row,chain_row]:C.same(row)
  after=C.observed_group(a.unit,2147483648,180,120,19);C.same_preparation(before,after)
  C.need(time.monotonic()-start<=180 and time.process_time()-cpu<=120,"original complete preparation budget")
  preparation={"schema":"heptatorch.where.native22.exact-original-harness-preparation.v1","status":"PASS_ALL_ORIGINAL39_HARNESS_FILES_AND_COMPLETE_SAME_PROFILE_NATIVE_BINDINGS","files":rows,"complete_original75":whole75,"original_closure_files":39,"native":native_row,"source":source_row,"machine":machine_row,"machine_proof":proof_row,"native_build":native_report_row,"original14_caps":C.CAPS,"resource":after,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"model_or_native_executed":False,"registry_or_defaults_changed":False,"qualification_inherited":False,"source_contracts_extracted_from_whole_fixed_source":True,"head":a.head,"execution_origin":"new-independent-CI-execution","same_run_original_gate_admission":admission["proof_summary"]}
  prep=C.dump(a.output/"PREPARATION_REPORT.json",preparation)
  t=template.decode();replacement="PREPARATION="+json.dumps(C.ident(prep),separators=(",",":"))
  C.need(t.count(PLACEHOLDER)==1,"single unusable preparation placeholder");rendered=t.replace(PLACEHOLDER,replacement)
  C.need(rendered.replace(replacement,PLACEHOLDER)==t,"complete new worker preparation identity inverse");ast.parse(rendered)
  worker=C.put(a.output/"controls/RUN_NATIVE22.py",rendered.encode())
  relation=C.dump(a.output/"RENDERED_WORKER_RELATION.json",{"before":template_row,"after":worker,"edit":{"before":PLACEHOLDER,"after":replacement},"complete_forward_inverse":True,"all_original_native22_and_Owner_algorithms_unchanged":True,"preparation":prep})
  report.update(status="PASS_NEW_AF72_ORIGINAL39_PREPARATION_ONLY",preparation=prep,worker=worker,worker_relation=relation,chain=chain_row,whole_prerequisites=watch,resource_after=after,elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
 except BaseException:report["error"]=traceback.format_exc();failure=True
 finally:signal.alarm(0)
 r=C.dump(a.output/"PROTOCOL_REPORT.json",report);print(json.dumps({"status":report["status"],"report":C.ident(r),"error":report.get("error")},sort_keys=True),flush=True)
 return int(bool(failure))
if __name__=="__main__":raise SystemExit(main())
