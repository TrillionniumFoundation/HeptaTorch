import sys,json,pathlib,hashlib,os,stat
P=pathlib.Path
p=json.load(sys.stdin)
out=P("/home/qian-qi/heptatorch-1b03-cross2230-final-review-v1")
out.mkdir(exist_ok=False)
def rawid(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path):
 path=P(path); st=path.lstat()
 assert stat.S_ISREG(st.st_mode) and st.st_nlink==1,str(path)
 data=path.read_bytes(); after=path.lstat()
 assert (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_mode)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode),str(path)
 return data
def doc(path): return json.loads(read(path))
def put(path,b):
 q=out/path;q.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(b,str):b=b.encode()
 q.write_bytes(b);return rawid(b)
def js(v):return json.dumps(v,sort_keys=True,indent=2)+"\n"
def pinned(path,n,h):
 b=read(path);assert rawid(b)=={"bytes":n,"sha256":h},str(path);return b
put("reader.py",sys.argv[1])
pub=P("/home/qian-qi/heptatorch-1b03-cross2230-publication-git-v1")
arc=P("/home/qian-qi/heptatorch-1b03-cross2230-complete-publication-v1")
qual=P("/home/qian-qi/heptatorch-1b03-cross217220-qualification2230-v4")
stage=P("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4")
pins={
"outer":(stage/"report.json",25990,"a6f2ee5151d285db986b1925d9e0c20d0d297bcef484bb52af3a445b25a0b05c"),
"supervised":(qual/"report.json",6096,"5ca21317ae200a54fd8dadf645a073adbb9ec761e4a115bb1609cc57f42c3d28"),
"native":(qual/"native/report.json",2150432,"dc22f9ebeaabc0742de2b8b0f1dfa43f3eefbbacd9bd427fad5c6cf0e6053bb3"),
"replay":(qual/"replay.json",1453,"b6f2a7a40e95a27d6668cef65385db4b8d22e42a799367034ae137796db15337"),
"native-process":(qual/"processes/native88/runner.json",15654,"569b77fdd5171d1cfdab55cb1f3698ea2c2e156bb64030dc0de5610d9cfbaa18"),
"replay-process":(qual/"processes/raw-replay88/runner.json",1274,"c33f46f06b7693bfb9a881fcd4529e6ed4659bdceefef3e309130323704323f3"),
"archive":(arc/"archive-receipt.json",3507,"8b6fd33e8bdc1ebf2739789f7b625947ba7a389cae63e3ae3244a6beaf63a3fb"),
"manifest":(arc/"files.json",3312169,"b302b49946eb8a6494bfaa85e9654cacffbc39958dd70de72c8b5c2aef9951c5")
}
records={}
for k,(q,n,h) in pins.items():
 b=pinned(q,n,h);records[k]=json.loads(b)
 if k not in ("native","manifest"):put("qualification/"+k+".json",b)
s=records["supervised"];r=records["replay"];a=records["archive"];o=records["outer"]
counts={"backwards":500,"chain_holds_reclaimed":352,"clears":80,"create_refusals":304,"create_rollbacks":352,"domain_refusals":8,"format_refusals":264,"gradients_created":160,"late_rollbacks":500,"legacy_family_refusals":352,"private_chain_backwards":80,"private_intermediates_retained":236,"private_leaf_backwards":100,"snapshots":6896,"tensors_retired":692,"views_created":352}
assert s["status"]=="PASS_SUPERVISED_TYPED_BACKWARD88_WITH_COMPLETE_RAW_REPLAY"
assert r["status"]=="PASS_COMPLETE_TYPED_BACKWARD88_RAW_REPLAY"
assert o["status"]=="PASS_COMPLETE_MIXED88_NATIVE_AND_RAW_REPLAY" and o["runtime_qualified"]
assert o["entire_original88_numerical_owner_release_and_reference_producers_unchanged"]
assert a["status"]=="PASS_COMPLETE_ARCHIVE_READBACK"
for x in (s,r,a,o):assert x["actual_counts"]==counts
for k,v in {"frames":5440,"fields":117232,"owner_observations":18268,"ordered_events":23708}.items():assert s[k]==r[k]==v
assert r["files_consumed"]==2675 and r["children"]==88 and s["original_reference_cases"]==88
assert r["all_full_Owner_rollback_predicates_reexecuted"] and r["every_original_frame_and_Owner_object_consumed"]
assert s["complete_build_and_fresh_reference_bound_before_and_after"] and s["all88_actual_raw_replays_complete"]
assert s["native_sha256"]==r["native_sha256"]=="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"
assert s["source_sha256"]==r["source_sha256"]=="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
assert (a["files"],a["original_bytes"],a["tar_members"])==(5804,951677603,5805)
assert a["all_files_read_back"] and a["all_input_bytes_modes_physical_and_census_unchanged"] and a["all_original_actual_failures_retained"]
assert a["whole_fixed_framework_source_files"]==554 and a["whole_parent_build_files"]==527
assert a["complete_current_cold_artifacts_per_image"]==126 and not a["multiparent217_graph_qualified"]
hc=hashlib.sha256();length=0
for x in a["archive_parts"]:
 b=pinned(x["path"],x["bytes"],x["sha256"]);assert x["offset"]==length;hc.update(b);length+=len(b)
assert {"bytes":length,"sha256":hc.hexdigest()}=={"bytes":a["archive"]["bytes"],"sha256":a["archive"]["sha256"]}
assert length==84361524
members=p["remote_members"]
expected={
"complete.tar.xz.part-000":(67108864,"7170c4197c24a28b0f9830eab3c61b17a561f0d9"),
"complete.tar.xz.part-001":(17252660,"6a1dcb014b73bc84a1ff595d26ff039834926e17"),
"files.json":(3312169,"40bdebb41856782873aca561eda37dc604a68e1b"),
"archive-receipt.json":(3507,"0fa1d0f15a7c37ee3822f2a9fa067f9b9af547a6")}
assert len(members)==4
for x in members:
 name=P(x["path"]).name;assert (x["size"],x["sha"])==expected[name]
 assert x["path"]=="evidence/cross-family2230-complete/"+name
put("remote-archive-members.json",js(members))
authorities=p["authorities"]
assert len(authorities)==34
for k,v in authorities.items():assert "/" not in k;put("authorities/"+k,v)
for key,job in (("final-complete88-native-and-replay","1a279f86be4-10ced-1d8cf"),("complete-archive","1a27a08fccc-10ced-1d945"),("publish-000","1a27a24fc9d-10ced-1d9ac"),("publish-001","1a27a28995c-10ced-1d9d0")):
 z=json.loads(authorities[key+"-status.json"])
 assert z["job_id"]==job and z["state"]=="succeeded" and z["exit_code"]==0
 assert z["output_complete"] and z["output_durable"] and z["terminal_publication_confirmed"]
 assert not z["timed_out"] and not z["cancelled"]
 assert not any(z["log_truncated"].values()) and not any(z["log_errors"].values())
repo="/home/qian-qi/heptatorch-1b03-run/repo"
index={"bytes":3667361,"sha256":"a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"}
commits=["18ba55e6439c682af3d9d7d502e1dbc919b49e4f","eb05809064c14342ee5de4d97f07ff5f4f2e8519"]
parents=["da191c69699db2c4160474cdc623c57910b630bf",commits[0]]
git_records=[]
for i in range(2):
 root=pub/("run-%03d"%i);report=doc(root/"report.json");ledger=doc(root/"all-git-processes.json")
 assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
 assert report["parent"]==parents[i] and report["commit"]==report["remote_readback"]==commits[i]
 assert report["push_exit_code"]==0 and report["shared_worktree_not_modified"]
 assert report["real_index_before"]==report["real_index_after"]==index
 assert report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
 rows=ledger["processes"];assert len(rows)==(16 if i==0 else 20)
 for n,row in enumerate(rows):
  folder=root/"git-processes"/("%04d"%n)
  assert row["process_directory"]==str(folder)
  assert row["started"] and row["exit_code"]==0 and not row["timed_out"]
  assert row["stdout_EOF"] and row["stderr_EOF"]
  assert doc(folder/"process.json")==row
  for stream in ("stdin","stdout","stderr"):assert rawid(read(folder/stream))==row[stream]
 remaining=list(range(len(rows)))
 for step in report["steps"]:
  argv=["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",repo]+step["argv"]
  candidates=[n for n in remaining if rows[n]["argv"]==argv and rows[n]["exit_code"]==step["exit_code"] and all(rows[n][stream]=={"bytes":step[stream+"_bytes"],"sha256":step[stream+"_sha256"]} for stream in ("stdout","stderr"))]
  assert candidates,(i,step)
  remaining.remove(candidates[0])
 assert len(remaining)==2
 expected_extra=[["git","-C",repo,"rev-parse","--path-format=absolute","--git-common-dir"],["git","-C",repo,"rev-parse","--git-path","index"]]
 assert [rows[n]["argv"] for n in remaining]==expected_extra
 git_records.append({"run":i,"commit":report["commit"],"report":rawid(read(root/"report.json")),"all_git_processes":rawid(read(root/"all-git-processes.json")),"actual_git_children":len(rows)})
excluded=[];exported={}
for directory,dirs,files in os.walk(pub):
 base=P(directory)
 if base==pub and "objects" in dirs:
  dirs.remove("objects");excluded.append({"path":"objects/","reason":"Private reconstructible Git object cache; every published blob identity and all actual child streams are retained."})
 dirs.sort()
 for f in sorted(files):
  path=base/f;rel=path.relative_to(pub).as_posix()
  if rel in ("run-000/git-index","run-001/git-index"):
   excluded.append({"path":rel,"identity":rawid(read(path)),"reason":"Private binary publication index, distinct from the protected shared checkout index."});continue
  b=read(path);b.decode("utf-8")
  exported[rel]=put("publication/"+rel,b)
assert len([k for k in exported if k.endswith("/process.json") and "/git-processes/" in k])==36
assert sum(x["actual_git_children"] for x in git_records)==36
put("publication-export.json",js({"files":exported,"explicit_non_evidence_cache_exclusions":excluded,"whole_git_children":36,"complete_stdout_stderr_pairs":36,"complete_stdin_streams":36}))
report={
"schema":"heptatorch.cross-family2230.final-qualification-and-publication.v1",
"status":"PASS_COMPLETE_MIXED88_NATIVE_REPLAY_ARCHIVE_AND_EXACT_REMOTE_PUBLICATION",
"source_commit":"da191c69699db2c4160474cdc623c57910b630bf","raw_first_commit":commits[0],"raw_complete_commit":commits[1],
"source_sha256":s["source_sha256"],"native_sha256":s["native_sha256"],"native_bytes":8417280,
"functions":2230,"current_cold_artifacts_per_image":126,"fixed_parent_build_files":527,"fixed_framework_source_files":554,
"original_reference_cases":88,"supported_cases":80,"bounded_native_refusals":8,"actual_counts":counts,
"frames":s["frames"],"fields":s["fields"],"owner_observations":s["owner_observations"],"ordered_events":s["ordered_events"],
"full_raw_files_consumed":r["files_consumed"],"all_source_build_reference_bindings_checked_before_and_after":True,
"all_original_actual_failures_preserved":True,"runtime_process_id":"1a279f86be4-10ced-1d8cf",
"archive":a["archive"],"archive_parts":a["archive_parts"],"archive_files":5804,"archive_original_bytes":951677603,"archive_members":5805,
"archive_complete_member_readback_receipt":rawid(read(arc/"archive-receipt.json")),"parts_rehashed_and_concatenation_verified_again":True,
"actual_publication_runs":git_records,"all_36_git_stdin_stdout_stderr_exit_receipts_rechecked":True,
"shared941_checkout_and_real_index_unchanged":True,"qualification_input_records":{k:{"path":str(q),"bytes":n,"sha256":h} for k,(q,n,h) in pins.items()},
"scope":{"dtypes":["Half","BFloat16"],"rank_min":5,"rank_max":64,"count_min":2,"count_max":262144,"geometry":"canonical positive contiguous","view_depth_max":8,"retain_graph":True,"per_node_creators":[217,220],"new_opcode":2300,"owner_family":223},
"native_refusal_semantics":{"wrong_seed_shape_matches_Torch_errors":4,"stale_shared_Version_conservative_native_refusal_Torch_succeeds":4},
"multiparent217_Add_graph_qualified":False,"independent_mixed88_CI_qualified":False,"canonical_default_runtime_changed":False,
"native_allocator_fault_injection_qualified":False,"full_pytorch_rewrite_complete":False,
"interpretation":"This reader verifies complete existing executions and publication. It launches no new native or Torch process and does not infer numerical qualification from a push."}
put("qualification.json",js(report))
allfiles={}
for path in sorted(out.rglob("*")):
 if path.is_file(): allfiles[path.relative_to(out).as_posix()]=read(path).decode("utf-8")
batches=[];current={}
for k,v in allfiles.items():
 trial={**current,k:v}
 if len(js(trial).encode())>56000 and current:
  batches.append(current);current={k:v}
 else:current=trial
 if len(js(current).encode())>65536:raise AssertionError(("export file too large",k,len(v)))
if current:batches.append(current)
batch_rows=[]
for i,b in enumerate(batches):
 rel="export/batch-%03d.json"%i;ident=put(rel,js(b));batch_rows.append({"path":str(out/rel),**ident,"files":len(b)})
put("export/index.json",js({"batches":batch_rows,"files":len(allfiles),"total_utf8_bytes":sum(len(v.encode()) for v in allfiles.values())}))
print(js({"status":report["status"],"git_children":36,"export_files":len(allfiles),"export_batches":len(batches),"output":str(out)}),end="")
