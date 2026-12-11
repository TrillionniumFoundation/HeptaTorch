#!/usr/bin/env python3
"""Package completed LogSoftmax source/model/build/arithmetic records without a new computation."""
import argparse,hashlib,io,json,lzma,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
P=B/"publication-logsoftmax-private-nan1257-complete-v1"
I=B/"logsoftmax-private-nan1257-complete-publication-inputs-v1/inventory.json"
IPIN="7e5ebc4307f87745b29a58abdfe52d0ea414ef149cfe508dd7f664ee6ed78f10"
RESTORE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-logsoftmax-private-nan1257-complete-evidence-v1.py");RPIN="f747577ad1f71510bc583c27b75907be3d94f7904ababb9c625dcae3811b22ff"
DERIV=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-logsoftmax-private-nan1257-complete-evidence-v1-derivation.json");DPIN="9ace236a0ab3cfaeead1ef62377aab10f3ccd01599ce090632399e9118b89f41"
ORIGINAL_RESTORER=B/"continuation-inputs/restore-exact1247-rrelu-rsqrt-source-increment-v1.py"
ORIGINAL_RESTORER_PIN="d54df11d4596470f214a8b91d320edded5aca373050b9c62d03523621f064f18"
SCHEMA="heptatorch.logsoftmax-private-nan1257.complete-arithmetic-evidence.v1"
E="evidence/logsoftmax-private-nan1257-complete-v1"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
N=B/"logsoftmax-private-nan1257-native-v2"
F=B/"math1255-logsoftmax-special-fixed5cc-readonly-v1"
D=B/"math1255-logsoftmax-private-nan-draft-v1"
Q=T/"logsoftmax_lastdim_nan_words_f32"
oldraw=ORIGINAL_RESTORER.read_bytes()
if hashlib.sha256(oldraw).hexdigest()!=ORIGINAL_RESTORER_PIN:raise ValueError("original whole restorer source")
old={"__name__":"fixed_complete_archive_primitives","__file__":str(ORIGINAL_RESTORER)}
exec(compile(oldraw,str(ORIGINAL_RESTORER),"exec"),old)
need,sha,read,enc=[old[k]for k in("need","sha","read","enc")]
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def dump(path,value):write(path,enc(value))
def census(root):
 names=[]
 for path in sorted(root.rglob("*"),key=lambda p:p.relative_to(root).as_posix()):
  s=path.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"no hidden special original")
  names.append(path.relative_to(root).as_posix())
 return names
def unwrap(value):
 need(value.get("isError",False)is False and len(value["content"])==1 and value["content"][0]["type"]=="text","raw complete H result")
 return json.loads(value["content"][0]["text"])
def authority(path,job,exit_code):
 original=read(path);a=json.loads(original)
 s=unwrap(a["original_status_tool_result"]);o=unwrap(a["original_output_tool_result"])
 need(s["job_id"]==o["job_id"]==job and s["exit_code"]==exit_code and s["state"]==("succeeded"if exit_code==0 else"failed"),"actual original terminal outcome")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(s[k]is True,"durable confirmed terminal")
 for k in("cancelled","timed_out"):need(s[k]is False,"no concealed cancellation or timeout")
 for channel in("stdout","stderr"):
  stream=o[channel];raw=bytes.fromhex(stream["bytes_hex"])
  need(raw==stream["text"].encode()and stream["offset"]==0 and stream["eof"]is True and stream["next_offset"]==stream["size"]==len(raw),"all original stream bytes")
  need(s["log_bytes"][channel]=={"seen":len(raw),"stored":len(raw)}and s["log_synced"][channel]is True and s["log_errors"][channel]is None and s["log_truncated"][channel]is False,"complete original log accounting")
 if exit_code==0:need(o["stderr"]["size"]==0,"successful stage has no stderr")
 return a,s,o
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated packaging only")
 selfraw=read(Path(__file__).resolve(),a.expected_self_sha256)
 need(read(ORIGINAL_RESTORER,ORIGINAL_RESTORER_PIN)==oldraw,"whole original archive primitives unchanged")
 invraw=read(I,IPIN);inventory=json.loads(invraw)
 need(inventory["source_sha256"]==SOURCE and inventory["functions"]==1257 and inventory["files_count"]==499 and inventory["bytes"]==150661409,"complete frozen evidence inventory")
 need(inventory["all_native_bound_input_contents_included"]is True and inventory["full800_source_inputs_included"]is False,"explicit source capture boundary")
 report_raw=read(N/"report.json","91a5bc13742e191d48765ad84b9936befab060aedd9f829cf1de5ab2dd43e027");report=json.loads(report_raw)
 _,terminal,output=authority(N/"actual-terminal-and-output.json","1a2664e7849-10ced-a218",0)
 need(report["status"]=="PASS_FIXED_FULL_RUNTIME_BUILD_AND_ORIGINAL345_NATIVE_ARITHMETIC_REPLAY_ONLY"and report["source_sha256"]==SOURCE and report["units"]==25 and report["functions"]==1257,"actual completed domain")
 need(report["candidate_exact_cases"]==345 and report["candidate_word_differences"]==0 and report["original_finite_regression_exact_cases"]==45 and report["parent_exact_cases"]==135 and report["parent_original_nan_bit_failure_cases"]==210,"all original strict comparisons")
 need(report["arithmetic_driver_native_executed"]is True and report["complete_runtime_compiled"]is True and report["independent_complete_runtime_builds"]==1 and report["two_cold_pair_performed"]is False,"single complete build and actual arithmetic drivers")
 need(report["full_runtime_executed"]is False and report["owner_protocol_qualified"]is False and report["autograd_qualified"]is False and report["source800_complete_inverse_rerun"]is False,"do not broaden actual qualification")
 emitted=json.loads(output["stdout"]["text"].splitlines()[-1]);need(all(report[k]==v for k,v in emitted.items()),"actual emitted summary exactly matches complete report")
 build=json.loads(read(N/"full-native-build/build.json",report["build_report_sha256"]))
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==25 and build["all_inputs_unchanged"]is True and build["objects_reused"]is False and build["result_executable_executed"]is False,"all physical native units complete")
 need(sha(read(N/"full-native-build/heptatorch"))==report["complete_runtime_native_sha256"]==build["native_sha256"],"actual entire runtime image")
 for process in build["processes"]:
  need(process["exit_code"]==0 and process["stderr_bytes"]==0 and process["stdout_EOF"]and process["stderr_EOF"],"all native compiler and linker processes")
 parent=json.loads(read(N/"original345/parent/report.json","a0ee09427b6aae6097665e57db3f7227f882fa0b1a60640168f6799b0c786af5"))
 candidate=json.loads(read(N/"original345/candidate/report.json","43794d160a9f0a636ae371c682982c7c570e32f6dfe9bdcf5f8d64b76527ca47"))
 oldnative=json.loads(read(F/"restored/workspace/forward-native-v1/candidate/report.json","901cf31e32d483f03fa8dc7671801301a3381709fdd8fb88fa25f9b1b4b32297"))
 need(len(parent["cases"])==len(candidate["cases"])==len(oldnative["cases"])==345,"complete old/new original cases")
 for prior,actual,new in zip(oldnative["cases"],parent["cases"],candidate["cases"]):
  need(prior["name"]==actual["name"]==new["name"]and prior["actual_words"]==actual["actual_words"],"all parent raw words reproduce original native baseline")
  need(new["actual_words"]==new["expected_words"]and new["bit_equal"]is True and not new["differing_elements"]and new["outer_groups_unchanged"]is True,"all strict raw-word predicates")
 _,failed,_=authority(B/"logsoftmax-private-nan1257-native-v1/actual-failed-terminal-and-output.json","1a2664c7463-10ced-a1d9",1)
 failure=json.loads(read(B/"logsoftmax-private-nan1257-native-v1/failure.json"))
 need(failure["processes"]==[] and failure["exception_type"]=="KeyError"and failure["exception"]=="'path'","original preparation-only failure retained")
 contract=json.loads(read(Q/"source-contract.json","e5b922a1f0b9de28031fb2c65ca05f68fd436507ad6dd74d28869a37793ef4f7"))
 need(set(census(Q))==set(contract["source_files"])|{"source-contract.json"}and len(census(Q))==15,"complete15 production census")
 for name,pin in contract["source_files"].items():read(Q/name,pin)
 P.mkdir(mode=0o700,exist_ok=False);(P/"payload").mkdir();(P/"parts").mkdir()
 originals=[];contents={};sources={};payload={}
 def add(path,name,role,pin=None,mode=None):
  raw=read(path,pin);actualmode=stat.S_IMODE(path.lstat().st_mode)
  need(name not in contents and str(path)not in sources,"unique complete original")
  if mode is not None:need(mode==actualmode,"captured original mode")
  row=dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=actualmode,sha256=sha(raw),git_blob_sha1=git(raw))
  originals.append(row);contents[name]=raw;sources[str(path)]=row;return raw
 def pub(path,raw,origin=None):
  need(path not in payload,"unique publication path")
  destination=P/"payload"/path;write(destination,raw)
  payload[path]=dict(path=path,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(destination),original_source=origin)
 for row in inventory["files"]:
  raw=add(Path(row["source_path"]),row["path"],row["role"],row["sha256"],row["mode"])
  need(len(raw)==row["bytes"]and git(raw)==row["git_blob_sha1"],"complete captured original bytes")
 for name,path in(
  ("publication/packager.py",Path(__file__).resolve()),
  ("publication/restore.py",RESTORE),
  ("publication/restorer-derivation.json",DERIV),
  ("publication/original-restorer.py",ORIGINAL_RESTORER),
  ("publication/complete-inputs-inventory.json",I),
  ("publication/complete-inputs-census-report.json",I.parent/"report.json"),
  ("publication/census-actual-terminal-and-output.json",I.parent/"actual-terminal-and-output.json")):
  add(path,name,"complete_publication_framework")
 need(read(RESTORE,RPIN)==contents["publication/restore.py"]and read(DERIV,DPIN)==contents["publication/restorer-derivation.json"],"fixed pure restorer")
 d=json.loads(contents["publication/restorer-derivation.json"]);rest=contents["publication/restore.py"].decode()
 for edit in reversed(d["edits"]):
  need(rest.count(edit["after"])==edit["count"]==1,"whole restorer inverse unique anchor")
  rest=rest.replace(edit["after"],edit["before"],1)
 need(rest==d["whole_original_restorer"]and sha(rest.encode())==d["original_sha256"]==ORIGINAL_RESTORER_PIN,"entire original archive guard inverse")
 for role,entry in inventory["directories"].items():need(census(Path(entry["path"]))==entry["files"],"all complete original root censuses unchanged")
 for row in inventory["native_bound_inputs"]:
  r=sources[row["source_path"]];need(r["path"]==row["archive_path"]and r["sha256"]==row["sha256"]and r["bytes"]==row["bytes"],"every native bound physical input included")
 originals.sort(key=lambda x:x["path"])
 catalog=dict(schema=SCHEMA,files_count=len(originals),original_bytes=sum(x["bytes"]for x in originals),files=originals,
  source_sha256=SOURCE,functions=1257,parent_source_sha256=report["parent_source_sha256"],production_files=15,
  original_directory_censuses=inventory["directories"],physical_source_inputs_listed={"native_execution_bindings":len(inventory["native_bound_inputs"])},
  native_bound_input_manifest=inventory["native_bound_inputs"],all_native_bound_input_contents_included=True,
  physical_source_inputs_archive_included=False,full800_source_inverse_rerun=False,native_qualification_transferred=False,
  actual_arithmetic_driver_executed=True,complete_runtime_compiled=True,complete_runtime_executed=False,
  owner_protocol_qualified=False,autograd_qualified=False,actual_native_job="1a2664e7849-10ced-a218",
  original_native_prepare_failure_job="1a2664c7463-10ced-a1d9",original_reference_cases=345,finite_regression_cases=45,
  original_fixed_reference_commit="5cc5965a0d7eac9a9a690da59a33034c14555239")
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for row in originals+[dict(path="MANIFEST.json",bytes=len(catraw),mode=0o600)]:
   raw=catraw if row["path"]=="MANIFEST.json"else contents[row["path"]]
   member=tarfile.TarInfo(row["path"]);member.size=len(raw);member.mode=row["mode"];member.uid=member.gid=0;member.uname=member.gname="";member.mtime=0
   archive.addfile(member,io.BytesIO(raw))
 tarraw=stream.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);parts=[]
 for number,at in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[at:at+9000000];name="parts/complete-arithmetic-evidence.tar.xz.part"+str(number).zfill(4)
  write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index);write(P/"restore.py",contents["publication/restore.py"])
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 started=time.monotonic();result=subprocess.run(argv,capture_output=True,timeout=600)
 write(P/"restore.stdout",result.stdout);write(P/"restore.stderr",result.stderr)
 dump(P/"restore-process.json",dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr)))
 need(result.returncode==0 and not result.stderr,"actual complete archive restoration")
 for row in originals:
  restored=P/"recovered"/row["path"];live=Path(row["source_path"])
  need(read(restored,row["sha256"])==read(live,row["sha256"])and stat.S_IMODE(restored.lstat().st_mode)==row["mode"]==stat.S_IMODE(live.lstat().st_mode),"every restored original byte and mode compared to live original")
 for role,entry in inventory["directories"].items():need(census(Path(entry["path"]))==entry["files"],"all original complete directories unchanged after restore")
 for name in inventory["directories"]["production"]["files"]:pub((Q/name).relative_to(R).as_posix(),read(Q/name),str(Q/name))
 for name in("report.json","actual-terminal-and-output.json","source-preparation.json","input-manifest.json","resource-observation.json",
             "source/partition.json","source/manifest.json","full-native-build/build.json","original345/report.json",
             "original345/parent/report.json","original345/candidate/report.json"):
  pub(E+"/native-v2/"+name,read(N/name),str(N/name))
 for name in("failure.json","actual-failed-terminal-and-output.json"):
  path=B/"logsoftmax-private-nan1257-native-v1"/name;pub(E+"/native-preparation-failure/"+name,read(path),str(path))
 for name in("model-v1/report.json","model-v1/failure.json","model-v1/actual-failed-terminal-and-output.json",
             "model-v2/report.json","model-v2/actual-terminal-and-output.json",
             "structural-preflight-v1/report.json","structural-preflight-v1/actual-terminal-and-output.json"):
  pub(E+"/models/"+name,read(D/name),str(D/name))
 for name in("failure-classification-v1.json","all345-recorded-differences.json"):
  pub(E+"/original210-nan-word-differences/"+name,read(F/name),str(F/name))
 for name in("run-logsoftmax-private-nan1257-native-v1.py","run-logsoftmax-private-nan1257-native-v2.py","run-logsoftmax-private-nan1257-native-v2-derivation.json"):
  path=B/"continuation-inputs"/name;pub(E+"/framework/"+name,read(path),str(path))
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr"):
  pub(E+"/"+name,read(P/name),str(P/name))
 pub(E+"/packager.py",selfraw,str(Path(__file__).resolve()))
 pub(E+"/restorer-derivation.json",read(DERIV,DPIN),str(DERIV))
 pub(E+"/original-restorer.py",oldraw,str(ORIGINAL_RESTORER))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 description="""# LogSoftmax last-axis NaN-word correction: completed arithmetic validation

This independent layer is based on the complete ec1122ce 1,255-function composition. It changes the entire softmax_group and softmax_forward_group bodies and adds two private helpers, giving source 7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e with 1,257 functions. The other 1,253 parent functions remain byte-identical. The global arithmetic helpers and the backward body remain unchanged. The complete original project, original two bodies, exact source derivation and inverse are preserved.

The first source-model revision used the length instead of the dimension in four final subtract calls. That revision, its 189 mismatches, source and real failed terminal remain in this archive. The second revision corrected only those argument sites and matched all original 345 fixed-reference cases in the actual integer HIA interpreter. The earlier parent still reproduces 210 NaN-word mismatches; comparisons preserve sign and payload and never substitute an isnan predicate.

Actual job 1a2664e7849-10ced-a218 independently passed the fixed full-runtime partition, all 25 physical compiler units, stack inspection and linking. Its complete runtime image is 0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05. That complete runtime image was built but was not executed by this arithmetic validation. The failed first preparation job 1a2664c7463-10ced-a1d9 stopped on the Git-provenance/local-path distinction before any native stage; its complete failure and the full controller inverse are retained.

The unchanged original observe_native.py, fixture.py and native_driver.hepta separately compiled the actual production forward-call closures for parent and candidate. They consumed the same complete 51,134,976-byte original request stream: 345 frames per image, actual descriptors and storage, soft_index and output-offset handling, three original direct/no-grad/grad caller modes, and untouched outer tensor groups. The candidate closure has 70 production functions. Its arithmetic ELF ea1dc6c3a0f73e5a8cd13e60c269a981e3af6270c0653bc5abde26f9843f73a2 matched all 345 cases bit for bit, including all 45 finite regression cases. The newly executed parent closure reproduced all original parent words and its 135 passes / 210 NaN-word failures. No new PyTorch reference was generated.

This evidence grants only the actual production arithmetic-call scope. The direct caller modes do not constitute autograd-engine execution. Complete Tensor/Owner protocol, allocation/lifetime, Saved-version, complete-runtime backward and autograd qualification remain pending for this exact source. No previous image's numerical, Owner or cold-pair qualification is transferred, and this package did not rerun the recursive source inverse to the original800.

The archive contains all declared original files with their original modes, the 15 complete production files, complete model and failure histories, all fixed original reference and previous native artifacts, all 25 compiled units and objects, compiler/linker snapshots, complete native request/response streams, full per-case results, original H terminal/output text, and every one of the 53 bound native inputs. It does not claim to contain every transitive source800 input. The restorer checks the full ordered tar catalog, exact types/modes/lengths/bytes and hashes, and this package actually restores every member and compares it with its still-unchanged live original. Neither packing nor restoration executes a restored artifact.
"""
 pub(E+"/README.md",description.encode())
 rows=[payload[k]for k in sorted(payload)];entries=[];inline=[];binary=[];binary_names={E+"/"+p["path"]for p in parts}
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);entry=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_names:entry["sha"]=row["git_blob_sha1"];binary.append(entry)
  else:entry["content"]=raw.decode("utf-8");inline.append(entry)
  entries.append(entry)
 manifest=dict(schema=SCHEMA+".publication",files=rows,files_count=len(rows),production_files=15,
  archive=dict(bytes=len(compressed),sha256=sha(compressed),originals=len(originals),original_bytes=catalog["original_bytes"],catalog_sha256=sha(catraw)),
  source_sha256=SOURCE,functions=1257,actual_native_scope="original345 arithmetic production-call closure",
  complete_runtime_compiled=True,complete_runtime_executed=False,owner_protocol_qualified=False,autograd_qualified=False,
  native_qualification_transferred=False,all_native_bound_input_contents_included=True,full800_source_inputs_included=False)
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 final=dict(status="PASS_COMPLETE_LOGSOFTMAX_ARITHMETIC_SOURCE_MODEL_NATIVE_PUBLICATION_ONLY",
  production_files=15,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),
  complete_original_files=len(originals),complete_original_bytes=catalog["original_bytes"],
  archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),parts_index_sha256=sha(enc(index)),
  publication_manifest_bytes=len(enc(manifest)),publication_manifest_sha256=sha(enc(manifest)),
  tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)),
  all_originals_restored_and_live_bytes_modes_equal=True,all_original_censuses_unchanged=True,
  complete_runtime_units=25,actual_arithmetic_cases=345,actual_finite_regressions=45,actual_arithmetic_word_differences=0,
  new_native_executed=False,new_compiler_executed=False,new_Torch_executed=False,
  complete_runtime_executed=False,owner_protocol_qualified=False,autograd_qualified=False)
 dump(P/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);a=p.parse_args()
 try:main(a)
 except BaseException as error:
  if P.is_dir()and not(P/"failure.json").exists():dump(P/"failure.json",dict(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),new_native_executed=False))
  raise
