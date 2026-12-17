import argparse,ast,base64,hashlib,inspect,json,os,stat,sys,types
from pathlib import Path
def require(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def assignment(source,name):
 tree=ast.parse(source)
 matches=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
 require(len(matches)==1,"one complete literal "+name)
 return ast.literal_eval(matches[0].value)
def decode(source):
 body=base64.b64decode(assignment(source,"PAYLOAD"),validate=True)
 require(hashlib.sha256(body).hexdigest()==assignment(source,"PAYLOAD_SHA"),"whole embedded source packet")
 return body,json.loads(body)
parser=argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument("--output",type=Path,required=True);parser.add_argument("--prepared-originals",action="store_true")
args=parser.parse_args();payload=json.loads(sys.stdin.read());out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated assertion-enabled source admission")
attempts={"process":0,"Torch":0,"network":0}
def audit(event,values):
 if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
  attempts["process"]+=1;raise RuntimeError("source admission cannot execute Git, native or any child")
 if event=="import" and (values[0]=="torch" or str(values[0]).startswith("torch.")):
  attempts["Torch"]+=1;raise RuntimeError("source admission cannot import Torch")
 if event=="socket.connect":
  attempts["network"]+=1;raise RuntimeError("source admission cannot open network connections")
sys.addaudithook(audit)
old,new,proof=payload["original"],payload["derived"],payload["inverse"]
for name,body in (("basis-execute-v4.py",old),("execute-v5.py",new)):
 raw=body.encode();(out/name).write_bytes(raw);(out/name).chmod(0o644);compile(raw,str(out/name),"exec",dont_inherit=True,optimize=0)
require(pin(old.encode())==proof["original"] and pin(new.encode())==proof["derived"],"both complete original and derived wrapper pins")
old_raw,old_files=decode(old);new_raw,files=decode(new)
require(pin(old_raw)["bytes"]==proof["old_payload"]["bytes"] and pin(old_raw)["sha256"]==proof["old_payload"]["sha256"],"complete original payload")
require(pin(new_raw)==proof["new_payload"],"complete new payload")
require(list(old_files)==proof["original_payload_keys"] and list(files)==proof["payload_keys"],"complete ordered source-file sets")
for leaf in files:
 path=out/"decoded-source"/leaf;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(files[leaf].encode());path.chmod(0o644)
 if leaf.endswith(".py"):compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0)
pub=proof["whole_publisher_inverse"];restored=files["git-publisher.py"]
require(pin(restored.encode())==pub["derived"],"complete derived publisher source")
for edit in reversed(pub["counted_replacements"]):
 require(restored.count(edit["after"])==edit["count"]==1,"unique entire publisher inverse replacement")
 restored=restored.replace(edit["after"],edit["before"])
require(restored==old_files["git-publisher.py"] and pin(restored.encode())==pub["original"],"every original publisher byte recovered")
original_files=dict(files)
for name in proof["added_payload_keys"]:del original_files[name]
original_files["git-publisher.py"]=restored
require(original_files==old_files and list(original_files)==list(old_files),"all original326 plan,9872 process and prior records unchanged")
encoded=json.dumps(original_files,ensure_ascii=False,separators=(",",":")).encode()
require(encoded==old_raw,"complete original payload canonical inverse")
restored_wrapper=new
for edit in reversed(proof["wrapper_nonpayload_counted_replacements"]):
 require(restored_wrapper.count(edit["after"])==edit["count"]==1,"unique whole wrapper inverse")
 restored_wrapper=restored_wrapper.replace(edit["after"],edit["before"])
restored_wrapper=restored_wrapper.replace("PAYLOAD='"+assignment(new,"PAYLOAD")+"'","PAYLOAD='"+base64.b64encode(encoded).decode()+"'",1)
restored_wrapper=restored_wrapper.replace("PAYLOAD_SHA='"+assignment(new,"PAYLOAD_SHA")+"'","PAYLOAD_SHA='"+hashlib.sha256(encoded).hexdigest()+"'",1)
require(restored_wrapper==old,"all239214 original wrapper bytes recovered")
node=next(n for n in ast.parse(new).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="WORK" for t in n.targets))
require(isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=="Path"
 and ast.literal_eval(node.value.args[0])=="/data/heptatorch-root26f138-r42-missing-packets-v5","one exact new publication work identity")
fence_raw=files["original-e39-future-fence.json"].encode();fence=json.loads(fence_raw)
require(len(fence_raw)==817 and hashlib.sha256(fence_raw).hexdigest()=="5088e25ef26b9d1e508f9ed44b57c26242cf2674cd446fa5c7c8b396c758c6b1","entire original817-byte future fence")
require(fence["historical_execution_outcome"]=="unknown" and fence["original_request_must_not_be_replayed"] is True
 and fence["request_digest"]=="bfe22c013f72420a489d11c3f30b4bd64f408f4c6d8f5b9983a618bd78bcd1d8","preserved historical unknown and original exact request")
observation=json.loads(files["original-e39-current-observations.json"])
require(observation["historical_execution_outcome"]=="unknown" and observation["historical_nonexecution_proven"] is False,"current absence is not invented historical nonexecution")
plan=json.loads(files["prepared-plan.json"]);rows=plan["files"]
require(len(rows)==len({r["path"] for r in rows})==326 and plan["schema"]=="heptatorch.complete-prepared-Git-tree.v4"
 and plan["execution_authority"]=="configured-operator-desktop" and plan["authorized_work_root"]==plan["local_root"]=="/data"
 and plan["original_jobs_rerun"] is False,"entire unchanged326 publication contract")
M=types.ModuleType("actual_missing_only_publisher_source");M.__file__=str(out/"decoded-source/git-publisher.py")
exec(compile(files["git-publisher.py"],M.__file__,"exec",dont_inherit=True,optimize=0),M.__dict__)
require(M.SUPERVISOR=="526436c84839698210ea0742a3614a533f89cd4e38b9d3fa7d39eb1faf6d9789","original actual supervisor pin")
process=types.ModuleType("actual_original_publisher_supervisor");process.__file__=str(out/"decoded-source/git-process.py")
require(pin(files["git-process.py"].encode())["sha256"]==M.SUPERVISOR,"entire original9872-byte supervisor")
exec(compile(files["git-process.py"],process.__file__,"exec",dont_inherit=True,optimize=0),process.__dict__)
inspect.signature(process.execute).bind(["/usr/bin/git","--version"],out/"never-executed",60,cwd=out,inherit_environment=True,mirror_stdout=False,mirror_stderr=False)
obs=json.loads(files["actual-current-main-observation.json"])
def tree_sha(entries):
 body=bytearray()
 for r in sorted(entries,key=lambda r:(r["path"]+("/" if r["type"]=="tree" else "")).encode()):
  body.extend((r["mode"].lstrip("0")+" "+r["path"]).encode()+bytes([0])+bytes.fromhex(r["sha"]))
 return hashlib.sha1(b"tree "+str(len(body)).encode()+bytes([0])+body).hexdigest()
for name in ("root_tree","reports_tree"):
 t=obs[name];require(t["truncated"] is False and tree_sha(t["tree"])==t["sha"],"complete actual original Git tree object")
require(obs["commit"]["sha"]==obs["head"] and obs["commit"]["tree"]["sha"]==obs["root_tree"]["sha"],"same actual observed main commit and root tree")
require(next(r for r in obs["root_tree"]["tree"] if r["path"]=="reports")["sha"]==obs["reports_tree"]["sha"],"same actual complete reports tree")
subtree=obs["half8_subtree"];require(subtree["truncated"] is False,"complete actual Half8 recursive subtree")
levels={"":[]}
for r in subtree["tree"]:
 parts=r["path"].split("/");leaf=parts.pop();parent="/".join(parts);levels.setdefault(parent,[]).append(dict(r,path=leaf))
hashes={name:tree_sha(entries) for name,entries in levels.items()}
require(hashes[""]==subtree["sha"] and all(hashes[r["path"]]==r["sha"] for r in subtree["tree"] if r["type"]=="tree"),"entire recursive Git subtrees recomputed")
actual={}
for prefix in plan["allowed_prefixes"]:
 name=prefix.split("/")[1];branch=next((r for r in obs["reports_tree"]["tree"] if r["path"]==name),None)
 if branch is not None:
  require(name=="half47_lowrank8_common2662_v6_complete" and branch["type"]=="tree" and branch["sha"]==subtree["sha"],"entire observed existing target subtree")
  actual.update({prefix+r["path"]:(r["mode"],r["type"],r["sha"]) for r in subtree["tree"]})
missing,present=M.partition_missing(rows,actual)
require([r["path"] for r in missing]==obs["missing_paths"] and [r["path"] for r in present]==obs["present_equal_paths"]
 and len(missing)==321 and len(present)==5 and obs["conflicts"]==[],"actual exact main has321 missing,5 identical and no conflicts")
existing={r["path"]:r for r in obs["existing_files"]}
prefixes=[n.value for n in ast.walk(ast.parse(files["git-publisher.py"])) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith("blob %d")]
require(prefixes==["blob %d"+chr(0)],"actual Git object header contains the native NUL byte")
for r in present:
 row=existing[r["path"]];raw=row["content"].encode()
 require(pin(raw)=={k:row[k] for k in ("bytes","sha256","git_blob_sha")} and row["mode"]==r["mode"]
 and pin(raw)==dict(bytes=r["bytes"],sha256=r["sha256"],git_blob_sha=r["blob"]),"all five actual remote files read completely and identical")
missing_tree={r["path"]:(r["mode"],"blob",r["blob"]) for r in missing}
candidate=dict(actual);candidate.update(missing_tree)
scope=M.check_scope(actual,candidate,missing_tree)
require(scope["new_entries"]==321 and scope["all_untouched_tree_entries_identical"] is True,"missing-only scope preserves all observed preexisting entries")
complete=[]
if args.prepared_originals:
 require((Path(fence["job_dir"])/"launch.json").read_bytes()==fence_raw,"entire same actual current fence file")
 require(not Path(proof["old_work"]).exists() and not Path(proof["new_work"]).exists(),"publication has not been launched in either output directory")
 for row in rows:
  path=Path(row["local_path"]);require(Path("/data") in path.parents,"one explicitly prepared original under data")
  got=M.file_pin(path);require(got=={k:row[k] for k in ("bytes","sha256","blob")},"every complete original local prepared file")
  st=path.lstat();complete.append(dict(path=row["path"],local_path=str(path),original_mode=stat.S_IMODE(st.st_mode),**got))
 require(len(complete)==326 and sum(r["bytes"] for r in complete)==100414219,"all100414219 original bytes actually read")
report=dict(schema="heptatorch.r42.missing-only-source-admission.v1",
 status="PASS_COMPLETE_MISSING_ONLY_SOURCE_AND_ALL326_PREPARED_ORIGINALS" if args.prepared_originals else "PASS_COMPLETE_MISSING_ONLY_SOURCE_AND_ACTUAL_MAIN_INVERSES",
 actual_pid=os.getpid(),actual_argv=sys.orig_argv,source_only=True,wrapper=pin(new.encode()),publisher=pin(files["git-publisher.py"].encode()),whole_wrapper_inverse=True,whole_publisher_inverse=True,
 original326_prepared_plan=pin(files["prepared-plan.json"].encode()),actual_main_snapshot=obs["head"],current_missing_files=len(missing),current_full_byte_equal_files=len(present),current_conflicting_files=0,
 complete_local_prepared_files=complete,all326_local_original_bytes_read=args.prepared_originals,complete_local_bytes=sum(r["bytes"] for r in complete),
 same_original_fence_read=args.prepared_originals,historical_e39_outcome="unknown",historical_nonexecution_claimed=False,
 original_supervisor_keyword_signature_checked_without_execution=True,attempts=attempts,new_publisher_launched=False,original_jobs_rerun=False,Git_ref_modified=False)
(out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","actual_main_snapshot","current_missing_files","current_full_byte_equal_files","complete_local_bytes","all326_local_original_bytes_read","attempts","new_publisher_launched")},sort_keys=True))
