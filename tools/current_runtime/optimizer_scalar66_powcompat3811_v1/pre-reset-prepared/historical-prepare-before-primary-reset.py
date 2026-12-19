import pathlib,shutil,hashlib,json,tarfile,io,base64
r=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-v1");r.mkdir(exist_ok=False);pkg=r/"package";pkg.mkdir();stage=r/"repository";stage.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
for src,rel in [("/run/heptatorch-root-scalar65-recovery-v1/source-publication-v1","tools/current_runtime/optimizer_scalar65_f64_step_v1"),("/run/heptatorch-scalar66-powcompat3811-source-publication-v1/publication","runtime/torch_core/adam_scalar66_powcompat3811_v1"),("/run/heptatorch-scalar66-powcompat3811-actual-publication-v1/publication","tests/adam_scalar66_powcompat3811_v1/actual-v1")]:
 dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(src,dst)
s=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-v1/inputs/basis-process.py");b=s.read_bytes();assert pin(b)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523");(pkg/"basis-process.py").write_bytes(b)
beta=pathlib.Path("/run/heptatorch-beta27-comparison-v1/candidate-package-v1");ref=pathlib.Path("/run/heptatorch-optimizer-f64-workbench-v4/beta27-complete-reference-restored-v1/original/reference-beta27/actual-provenance/adam-beta27-power-f64-report.json");raw=ref.read_bytes();assert pin(raw)==dict(bytes=2359675,sha256="da47d3740d6e13b083dbf1275972d1d1c022758d40ba2830296e421a7067825a")
lock=json.loads((beta/"source-lock.json").read_bytes())
for row in lock["files"]:assert pin((beta/row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")}
files=[(p,"beta27-package-v1/"+p.relative_to(beta).as_posix()) for p in sorted(beta.rglob("*")) if p.is_file()]+[(ref,"inputs/fixed-beta27-reference.json")];rows=[];archive=r/"beta27-inputs.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6) as tf:
 for path,name in files:
  b=path.read_bytes();mode=path.stat().st_mode&511;rows.append(dict(path=name,mode=mode,**pin(b)));ti=tarfile.TarInfo("workbench/"+name);ti.size=len(b);ti.mode=mode;ti.mtime=0;tf.addfile(ti,io.BytesIO(b))
 index=dict(schema="heptatorch.scalar66.complete-workbench-index.v1",root_at_sealing="selected_complete_beta27_inputs",files=rows,file_count=len(rows),total_file_bytes=sum(x["bytes"] for x in rows),all_regular=True,all_complete_bytes=True,tar_metadata_normalized=True,original_H_physical_identity_claimed_for_copies=False);ib=dump(index);ti=tarfile.TarInfo("complete-index.json");ti.size=len(ib);ti.mode=420;ti.mtime=0;tf.addfile(ti,io.BytesIO(ib))
raw=archive.read_bytes();out=pkg/"beta27-inputs";(out/"transport").mkdir(parents=True);parts=[]
for n,offset in enumerate(range(0,len(raw),196608)):
 b=raw[offset:offset+196608];encoded=base64.b64encode(b)+b"\n";name=f"transport/part-{n:05d}.b64";(out/name).write_bytes(encoded);parts.append(dict(path=name,offset=offset,decoded=pin(b),encoded=pin(encoded)))
transport=dict(schema="heptatorch.complete-archive-transport.v1",archive=pin(raw),index=pin(ib),parts=parts,encoding="base64 independently decoded parts",part_binary_bytes=196608);(out/"transport-index.json").write_bytes(dump(transport));(out/"provenance.json").write_bytes(dump(dict(source_freeze_commit="7aba5a9837501b73952552e24c731ded8f6f1adb",actual_before_after_main_prefix="13c840",complete_candidate_package_preserved=True,all_original_source_lock_members_verified=True,reference=pin(ref.read_bytes()),complete_input_files=rows,no_Torch_resampling=True,full_original_reference_custody_preserved_by_upstream_publication=True)))
print(json.dumps(dict(root=str(r),stage=str(stage),beta_archive=pin(raw),beta_transport_index=pin((out/"transport-index.json").read_bytes()),beta_files=len(rows))))
