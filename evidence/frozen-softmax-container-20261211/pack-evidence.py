import hashlib,io,json,os,pathlib,stat,tarfile
D=pathlib.Path("/home/qq/heptatorch-work/20261211-1706-ci-container-draft")
P=D/"publication-v1";P.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def write(path,data):path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
report=json.loads((D/"execution-v2/report.json").read_bytes())
assert report["status"]=="PASS_NO_ORIGINAL_HOME_NATIVE_REBUILD_690_PLUS_12"
assert report["runner_sha256"]==sha((D/"tests/run_frozen_softmax_container.py").read_bytes())
assert report["official_cases"]==690 and report["inherited_controls"]==12 and report["total_frames"]==1404
assert report["cleanup_ok"] and not report["full_runtime_qualified"]
controls=json.loads((D/"configuration-controls.json").read_bytes());assert controls["count"]==19
files=[]
for root in sorted(D.iterdir()):
 if root.name in ("restored","publication-v1"):continue
 candidates=[root] if root.is_file() else sorted(root.rglob("*"))
 for path in candidates:
  if path.is_dir():continue
  meta=path.lstat();assert stat.S_ISREG(meta.st_mode) and meta.st_nlink==1,path
  raw=path.read_bytes();files.append(dict(path=path.relative_to(D).as_posix(),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(meta.st_mode)))
files.sort(key=lambda r:r["path"]);assert len({r["path"] for r in files})==len(files)
archive=P/"complete-local-evidence.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6) as tar:
 for row in files:
  raw=(D/row["path"]).read_bytes();assert sha(raw)==row["sha256"]
  member=tarfile.TarInfo(row["path"]);member.size=len(raw);member.mode=row["mode"]
  member.uid=member.gid=member.mtime=0;member.uname=member.gname=""
  tar.addfile(member,io.BytesIO(raw))
with tarfile.open(archive,"r:xz") as tar:
 members=tar.getmembers();assert [m.name for m in members]==[r["path"] for r in files]
 for member,row in zip(members,files):
  raw=tar.extractfile(member).read()
  assert member.isfile() and member.mode==row["mode"] and len(raw)==row["bytes"] and sha(raw)==row["sha256"]
  assert raw==(D/row["path"]).read_bytes()
manifest=dict(schema=1,archive=archive.name,archive_bytes=archive.stat().st_size,archive_sha256=sha(archive.read_bytes()),
 members=files,member_count=len(files),logical_bytes=sum(r["bytes"] for r in files),full_member_reverification=True,
 restored_inputs_excluded=True,restored_input_capsule_sha256="db7de91e954aa39b435c61f7341c14eb6e12c034d914fc50dbb0dadb1d34e90b")
write(P/"manifest.json",manifest)
write(P/"derivation.json",dict(original_verifier_sha256=report["frozen_verifier_sha256"],
 runner_sha256=report["runner_sha256"],complete_numerical_tail_sha256=report["complete_numerical_tail_sha256"],
 original_numerical_tail_unchanged=True,backend_only=True,actual_configuration_refusals=19,
 cloud_success_claimed=False,full_runtime_qualified=False))
(P/"RESULTS.md").write_text("""# Restricted container forward replay

The actual local container rebuilt and executed both pinned HIA images: 690 official candidate cases and 12 inherited controls passed; all 1,404 frames were observed. Both ELF byte identities and the native report match the frozen profile. The complete original numerical-verification tail is unchanged.

The controller inspected the daemon configuration before startup. The inner process confirmed a separate network namespace with loopback only, UID 1000, zero capabilities, no-new-privileges, syscall filtering, read-only source/tool/root mounts, and no original home or Docker socket. Temporary container/image cleanup succeeded. Nineteen actual configuration/verifier refusal checks passed.

The complete evidence archive includes all compiler/linker/native streams, setup/inspection streams, final and failed controllers, the original verifier, configuration refusals, process receipts, and the earlier cloud Bubblewrap failure log. Its manifest verifies every complete byte and original file mode. Restored input duplicates are excluded because the immutable recovery capsule is already committed.

This result qualifies only the frozen d2ec Float32 forward profile. It does not qualify autograd, the later integrated source, full source800, cold self-hosting, or complete PyTorch. The host controller was CPython 3.12.16 and the local isolated interpreter was CPython 3.14.4; GitHub selects its own CPython 3.12 and must produce a separate actual execution.

The first local preparation failed on an incorrect source path. The next controller stopped before execution because it did not recognize Docker's explicit true spelling for no-new-privileges. Both failures remain recorded. The successful controller accepts only true spellings and verifies the kernel status independently.
""")
write(P/"package-report.json",dict(status="PASS_COMPLETE_LOCAL_EVIDENCE_PACKAGED",member_count=len(files),
 archive_bytes=manifest["archive_bytes"],archive_sha256=manifest["archive_sha256"],
 logical_bytes=manifest["logical_bytes"],complete_member_byte_comparison=True,native_execution_job="1a265cc5986-10ced-9a36",
 cloud_success_claimed=False,scope="frozen d2ec forward only"))
prefix="evidence/frozen-softmax-container-20261211/"
mapping=[
 (".github/workflows/native-softmax.yml",D/".github/workflows/native-softmax.yml"),
 ("tests/run_frozen_softmax_container.py",D/"tests/run_frozen_softmax_container.py"),
 ("docs/native-softmax-ci.md",D/"docs/native-softmax-ci.md"),
 *[(prefix+name,P/name) for name in ("RESULTS.md","complete-local-evidence.tar.xz","manifest.json","derivation.json","package-report.json")],
 (prefix+"local-native-report.json",D/"execution-v2/report.json"),
 (prefix+"configuration-controls.json",D/"configuration-controls.json"),
 (prefix+"container-preflight.json",D/"execution-v2/container-preflight.json"),
 (prefix+"authoritative-process-receipts.json",D/"authoritative-process-receipts.json"),
 (prefix+"cloud-bwrap-failure.log",D/"cloud-bwrap-failure.log"),
 (prefix+"pack-evidence.py",D/"pack-evidence.py"),
]
rows=[]
for destination,source in mapping:
 raw=source.read_bytes();rows.append(dict(path=destination,source=str(source),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100644"))
write(P/"publish-map.json",dict(schema=1,files=rows,total_bytes=sum(r["bytes"] for r in rows)))
print(json.dumps(dict(status="PASS",publication_files=len(rows),archive_members=len(files),
 archive_bytes=manifest["archive_bytes"],archive_sha256=manifest["archive_sha256"],total_bytes=sum(r["bytes"] for r in rows)),sort_keys=True),flush=True)
