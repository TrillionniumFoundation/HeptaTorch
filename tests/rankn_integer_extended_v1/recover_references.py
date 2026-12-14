#!/usr/bin/env python3
"""Verify a complete published archive and restore only its exact reference files."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "fe2c639650ca0fc631c3b4d7b1a2df8c84b4d0b9"
SPECS = {
 "compare": ("evidence/rankn-i64-compare-recovered-20261212", "archive-manifest.json",
  "a3bff2b4e82a5da0c711cb393a2eee10f0e229a22d4b3456a2477631a1e529f6", {"reference/": "reference"}),
 "dim_reduce": ("tests/rankn_i64_dim_reduce/evidence", "manifest.json",
  "30462c7f4eab2631742885aefad26f4582bc7430e0f611bd296d63a9991b4769", {"reference/": "reference"}),
 "multi_reduce": ("tests/rankn_i64_multi_reduce/evidence", "manifest.json",
  "b782fc41f87b9be58a8881a32b21903ef9f66dc5eed435ffa46104f4a6be59db", {"reference/": "reference"}),
 "binary": ("tests/rankn_i64_binary/evidence", "manifest.json",
  "28ae6843d7243335cbeb6694a00aabf29cf560bee38429681e257448c788f989", {"oracle/reference/": "reference"}),
 "default_binary": ("tests/rankn_i64_default_binary/evidence", "manifest.json",
  "ad3314be4130305cab3a6d8c7c4f9a7432fbcf0dcc92933c363bcbb636470bc7",
  {"oracle/reference/": "reference", "huge-empty-oracle/reference/": "huge-empty-reference"}),
 "all_reduce": ("tests/rankn_i64_reduce/evidence", "manifest.json",
  "dbc7fd8580563b996337f1d42d2ceb4428839c1c5739b74b6c171def6fd29101", {"oracle/reference/": "reference"}),
}

def need(condition, message):
 if not condition:
  raise AssertionError(message)

def sha(raw):
 return hashlib.sha256(raw).hexdigest()

def file_record(path):
 before = path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary input")
 value, length = hashlib.sha256(), 0
 with path.open("rb") as stream:
  for block in iter(lambda: stream.read(1 << 20), b""):
   value.update(block)
   length += len(block)
 identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
 need(identity(before) == identity(path.lstat()) and length == before.st_size, "stable entire input")
 return dict(bytes=length, sha256=value.hexdigest(), mode=stat.S_IMODE(before.st_mode))

def save(path, value):
 with path.open("x") as stream:
  stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")

def main():
 parser = argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--component", choices=tuple(SPECS), required=True)
 parser.add_argument("--manifest", type=Path, required=True)
 parser.add_argument("--output", type=Path, required=True)
 args = parser.parse_args()
 need(__debug__, "assertions enabled")
 directory, manifest_name, manifest_sha, prefixes = SPECS[args.component]
 manifest_raw = args.manifest.read_bytes()
 need(sha(manifest_raw) == manifest_sha, "whole fixed published manifest")
 manifest = json.loads(manifest_raw)
 expected = {row["path"]:row for row in manifest["files"]}
 need(len(expected) == len(manifest["files"]), "unique declared archive members")
 for name in expected:
  p = PurePosixPath(name)
  need(not p.is_absolute() and p.parts and ".." not in p.parts and str(p) == name, "safe exact member name")
 need(not args.output.exists(), "fresh recovery directory")
 args.output.mkdir(parents=True)
 if args.component == "compare":
  length, digest = manifest["archive_bytes"], manifest["archive_sha256"]
  volumes = [dict(path=manifest["archive"],bytes=length,sha256=digest)]
 elif isinstance(manifest.get("archive"),dict):
  item = manifest["archive"]
  length, digest = item["bytes"], item["sha256"]
  volumes = [dict(path=item["file"],bytes=length,sha256=digest)]
 else:
  length, digest = manifest["bytes"], manifest["sha256"]
  volumes = manifest.get("volumes") or [dict(path="actual-records.tar.xz",bytes=length,sha256=digest)]
 archive = args.output/"original-archive.tar.xz"
 compressed, total_compressed, parts = hashlib.sha256(), 0, []
 with archive.open("xb") as assembled:
  for number, volume in enumerate(volumes):
   part = args.output/("original-volume-"+str(number))
   with part.open("xb") as sink:
    process = subprocess.run(["/usr/bin/git","show",COMMIT+":"+directory+"/"+volume["path"]],
     cwd=ROOT,stdin=subprocess.DEVNULL,stdout=sink,stderr=subprocess.PIPE,timeout=300)
   need(process.returncode == 0, ("exact git archive read",process.stderr.decode()))
   actual = file_record(part)
   need(actual["bytes"] == volume["bytes"] and actual["sha256"] == volume["sha256"], "whole original compressed volume")
   parts.append(dict(git_path=directory+"/"+volume["path"],**actual))
   with part.open("rb") as stream:
    for block in iter(lambda:stream.read(1 << 20),b""):
     assembled.write(block)
     compressed.update(block)
     total_compressed += len(block)
 need(total_compressed == length and compressed.hexdigest() == digest, "whole original archive")
 seen, total, selected = set(), 0, {}
 with tarfile.open(archive,"r|xz") as collection:
  for member in collection:
   need(member.isfile() and member.name in expected and member.name not in seen, "one declared regular original file")
   wanted = expected[member.name]
   need(member.size == wanted["bytes"] and member.mode == wanted["mode"], "exact original size and mode")
   stream = collection.extractfile(member)
   need(stream is not None, "complete original member stream")
   destination = None
   for prefix, subdir in prefixes.items():
    if member.name.startswith(prefix):
     relative = member.name[len(prefix):]
     need(relative and "/" not in relative, "flat original reference directory")
     (args.output/subdir).mkdir(exist_ok=True)
     destination = args.output/subdir/relative
     break
   output = destination.open("xb") if destination else None
   value, member_length = hashlib.sha256(), 0
   try:
    for block in iter(lambda:stream.read(1 << 20),b""):
     value.update(block)
     member_length += len(block)
     if output is not None:
      output.write(block)
   finally:
    if output is not None:
     output.close()
   need(member_length == wanted["bytes"] and value.hexdigest() == wanted["sha256"], "every complete original member")
   if destination:
    destination.chmod(wanted["mode"])
    actual = file_record(destination)
    need(actual == {k:wanted[k] for k in ("bytes","sha256","mode")}, "independent recovered file readback")
    selected[member.name] = dict(destination=str(destination),**actual)
   seen.add(member.name)
   total += member_length
 need(seen == set(expected), "every declared original file present exactly once")
 for key in ("file_count","original_files"):
  if key in manifest:
   need(len(seen) == manifest[key], "complete file denominator")
 for key in ("original_bytes","uncompressed_bytes"):
  if key in manifest:
   need(total == manifest[key], "complete byte denominator")
 for prefix, subdir in prefixes.items():
  wanted = {name[len(prefix):] for name in expected if name.startswith(prefix)}
  need(wanted and {p.name for p in (args.output/subdir).iterdir()} == wanted, "complete original reference file set")
 result = dict(schema="heptatorch.integer-extended.original-reference-recovery.v1",
  status="PASS_ENTIRE_PUBLISHED_ARCHIVE_AND_EXACT_REFERENCE_RECOVERY",component=args.component,
  git_commit=COMMIT,git_manifest=directory+"/"+manifest_name,manifest_sha256=manifest_sha,
  archive_bytes=length,archive_sha256=digest,volumes=parts,original_files=len(seen),original_bytes=total,
  references=selected,source_sha256=sha(Path(__file__).read_bytes()),
  native_executed=False,torch_executed=False,inherited_parent_acceptance=False)
 save(args.output/"reference-recovery.json",result)
 print(json.dumps(dict(status=result["status"],component=args.component,original_files=len(seen),
  original_bytes=total,reference_files=len(selected))),flush=True)

if __name__ == "__main__":
 main()
