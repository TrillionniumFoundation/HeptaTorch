#!/usr/bin/env python3
import base64,hashlib,io,json,pathlib,shutil,stat,tarfile
FIRST=pathlib.Path("/tmp/HeptaTorch-scalar67-legacy-H-v1")
ROOT=pathlib.Path("/tmp/HeptaTorch-scalar67-legacy-H-v2")
OUT=pathlib.Path("/tmp/HeptaTorch-scalar67-legacy-H-complete-publication-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
run=json.loads((ROOT/"actual-v1/report.json").read_bytes())
outer=json.loads((ROOT/"report.json").read_bytes())
status=json.loads((ROOT/"H-control/status.json").read_bytes())
assert run["status"]=="PASS_ALL_COMPLETE_FROZEN_MATRICES"and len(run["phases"])==8 and not run["existing_build_recompiled"]
assert outer["status"]=="PASS_FRESH_H_PHYSICAL_SOURCE_ADMISSION_AND_ALL_OLD_MATRICES"and len(outer["phases"])==3
assert status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]and not status["timed_out"]and not status["cancelled"]
for channel,size in (("stdout",20079),("stderr",0)):
 raw=(ROOT/"H-control"/channel).read_bytes()
 assert len(raw)==size==status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]
 assert status["log_synced"][channel]and not status["log_truncated"][channel]and status["log_errors"][channel]is None
for t in [*[r["terminal"]for r in outer["phases"]],*[x["terminal"]for x in run["phases"]]]:
 assert t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
 assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
OUT.mkdir(exist_ok=False);PUB=OUT/"publication";PUB.mkdir();(PUB/"transport").mkdir()
rows=[];archive=OUT/"complete-actual.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tf:
 for label,root in(("failed-v1",FIRST),("successful-v2",ROOT)):
  for path in sorted(p for p in root.rglob("*")if p.is_file()):
   assert not path.is_symlink();raw=path.read_bytes();name=label+"/"+path.relative_to(root).as_posix()
   row=dict(path=name,mode=stat.S_IMODE(path.stat().st_mode),**pin(raw));rows.append(row)
   ti=tarfile.TarInfo("workbench/"+name);ti.size=len(raw);ti.mode=row["mode"];ti.mtime=0;tf.addfile(ti,io.BytesIO(raw))
 index=dict(schema="heptatorch.scalar66.complete-workbench-index.v1",root_at_sealing=dict(failed_v1=str(FIRST),successful_v2=str(ROOT)),files=rows,file_count=len(rows),total_file_bytes=sum(r["bytes"]for r in rows),all_regular=True,all_complete_bytes=True,tar_metadata_normalized=True,original_H_physical_identity_claimed_for_copies=False)
 ib=dump(index);ti=tarfile.TarInfo("complete-index.json");ti.size=len(ib);ti.mode=0o644;ti.mtime=0;tf.addfile(ti,io.BytesIO(ib))
for row in rows:
 label,relative=row["path"].split("/",1);p=({"failed-v1":FIRST,"successful-v2":ROOT}[label])/relative
 assert pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==row["mode"]
data=archive.read_bytes();parts=[]
for n,offset in enumerate(range(0,len(data),196608)):
 raw=data[offset:offset+196608];encoded=base64.b64encode(raw)+b"\n";name=f"transport/part-{n:05d}.b64";(PUB/name).write_bytes(encoded);parts.append(dict(path=name,offset=offset,decoded=pin(raw),encoded=pin(encoded)))
transport=dict(schema="heptatorch.complete-archive-transport.v1",archive=pin(data),index=pin(ib),parts=parts,encoding="base64, each part independently decoded, concatenate decoded bytes",part_binary_bytes=196608)
(PUB/"transport-index.json").write_bytes(dump(transport))
for original,name in[(ROOT/"sealing/restore.py","restore.py"),(ROOT/"actual-v1/report.json","complete-run-report.json"),(ROOT/"report.json","complete-H-run-report.json"),(ROOT/"source-admission-report.json","complete-source-admission-report.json"),(ROOT/"source-materialization.json","source-materialization.json"),(ROOT/"reference-restoration.json","reference-restoration.json"),(ROOT/"sealing/seal.py","seal.py")]:
 shutil.copyfile(original,PUB/name)
for p in sorted((ROOT/"H-control").iterdir()):
 shutil.copyfile(p,PUB/("H-"+p.name))
report=dict(status="PASS_ALL_COMPLETE_3825_FROZEN_LEGACY_REGRESSIONS_AND_FAILED_MATERIALIZATION_SEALED",files=len(rows),total_file_bytes=index["total_file_bytes"],archive=pin(data),index=pin(ib),parts=len(parts),all_complete_bytes_and_modes_unchanged=True,original_failed_job="1a28dee3c1e-774e-849c",fresh_actual_job="1a28df4f091-774e-84f4",H_status=status,all_66_existing_products_completely_admitted=True,all1225_cold_files_kept_in_prior_complete_cold_publication=True,all_source_native_pure_outputs_and_control_streams_included=True,both_complete_reference_restore_trees_included=True,original_source_commit="8fff6c7466e17771966cc6a1e71027f759919959",integrated_source_commit="3c7a5d765bc6ae572996274c42a71faf6ba62a18",H_controller_source_commit="f27742c2086e9afdabb703f8f7ed8833d7703449",source=run["source"],native=run["native"],run_report=pin((PUB/"complete-run-report.json").read_bytes()),source_admission=pin((PUB/"complete-source-admission-report.json").read_bytes()),existing_build_recompiled=False,Torch_resampled=False,old_primary_job_resumed=False,original14_qualification_inherited=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
(PUB/"sealing-report.json").write_bytes(dump(report))
(PUB/"README.md").write_text("# Actual unchanged scalar67 legacy regressions on H\n\nThe exact3825 source and existing13320192-byte image were admitted from all1225 original cold files and all66 paired products. All eight unchanged legacy native/pure stages passed on job1a28df4f091-774e-84f4: public48, HTOPT065wide8, beta27 and boundary88. Three numerical matrices have zero differences, all original negative controls, and zero process/Torch attempts in their pure readers. No image was rebuilt or fixed reference resampled.\n\nThe complete archive contains every file in the failed-v1 and successful-v2 fresh work directories, including both full1348-file frozen-reference restores, all132 consumer sources, all public frame ledgers, complete reports and child controls, and complete H request/launch/terminal/lossless streams. The first failed job rejected physical0600 source modes before native execution; its entire directory remains intact. The successor restored original0644 modes without changing consumer bytes or predicates.\n\nThe existing319770636-byte cold build remains in its previously published1225-file archive; this fresh regression archive includes its complete admission records, not a duplicate cold archive. Original35, same-imageF641124/1175 and original Owner/lifetime qualification remain separate required gates. Formal full-rewrite acceptance is not claimed.\n\nUse restore.py --verify-only --report PATH for complete transport/tar/pin verification, or --output FRESH_PATH --report PATH to restore both complete fresh work trees. Restored copies do not inherit old physical inode/custody identities.\n")
for p in PUB.rglob("*"):
 if p.is_file():p.chmod(0o644)
print(json.dumps(report,sort_keys=True),flush=True)
