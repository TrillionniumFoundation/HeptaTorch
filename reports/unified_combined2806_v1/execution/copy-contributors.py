import pathlib,json,hashlib,stat
old=pathlib.Path("/tmp/heptatorch-root-combined2806-restored-v1/source")
dest=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1/repository/tools/current_runtime/combined_matmul2806_v1")
manifest=json.loads((old/"contributor-manifest.json").read_bytes())
assert hashlib.sha256((old/"compose.py").read_bytes()).hexdigest()=="b6d839d635d55240fff102c91bdbb6b143e59753d09eefea66a901751d6b9d06"
assert hashlib.sha256((old/"contributor-manifest.json").read_bytes()).hexdigest()=="f49ce99620f03aff1d1b79643f8ac1e14f07f9441ab16a9a42a7dc0f07a1a127"
rows=[]
for p in sorted(old.rglob("*")):
 assert not p.is_symlink()
 if not p.is_file():continue
 n=p.relative_to(old).as_posix();b=p.read_bytes();a=p.stat();pin={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
 if n in manifest:assert pin=={k:manifest[n][k] for k in ("bytes","sha256")}
 q=dest/n;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 q.chmod(stat.S_IMODE(a.st_mode))
 assert q.read_bytes()==b and stat.S_IMODE(q.stat().st_mode)==stat.S_IMODE(a.st_mode) and (q.stat().st_dev,q.stat().st_ino)!=(a.st_dev,a.st_ino)
 rows.append({"path":n,"original":str(p),**pin,"mode":stat.S_IMODE(a.st_mode),"new_inode":True})
assert len(rows)==58 and sum(r["bytes"] for r in rows)==741497
out=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1/contributor-copy-preflight.json")
out.write_text(json.dumps({"status":"PASS_ALL58_FROZEN_CONTRIBUTORS_ORDINARY_COPIES","source_restoration_scope":"Fresh copy from root Git-restored immutable production58; old temporary native raw not recreated","files":rows},sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PASS_ALL58_FROZEN_CONTRIBUTORS_ORDINARY_COPIES","files":len(rows),"bytes":sum(r["bytes"] for r in rows)}))
