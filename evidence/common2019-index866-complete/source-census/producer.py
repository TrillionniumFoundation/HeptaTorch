import ast,hashlib,json,stat,sys,os
from pathlib import Path
OUT=Path("/home/qian-qi/heptatorch-1b03-index866-archive-inventory-v1");OUT.mkdir(exist_ok=False);os.umask(0o077)
(OUT/"producer.py").write_text(sys.argv[1])
ROOT=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3");REPO=ROOT/"repository"
driver=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-run-v3/driver.py").read_bytes()
assert hashlib.sha256(driver).hexdigest()=="11a1c54ef3ae9332d14993cb0685643fdba35189dd39603085d95aa82e19b4e7"
stage_raw=(ROOT/"derivation.json").read_bytes();assert hashlib.sha256(stage_raw).hexdigest()=="f574f848caab0981bf2e47422b44e2698072038e031175c1da24e570a270e715"
stage=json.loads(stage_raw);assert stage["source_files"]==len(stage["files"])==502
names={"sha","read","pin","protocol_sources","sources"}
nodes=[n for n in ast.parse(driver).body if isinstance(n,ast.FunctionDef)and n.name in names]
assert {n.name for n in nodes}==names
scope=dict(ast=ast,hashlib=hashlib,json=json,stat=stat,Path=Path,ROOT=ROOT,REPO=REPO,stage=stage,stage_raw=stage_raw)
exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact-original-source-binding-only>","exec"),scope)
proof=scope["sources"]();assert proof["files"]==502 and proof["all_source_bytes_and_modes_unchanged"]
nonbuild={p.relative_to(REPO).as_posix()for p in REPO.rglob("*")if p.is_file()and p.relative_to(REPO).parts[0]!="build"}
expected=set(stage["files"]);assert not(nonbuild-expected)
missing=expected-nonbuild;assert missing=={"build/pytorch-install.json","build/pytorch-reference-support-install.json","build/pytorch-reference-wheel.whl"}
assert len(nonbuild)==499
run=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-run-v3")
authority=json.loads((run/"prepare-authority.json").read_bytes());retired=json.loads(authority["retired_unobserved_launch"])
assert retired["state"]=="retired_unobserved"and retired["future_original_launch_fenced"]and retired["retirement_publication_confirmed"]
assert retired["historical_execution_outcome"]=="unknown"and retired["original_request_must_not_be_replayed"]
fence=Path(retired["job_dir"])/"launch.json"
assert hashlib.sha256(fence.read_bytes()).hexdigest()==retired["fence_sha256"]and fence.stat().st_size==retired["fence_bytes"]
v2=Path(authority["retired_unobserved_output_directory"])
roots=[Path("/home/qian-qi/heptatorch-1b03-index866-current2019-run-v1"),run,ROOT,
Path("/home/qian-qi/heptatorch-1b03-index866-installed-snapshot-v3"),
Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native"),Path(retired["job_dir"])]
if v2.exists():roots.append(v2)
rows=[]
for d in roots:
 assert d.is_dir()and not d.is_symlink();files=[]
 for p in sorted(d.rglob("*")):
  rel=p.relative_to(d)
  if d==ROOT and rel.parts[:3]==("repository","build","pytorch-reference-installed"):continue
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):assert not p.is_symlink();continue
  assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
  files.append(dict(name=rel.as_posix(),bytes=s.st_size,mode=stat.S_IMODE(s.st_mode)))
 rows.append(dict(path=str(d),files=len(files),bytes=sum(x["bytes"]for x in files),members=files))
r=dict(status="PASS_EXACT_ORIGINAL502_SOURCE_BINDING_AND_ARCHIVE_INVENTORY",source_commit="a82279042632e9a17fcccdab11249fb26d2c5db1",
original_source_binding=proof,original_source_files=stage["files"],source_files=502,nonbuild_files=499,
bound_inputs_under_build={p:stage["files"][p]for p in sorted(missing)},roots=rows,
retirement=retired,retired_unobserved_output_directory=str(v2),retired_output_directory_exists=v2.exists(),
historical_unknown_not_reclassified=True,original_request_reexecuted=False,
Saved_supplement_not_archived_until_terminal_PASS=True,native_executed=False,Torch_executed=False,
available_root_bytes=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize)
(OUT/"report.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:r[k]for k in("status","source_files","nonbuild_files","retired_output_directory_exists","available_root_bytes")}|{"roots":[{k:x[k]for k in("path","files","bytes")}for x in rows]},sort_keys=True),flush=True)
