#!/usr/bin/env python3
"""Archive completed SOURCE and actual binding evidence; do not run any qualification or restored code."""
import argparse,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
Q=T/"logsoftmax_private_nan1257_runtime_qualification_v1"
S=B/"logsoftmax-private-nan1257-runtime-source-v1"
I=B/"logsoftmax-private-nan1257-runtime-source-install-v1"
A=B/"exact1247-original35-actual-binding-v1"
P=B/"publication-logsoftmax1257-runtime-source-and-exact1247-original35-binding-v1"
E="evidence/logsoftmax1257-runtime-source-and-exact1247-original35-binding-v1"
SCHEMA="heptatorch.logsoftmax1257.runtime-source-and-original35-binding-evidence.v1"
RESTORE=C/"restore-logsoftmax1257-runtime-source-and-binding-v1.py"
RPIN="7ee410e945a3ab548913581419ddf2c7e0046194d6a018330c6bb4a3bd2e1174"
DERIV=C/"restore-logsoftmax1257-runtime-source-and-binding-v1-derivation.json"
DPIN="37e765a81e33e7a9e86912cb8b53a40367e73cf1d8d8f06527fb748657f40914"
PARENT=B/"publication-logsoftmax-private-nan1257-complete-v1/restore.py"
PPIN="f747577ad1f71510bc583c27b75907be3d94f7904ababb9c625dcae3811b22ff"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical single-link original")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_nlink,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable complete original "+str(path));return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def dump(path,x):write(path,enc(x))
def census(root):
 out=[]
 for path in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
  st=path.lstat()
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"entire directory has only regular single-link originals")
  out.append(path.relative_to(root).as_posix())
 return out
def unwrap(v):
 need(v.get("isError",False)is False and len(v["content"])==1 and v["content"][0]["type"]=="text","complete original H result")
 return json.loads(v["content"][0]["text"])
def terminal(s,o,job):
 need(s["job_id"]==o["job_id"]==job and s["state"]=="succeeded"and type(s["exit_code"])is int and s["exit_code"]==0,"genuine original successful identity")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(s[k]is True,"confirmed complete output")
 for k in("cancelled","timed_out","automatic_retry"):need(s[k]is False,"no retry timeout or cancellation")
 for ch in("stdout","stderr"):
  v=o[ch];raw=bytes.fromhex(v["bytes_hex"])
  need(raw==v["text"].encode()and v["offset"]==0 and v["next_offset"]==v["size"]==len(raw)and v["eof"]is True,"all original output bytes")
  need(s["log_bytes"][ch]==dict(seen=len(raw),stored=len(raw))and s["log_synced"][ch]is True and s["log_errors"][ch]is None and s["log_truncated"][ch]is False,"complete H byte accounting")
 need(o["stderr"]["size"]==0,"successful original has no stderr")
def main(args):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated packing only")
 selfraw=read(Path(__file__).resolve(),args.expected_self_sha256)
 contract_raw=read(Q/"source-contract.json","e5cb942f3665da9e593b6c14315e1e96c06bc679607210fcc2412e238aa5a793");contract=json.loads(contract_raw)
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1257 and contract["native_qualification_transferred"]is False and contract["native_execution_performed"]is False,"actual source-only production contract")
 need(census(Q)==sorted(list(contract["local_inputs"])+["source-contract.json"])and len(census(Q))==7,"all seven complete production files")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 for name,pin in contract["original_test_inputs"].items():read(R/name,pin)
 derived=read(Q/"run.py");inverse=derived;d=json.loads(read(Q/"run-derivation.json"))
 for edit in reversed(d["edits"]):
  before=edit["old"].encode();after=edit["new"].encode();need(inverse.count(after)==edit["count"],"exact runner inverse count");inverse=inverse.replace(after,before)
 need(inverse==read(Q/"origin/run.py")==read(R/"tests/forward_nograd/run.py")and sha(inverse)==d["original_sha256"] and sha(derived)==d["derived_sha256"],"entire original runner byte inverse")
 sr_raw=read(S/"report.json","93a235de61eb03ec4fa677eab23429277725ee69d150820ade76f2ae2a8b197d");sr=json.loads(sr_raw)
 need(sr["status"]=="PASS_EXACT1257_RUNTIME_SOURCE_AND_FULL800_ONLY"and sr["source_sha256"]==SOURCE and sr["functions"]==1257 and sr["input_files"]==1758 and sr["complete800_inverse_executed"]is True and sr["actual_complete_build_reader_executed"]is True,"actual full original800 source admission")
 need((sr["contract_refusals"],sr["build_refusals"],sr["source_refusals"])==(21,21,5)and len(sr["controls"])==47 and sr["native_executed"]is False and sr["Torch_executed"]is False,"all original controls and source-only scope")
 term=json.loads(read(S/"authoritative-terminal.json","65d885e0d8422eae75549747137d1193b74806760008070d5a4dc8702e0c5124"))
 output=json.loads(read(S/"authoritative-output.json","02c3b7f35961cfe46203f3dde5c9ddc368fed7fe2fb42fc2633e241af56282e1"))
 terminal(term,output,"1a26670baa1-10ced-a535")
 emitted=json.loads(output["stdout"]["text"]);need(all(sr[k]==v for k,v in emitted.items()if k!="error")and emitted["error"]is None,"actual emitted fullsource summary")
 imraw=read(S/"input-manifest.json",sr["input_manifest_sha256"]);im=json.loads(imraw);need(len(im)==1758,"all complete source identities")
 for path,row in im.items():
  need(Path(path).is_absolute()and set(row)=={"bytes","sha256","mode"}and type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int and len(row["sha256"])==64,"complete original recorded input identity")
 read(S/"source-proof.json",sr["source_proof_sha256"]);read(S/"canonical800.hepta",sr["canonical800_sha256"])
 install=json.loads(read(I/"actual-terminal-and-output.json","2b9ec68ea1a147920f081af2f7747f249db2a974eb04f6effd4ee0696a512d8d"))
 terminal(unwrap(install["authoritative_terminal"]),unwrap(install["complete_output"]),"1a2667014be-10ced-a52f")
 local=json.loads(read(I/"local/report.json","caeea065b1259c028b647ebd75aa237bcfe564b3a904dccd888a4ef61522bbcc"))
 need((local["contract_refusals"],local["build_refusals"],local["source_refusals"])==(21,21,5)and len(local["controls"])==47,"all a52f original47 refusals")
 ar_raw=read(A/"report.json","3e922d30a7c16aea1db455c43411a92cabcf2aa431193a26d9c6f5e5912120a4");ar=json.loads(ar_raw)
 need(ar["status"]=="PASS_ACTUAL_RECEIPT_BYTES_AND_FIXED_ORIGINAL35_EXECUTION_BINDING_ONLY"and ar["original_controller_and_all_frozen_inputs_unchanged"]is True and ar["native_executed"]is False and ar["Torch_executed"]is False and ar["numerical_qualification_transferred"]is False,"independent actual binding scope")
 need((ar["original_group_count"],ar["original_cases"],ar["original76_cases"],ar["F64_cases"],ar["F64_sessions"])==(35,16365,76,1124,1175),"all frozen domains unchanged")
 aa=json.loads(read(A/"actual-terminal-and-output.json","18902a2dae165be632e97753be5318f1a00c1ce8c275ccc39498c098336a515e"))
 terminal(unwrap(aa["status"]),unwrap(aa["complete_output"]),"1a2669861e5-10ced-a705")
 binding=read(A/"execution-binding.json","f27b6b6e106374594cee1f11728693654b815722ec2450db672402b109b19097")
 need(sha(binding)==ar["execution_binding_sha256"],"entire actual binding")
 for c in ar["compatibility_copies"]:
  need(c["copied_original_bytes_without_parse_rewrite"]is True and read(Path(c["source"]),c["sha256"])==read(Path(c["destination"]),c["sha256"])and len(read(Path(c["source"])))==c["bytes"],"exact raw receipt compatibility")
 launch=json.loads(read(A/"actual-execution-launch.json","f6dae96936a01d5540a62cae3a7a86c0528cc13a5c035d7c286567af87540a67"))
 restore=read(RESTORE,RPIN);derivation=json.loads(read(DERIV,DPIN));inv=restore
 for edit in reversed(derivation["edits"]):
  after=edit["after"].encode();before=edit["before"].encode();need(inv.count(after)==edit["count"],"restorer inverse count");inv=inv.replace(after,before)
 need(inv==read(PARENT,PPIN)and sha(inv)==derivation["original_sha256"]and sha(restore)==derivation["derived_sha256"],"full original restorer recovered")
 P.mkdir();originals=[];contents={};directories={};payload={}
 def add(path,name,role,pin=None):
  raw=read(path,pin);need(name not in contents and not name.startswith("/")and ".."not in Path(name).parts,"unique canonical archive path")
  contents[name]=raw;originals.append(dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=stat.S_IMODE(path.lstat().st_mode),sha256=sha(raw),git_blob_sha1=git(raw)))
 def directory(root,prefix,role):
  names=census(root);directories[role]={"path":str(root),"files":names}
  for name in names:add(root/name,prefix+"/"+name,role)
 def pub(name,raw,origin=None):
  need(name not in payload and not name.startswith("/")and ".."not in Path(name).parts,"unique publication path")
  path=P/"payload"/name;write(path,raw)
  payload[name]=dict(path=name,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(path),original_source=origin)
 directory(Q,"production","runtime_production")
 directory(I,"source-install","completed_source_installation")
 directory(S,"source-completion","completed_runtime_source")
 directory(A,"original35-actual-binding","completed_original35_binding")
 for name,pin in contract["original_test_inputs"].items():add(R/name,"original-numerical-gate/"+Path(name).name,"unchanged_original_gate",pin)
 extra=[
 (C/"prepare-logsoftmax-private-nan1257-runtime-framework-v1.py","framework/prepare.py","6afc5fc27edecbc293a454780c665a121899c31e09811e4265df95087457cd4f"),
 (C/"logsoftmax-private-nan1257-runtime-framework-payload-v1.json","framework/payload.json","f1b082b826c52180dac42aa23e72cfc06205eee065689ebc5c711619a70fe2c5"),
 (C/"prepare-original35-exact1247-actual-binding-v1.py","original35-framework/prepare-binding.py","8cc7c98fa558fb97a783c7322265b9e4a9646327850d11edd77603cb0f177976"),
 (C/"original35-exact1247-actual-binding-material-v1.json","original35-framework/material.json","573708469d38a6207c7e0f7f3102c996b58f6bae4f859053caed1b7620c38efb"),
 (B/"original35-complete-1173-chain-v2/native-chain/report.json","original35-tool-role-provenance/old-complete-failed-report.json","daf2a40e7572003e3eac17d7e92a7d5dcbf483a42e37955bdd0547da9070ca97"),
 (RESTORE,"publication/restore.py",RPIN),(DERIV,"publication/restorer-derivation.json",DPIN),(PARENT,"publication/original-restorer.py",PPIN),
 (Path(__file__).resolve(),"publication/packager.py",args.expected_self_sha256)]
 for path,name,pin in extra:add(path,name,"complete_framework_or_provenance",pin)
 for i,c in enumerate(ar["compatibility_copies"]):
  add(Path(c["source"]),"original35-compatibility/"+str(i)+"-original.json","original_raw_receipt",c["sha256"])
  add(Path(c["destination"]),"original35-compatibility/"+str(i)+"-copy.json","exact_compatibility_copy",c["sha256"])
 for i,(path,row)in enumerate(sorted(ar["source_inputs"].items())):
  if str(path).startswith(str(T/"original35_activation1247_exact_execution_v2")+"/"):
   add(Path(path),"original35-frozen-execution/"+Path(path).relative_to(T/"original35_activation1247_exact_execution_v2").as_posix(),"unchanged_execution_input",row["sha256"])
 originals.sort(key=lambda x:x["path"])
 catalog=dict(schema=SCHEMA,files=originals,files_count=len(originals),original_bytes=sum(x["bytes"]for x in originals),
  source_sha256=SOURCE,functions=1257,production_files=7,actual_runtime_source_gate_completed=True,physical_source_inputs_listed=1758,
  physical_source_input_manifest_sha256=sha(imraw),complete_source_input_identities_included=True,physical_source_inputs_archive_included=False,
  complete_runtime_executed_by_this_package=False,owner_protocol_qualified=False,autograd_qualified=False,native_qualification_transferred=False,
  actual_source_job="1a26670baa1-10ced-a535",actual_installation_job="1a2667014be-10ced-a52f",actual_original35_binding_job="1a2669861e5-10ced-a705",
  original35_execution_job="1a2669a2620-10ced-a71b",original35_execution_result_included=False,complete_original_directory_censuses=directories)
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw)
 bio=io.BytesIO()
 with tarfile.open(fileobj=bio,mode="w",format=tarfile.USTAR_FORMAT)as tar:
  for row in originals+[dict(path="MANIFEST.json",mode=0o600)]:
   raw=catraw if row["path"]=="MANIFEST.json"else contents[row["path"]]
   info=tarfile.TarInfo(row["path"]);info.size=len(raw);info.mode=row["mode"];info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;tar.addfile(info,io.BytesIO(raw))
 tarraw=bio.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);parts=[]
 for i,start in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[start:start+9000000];name="parts/complete-runtime-source-and-binding.tar.xz.part"+str(i).zfill(4)
  write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index);write(P/"restore.py",restore)
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 started=time.monotonic();done=subprocess.run(argv,capture_output=True,timeout=600)
 write(P/"restore.stdout",done.stdout);write(P/"restore.stderr",done.stderr)
 dump(P/"restore-process.json",dict(argv=argv,exit_code=done.returncode,seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(done.stdout),stderr_bytes=len(done.stderr),stdout_sha256=sha(done.stdout),stderr_sha256=sha(done.stderr)))
 need(done.returncode==0 and not done.stderr,"actual full restoration passed")
 for row in originals:
  live=Path(row["source_path"]);restored=P/"recovered"/row["path"]
  need(read(restored,row["sha256"])==read(live,row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"]==stat.S_IMODE(live.stat().st_mode),"all original restored bytes and modes")
 for role,row in directories.items():need(census(Path(row["path"]))==row["files"],"complete immutable directory unchanged")
 for name in census(Q):pub((Q/name).relative_to(R).as_posix(),read(Q/name),str(Q/name))
 for root,sub,names in [
  (S,"runtime-source",["report.json","authoritative-terminal.json","authoritative-output.json","actual-terminal-and-output.json","input-manifest.json"]),
  (I,"runtime-install",["report.json","actual-terminal-and-output.json","local/report.json"]),
  (A,"original35-binding",["report.json","execution-binding.json","actual-terminal-and-output.json","original-tool-role-extraction-authority.json","execution-intent.json","actual-execution-launch.json"])]:
  for name in names:pub(E+"/"+sub+"/"+name,read(root/name),str(root/name))
 for path,name,pin in extra:
  if name.startswith("framework/")or name.startswith("original35-framework/")or name.startswith("publication/"):
   pub(E+"/"+name,read(path,pin),str(path))
 for i,c in enumerate(ar["compatibility_copies"]):
  for side in("source","destination"):
   pub(E+"/original35-compatibility/"+str(i)+"-"+side+".json",read(Path(c[side]),c["sha256"]),c[side])
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr"):
  pub(E+"/"+name,read(P/name),str(P/name))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 description="""# Completed LogSoftmax 1,257-function runtime source admission and exact 1,247-function original35 execution binding

The seven complete production files in tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v1 adapt the original forward_nograd runtime gate to the actual 7b29179f complete runtime build. All 462 original cases, 243 real-backward cases, 37 protocol controls, three allocation-failure recoveries and 465 native sessions remain unchanged. The full run.py inverse reconstructs the original frozen runner byte for byte. The complete original reference function, input recorder, numerical comparator and native protocol implementation remain unchanged. The actual entry still runs a fresh fixed-wheel reference under its original 300-second budget and repeats the complete physical source/build admission in its pure reader.

Original preparation job a52f passed all 47 controls. Original full source job a535 succeeded with complete durable 308-byte stdout and empty stderr: all 21 contract, 21 build and five source refusal controls passed; the real build reader and whole 1257-to-1255-to-1247-to-original800 inverse ran. The report records all 1,758 complete physical input identities. The package includes that unabridged identity map, source proof and canonical800 bytes. It does not contain all 1,758 transitive physical source files. This is SOURCE admission, not a completed Tensor/Owner/autograd result. The separately published original 345-case arithmetic execution and its 45 finite regressions do not substitute for this runtime gate.

The independent original35 binding section records actual job a705, which verified the genuine completed exact1247 cold9992 terminal, pair and images, unchanged original35 controller, tool provenance and preparation receipts. Only three byte-identical compatibility copies were made: the existing original cold terminal to its canonical waiter filename, and the complete original9-control preparation report/authority to the path required by the frozen controller. Original files were preserved. The report fixes the two distinct identities: math project 0b5622b9/contract44726b and source-verifier project7eef8e43/contract03386b. It retains all 35 groups/16,365 cases, original76, F64 1,124 cases/1,175 sessions, seven resource cases and original budgets. The 87 frozen production files were not edited. Actual coordinator a71b was launched once; only its immutable intent and launch receipt are included here, not a numerical outcome. No previous candidate's numerical result is transferred.

This archive contains every file in the complete seven-file production directory, completed installation directory, completed a535 source directory and completed a705 binding directory; the complete original numerical gate inputs; generation payloads; full runner/restorer inverses; original compatibility receipts; and exact tool-role provenance. Every original is restored and compared byte for byte and mode for mode with its live original. The archive is regular-file USTAR, explicitly ordered, SHA256/Git-blob checked, and split only at 9,000,000 bytes when needed. Restoring does not execute any restored artifact. Packing starts no SOURCE, compiler, Torch, cold build or native qualification.
"""
 pub(E+"/README.md",description.encode())
 rows=[payload[k]for k in sorted(payload)];binary_paths={E+"/"+x["path"]for x in parts};entries=[];inline=[];binary=[]
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);e=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_paths:e["sha"]=row["git_blob_sha1"];binary.append(e)
  else:e["content"]=raw.decode();inline.append(e)
  entries.append(e)
 manifest=dict(schema=SCHEMA+".publication",files=rows,files_count=len(rows),production_files=7,
  source_sha256=SOURCE,functions=1257,actual_runtime_source_gate_completed=True,actual_source_job="1a26670baa1-10ced-a535",
  physical_source_inputs_listed=1758,physical_source_inputs_archive_included=False,complete_source_input_identities_included=True,
  original35_execution_job="1a2669a2620-10ced-a71b",original35_execution_result_included=False,native_qualification_transferred=False,
  complete_runtime_executed_by_this_package=False,owner_protocol_qualified=False,autograd_qualified=False,
  archive=dict(originals=len(originals),original_bytes=catalog["original_bytes"],bytes=len(compressed),sha256=sha(compressed),catalog_sha256=sha(catraw)))
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 final=dict(status="PASS_COMPLETE_RUNTIME_SOURCE_AND_ACTUAL_BINDING_PUBLICATION_ONLY",production_files=7,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),
  complete_original_files=len(originals),complete_original_bytes=catalog["original_bytes"],physical_source_inputs_listed=1758,physical_source_inputs_archive_included=False,
  archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),index_sha256=sha(enc(index)),
  manifest_bytes=len(enc(manifest)),manifest_sha256=sha(enc(manifest)),tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)),
  all_originals_restored_and_live_bytes_modes_equal=True,all_original_directory_censuses_unchanged=True,
  actual_source_controls=47,source_gate_completed=True,new_source_gate_executed=False,new_compiler_executed=False,new_native_executed=False,new_Torch_executed=False,
  whole_runner_inverse=True,whole_restorer_inverse=True,owner_protocol_qualified=False,autograd_qualified=False)
 dump(P/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--expected-self-sha256",required=True);args=ap.parse_args()
 try:main(args)
 except BaseException as error:
  if P.is_dir()and not(P/"failure.json").exists():dump(P/"failure.json",dict(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),new_native_executed=False))
  raise
