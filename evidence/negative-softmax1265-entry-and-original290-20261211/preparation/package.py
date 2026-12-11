#!/usr/bin/env python3
"""Package complete new entry code and actual reports; no numerical or compiler rerun."""
import hashlib,json,re,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");P=B/"negative-softmax1265-targeted-entry-v1";S=P/"source-v1";M=P/"original290-model-v1";O=B/"publication-negative-softmax1265-code-model-increment-v1"
G="tools/current_runtime/negative_softmax1265_targeted_entry_v1";E="evidence/negative-softmax1265-entry-and-original290-20261211"
WATCH={};MEMBERS=[];PRODUCTION=[]
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable ordinary input "+str(path));need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 if str(path)in WATCH:need(WATCH[str(path)]["sha256"]==sha(raw),"same input identity")
 WATCH[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));return raw
def js(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def emit(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def add(path,raw,origin=None,role="evidence",original_mode=420):
 need(path not in {q["path"]for q in MEMBERS},"unique payload path");raw.decode("utf-8")
 dest=O/"payload"/path;emit(dest,raw);dest.chmod(original_mode)
 need(read(dest,sha(raw))==raw and stat.S_IMODE(dest.stat().st_mode)==original_mode,"payload full bytes and mode")
 row=dict(path=path,physical_path=str(dest),bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),mode="100755"if original_mode&0o111 else"100644",original_mode=original_mode,origin=str(origin)if origin else None,role=role);MEMBERS.append(row)
 if role=="production":PRODUCTION.append(path)
def copy(source,path,pin=None,role="evidence"):
 raw=read(source,pin);add(path,raw,source,role,WATCH[str(source)]["mode"]);return raw
def raw_authority(path,pin,job,stdout_bytes):
 raw=read(path,pin);a=json.loads(raw)
 st=json.loads(next(x["text"]for x in a["status_tool_result_raw"]["content"]if x["type"]=="text"));out=json.loads(next(x["text"]for x in a["complete_output_tool_result_raw"]["content"]if x["type"]=="text"))
 need(st["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["timed_out"]is False and st["cancelled"]is False and st["output_complete"]is True and st["output_durable"]is True,"actual complete source/compiler/model terminal")
 need(out["stdout"]["offset"]==0 and out["stdout"]["size"]==stdout_bytes and out["stdout"]["eof"]is True and out["stderr"]["offset"]==0 and out["stderr"]["size"]==0 and out["stderr"]["eof"]is True,"entire stdout and stderr")
 need(bytes.fromhex(out["stdout"]["bytes_hex"]).decode()==out["stdout"]["text"],"full original stdout hex/text")
 return raw
def bodies(raw):
 matches=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));out={m[1].decode():m[0]for m in matches};need(len(out)==len(matches),"unique functions");return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized packaging")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve())
 candidate=read(S/"aggregate.hepta","5706715a756134ef1badb1c1e09aa07a6a59e530a7d0194f007f1754b08ae580");parent=read(B/"negative-softmax1251-composition-v1/aggregate.hepta","c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca")
 d=json.loads(read(S/"complete-derivation.json","aa383453f17a66f23b4824e20c481279611bf1ae699ed14805ce12ee95020dd9"));nb=bodies(candidate);pb=bodies(parent)
 need(len(nb)==1265 and len(pb)==1251 and [q["name"]for q in d["changed"]]==["command"]and len(d["added"])==14,"exact declared source delta")
 tail=b"".join(q["complete_body"].encode()for q in d["added"]);ch=d["changed"][0];before=ch["before"].encode();after=ch["after"].encode()
 need(candidate.endswith(tail)and candidate[:-len(tail)].count(after)==1,"exact suffix and command inverse")
 need(candidate[:-len(tail)].replace(after,before,1)==parent and parent.replace(before,after,1)+tail==candidate,"whole c5e two-way byte inverse")
 need({n for n in pb if nb[n]!=pb[n]}=={"command"}and len(d["unchanged"])==1250,"all1250 other complete parent functions")
 for row in d["unchanged"]:need(nb[row["name"]]==pb[row["name"]]and len(pb[row["name"]])==row["bytes"]and sha(pb[row["name"]])==row["sha256"],"complete declared unchanged body")
 for area in ("original","changes"):copy(S/area/"command.hepta",G+"/"+area+"/command.hepta",sha(before if area=="original"else after),"production")
 for row in d["added"]:copy(S/"helpers"/(row["name"]+".hepta"),G+"/helpers/"+row["name"]+".hepta",sha(row["complete_body"].encode()),"production")
 copy(B/"continuation-inputs/compose-c5e-single-owner-targeted1265-v1.py",G+"/generate.py","b8a01243d21d99126c7b41ceadae8f010c0927ced6311de7ca91eb76d9bb36bf","production")
 copy(S/"complete-derivation.json",G+"/source-derivation.json","aa383453f17a66f23b4824e20c481279611bf1ae699ed14805ce12ee95020dd9","production")
 sr=json.loads(copy(S/"report.json",E+"/source/report.json","4bc572e599f518d3b22a874c48c9680466b562b20cd3a066db7aeee1baadea12"));need(sr["source_sha256"]==sha(candidate)and sr["original_neg_variants"]==18 and sr["original_neg_refusals"]==36,"actual source gates")
 for name in ("input-inventory.json","source-controls.json","all-function-ssa.json"):copy(S/name,E+"/source/"+name)
 copy(P/"source-authoritative-raw-v1.json",E+"/source/actual-authority-raw-v1.json","99dd8c073b849cd530a03e3672177c2e48ba5bdf17eaf3f55391e590f3e6af3a")
 cr=json.loads(copy(P/"compiler-v1/report.json",E+"/compiler/report.json","15e0fd37762b2919603fb843bff00c018fa62b74080645135a975c410e62994b"))
 need(cr["source_sha256"]==sha(candidate)and cr["units"]==25 and len(cr["processes"])==25 and all(q["exit_code"]==0 and q["timed_out"]is False and q["timeout_seconds"]==120 and q["stdout_EOF"]is True and q["stderr_EOF"]is True for q in cr["processes"]),"all25 actual compiler units")
 raw_authority(P/"compiler-authoritative-raw-v1.json","9cf5841237066a838b69606aca025cdcb6cd71ddc164181d94cb9423f7379ad9","1a2660f9fe0-10ced-9ce4",2767)
 copy(P/"compiler-authoritative-raw-v1.json",E+"/compiler/actual-authority-raw-v1.json")
 for fn,pin in(("compile-negative-softmax1265-targeted-entry-v1.py","2f6d8866f069fce052d28b3a54b77c0b42f989efa0e6b0324aefb13e7876a1c1"),("compile-negative-softmax1265-targeted-entry-v1.derivation.json","d98355f6ad73b0f646dbcc8f90b21b721f038993ea8e3f5cbf64425a01bc2b95"),("compile-single-owner-targeted-subset1251-v1.py","fe04d0aa05bde525034e9dcda9081b8b2b580cf8f913b5f73d0579747dedf328")):copy(B/"continuation-inputs"/fn,E+"/compiler/programs/"+fn,pin)
 program=copy(B/"continuation-inputs/model-negative-softmax1265-original290-v1.py",E+"/model/program.py","75efd7a50f3e11d62e0753a681d353cdaf878186a82d96b668ceddb6cfe16b53")
 md=json.loads(copy(B/"continuation-inputs/model-negative-softmax1265-original290-v1.derivation.json",E+"/model/complete-observer-derivation.json","46c56132ce6d2ecc8e89d99794a378fc53740dae1c05a9889b32c8c00d66cb93"))
 old=copy(B/"continuation-inputs/model-negative-f32-full-entry-v3-exact-fixture.py",E+"/model/complete-original290-observer.py","1016beb94ed5a642c80bb82b3e1e9ffeb057955a93876ce3da6fc06337752c39")
 text=program.decode();a=text.index("\n  # BEGIN COMPLETE ORIGINAL290 OBSERVER INVERSE\n")+1;z=text.index("\n  # END COMPLETE ORIGINAL290 OBSERVER INVERSE\n")+len("\n  # END COMPLETE ORIGINAL290 OBSERVER INVERSE\n");core=text[:a]+text[z:]
 need(sha(core.encode())==md["derived_core_sha256"],"full derived observer core")
 for edit in reversed(md["edits"]):
  need(core.count(edit["after"])==edit["count"],"unique full observer inverse");core=core.replace(edit["after"],edit["before"])
 need(core.encode()==old,"full original observer byte inverse")
 mr=json.loads(copy(M/"report.json",E+"/model/report.json","847e0529f589597b643fe2e803c88cde31cd26bffe00b9b36da5a86feab1bf1d"))
 need(mr["source_sha256"]==sha(candidate)and mr["functions"]==1265 and mr["status"]=="PASS_ALL_NEGATIVE_FULL_ENTRY_SOURCE_MODEL_ONLY"and len(mr["cases"])==290 and mr["failures"]==[]and mr["actual_successful_rounds"]==870,"own full290 actual result")
 need(sum(x["frames"]for x in mr["cases"])==8700 and sum(x["capture_checks"]for x in mr["cases"])==5220 and mr["forward_words"]==6976 and mr["direct_gradient_reference_words"]==20928,"complete original model denominators")
 ref=read(B/"negative-f32-layout-draft-v1/reference-v1/observations.jsonl","19711c5a2231496e794d7631404ddd641141f154cd905e27def77a974d09ed10");reference=[json.loads(l)for l in ref.splitlines()]
 results=json.loads(copy(M/"all-case-results.json",E+"/model/all-case-results.json"))
 need(len(reference)==290 and results["failures"]==[]and [x["index"]for x in results["cases"]]==[x["specification"]["index"]for x in reference]and all(len(x["rounds"])==3 and x["status"]=="PASS_EXACT_NEGATIVE_MODEL_CASE"for x in results["cases"]),"every original case/round retained")
 for row in mr["cases"]:
  r=json.loads(read(M/row["case"]/"report.json",row["report_sha256"]));need(r["status"]=="PASS_PURE_BOUNDED_CASE_ONLY"and len(r["frames"])==row["frames"]and r["capture_checks"]==row["capture_checks"]and all(x["status"]==0 for x in r["frames"]),"actual per-case report full readback")
 raw_authority(P/"original290-model-authority-raw-v1.json","e92988a353f23ac0f61c668789bbc85e389f65eb4b4bb01d770a9d6539e37d7e","1a2661f3022-10ced-9e10",2713)
 copy(P/"original290-model-authority-raw-v1.json",E+"/model/actual-authority-raw-v1.json")
 copy(B/"continuation-inputs/prepare-negative-softmax1265-original290-observer-v1.py",E+"/observer-source/prepare.py","4b19ee30dbc47841e58e1eaa6edd5537dc6d500add47c75a97c9a749e58ab1e2")
 for name,pin in (("report.json","5023c0f4d77cd3ef5f483256d3903ab324e0e6790718e1cf823f7d46f40d7f2d"),("actual-authority-raw-v1.json","da38216c7d1ae156cf1c31aa871e29c459f1f35ffb938fae97d9bdb4ca8066dd")):copy(P/"original290-observer-preflight-v1"/name,E+"/observer-source/"+name,pin)
 copy(P/"verification-summary-v1.json",E+"/verification-summary-v1.json","9ba7d7c67490b61bd03d8ff2b6a296626f313a1ab03ba8cde912ab8ad7e536de")
 copy(B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py",E+"/model/fixed-original-entry-engine.py","9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894")
 copy(Path(__file__).resolve(),E+"/preparation/package.py")
 readme="""# Independent c5e successor: repaired targeted entry and original Neg290 model

The source is 5706715a756134ef1badb1c1e09aa07a6a59e530a7d0194f007f1754b08ae580 with 1265 HIA functions. It replaces only command and appends fourteen complete functions from the single-Owner ABI repair 5bc91c0c. Every other 1250 function body equals the frozen c5e parent byte for byte. The complete source derivation restores the entire c5e aggregate, including all bytes outside functions.

Actual independent stages:

- SOURCE job 1a266003af8-10ced-9c35: original parser, whole-function SSA, 16-parameter limit, complete parent inverse, and all original 18 Neg source variants / 36 refusals passed.
- Compiler job 1a2660f9fe0-10ced-9ce4: all 25 physical units passed the original fixed compiler with the original 120-second unit limit and 3600-second outer limit. No linker or runtime was executed.
- Observer admission job 1a2661d5195-10ced-9ddd: complete inverse to the original V3 observer, retained V2/V1 fixture provenance, unchanged Session/case/comparison bytes, actual source identity and this candidate's own compiler evidence passed.
- Model job 1a2661f3022-10ced-9e10: all original 290 cases / 870 rounds passed, with 6976 forward words, 20928 direct-gradient words, 8700 recorded entry frames and 5220 captures. The original fixed reference and 7200-second limit were unchanged. Full physical Storage, public-gradient preservation, seed aliases, repeated-result aliases and release/audit predicates were preserved.

This packet contains all changed/added HIA bodies, the exact executed generator, full source inverse, exact compiler and observer programs and their inverses, complete aggregate reports, per-case outcome census, and original raw H terminal/output wrappers. The package also rechecks all 290 case-report hashes.

The generator's existing absolute input/output paths are retained as executed. Its output is create-only. The complete aggregate, parent aggregate, fixed 290-reference bytes, per-frame Owner/request/response files, per-case reports and compiler object bytes remain in their original immutable host directories; this small increment does not contain those large raw collections. Their existing hashes and locations remain in the original reports. This is not a complete offline raw-evidence archive.

The original four Softmax models remain qualified only on source c5e. The current result is a bounded actual-HIA model result on source 5706715a. No other candidate's model, compiler or native result is transferred. There is no new cold build, native execution, Torch run or whole800 source seal here. OS transaction rollback is not qualified by this model. Reference fields is_leaf, is_view and base_is_none are explicitly not directly observed.
"""
 add(G+"/README.md",readme.encode(),role="production");add(E+"/README.md",readme.encode())
 selected=set(q["origin"]for q in MEMBERS if q["origin"]);inventory={p:row for p,row in WATCH.items()if not p.startswith(str(O)+"/")}
 add(E+"/preparation/input-inventory.json",js(dict(schema="selected-code-and-report-inputs.v1",inputs=inventory,selected_original_files=len(selected),large_raw_archive_included=False)))
 for p,info in list(WATCH.items()):read(p,info["sha256"])
 MEMBERS.sort(key=lambda q:q["path"]);entries=[dict(path=q["path"],mode=q["mode"],type="blob",content=(O/"payload"/q["path"]).read_text())for q in MEMBERS]
 need(all(gitsha(q["content"].encode())==MEMBERS[i]["git_blob_sha1"]for i,q in enumerate(entries)),"all complete UTF8 Git payload entries")
 manifest=dict(schema="heptatorch.small-code-and-actual-report-increment.v1",source_sha256=sha(candidate),functions=1265,source_parent_sha256=sha(parent),files=MEMBERS,production_files=sorted(PRODUCTION),all_selected_original_bytes_and_modes_verified=True,whole_c5e_inverse_reverified=True,whole_original290_observer_inverse_reverified=True,all290_case_reports_rehashed=True,large_raw_archive_included=False,source_native_qualification_transferred=False)
 emit(O/"manifest.json",js(manifest));emit(O/"tree-entries.json",js(entries))
 report=dict(status="PASS_COMPLETE_SELECTED_CODE_REPORT_INCREMENT",source_sha256=sha(candidate),functions=1265,payload_files=len(MEMBERS),production_files=len(PRODUCTION),evidence_files=len(MEMBERS)-len(PRODUCTION),payload_bytes=sum(q["bytes"]for q in MEMBERS),all_utf8=True,binary_blob_count=0,whole_c5e_byte_inverse=True,whole_original_observer_byte_inverse=True,case_reports_rehashed=290,large_raw_archive_included=False,compiler_or_model_rerun=False,manifest_sha256=sha((O/"manifest.json").read_bytes()),tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()))
 emit(O/"report.json",js(report));data=(O/"tree-entries.json").read_bytes();parts=[];D=O/"metadata-transport";D.mkdir()
 for i,off in enumerate(range(0,len(data),60000)):
  chunk=data[off:off+60000];chunk.decode("utf-8");name="part-%04d.txt"%i;emit(D/name,chunk);parts.append(dict(path=str(D/name),offset=off,bytes=len(chunk),sha256=sha(chunk)))
 emit(D/"index.json",js(dict(source_path=str(O/"tree-entries.json"),bytes=len(data),sha256=sha(data),parts=parts)));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
