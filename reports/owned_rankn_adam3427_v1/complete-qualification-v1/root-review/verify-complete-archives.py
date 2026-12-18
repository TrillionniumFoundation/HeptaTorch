import base64,hashlib,json,pathlib,subprocess,sys,zlib
C=json.loads(pathlib.Path("/tmp/heptatorch-root-new-qualifications-review.json").read_text());R=pathlib.Path(C["rankn_root"]);R.mkdir(exist_ok=False)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for row in C["rankn_files"]:
 p=pathlib.PurePosixPath(row["path"]);assert not p.is_absolute() and ".." not in p.parts
 raw=row["content"].encode();assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
 target=R/p;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(raw)
 assert target.read_bytes()==raw
r=subprocess.run([sys.executable,"-I","-S","-B",str(R/"restore.py")],capture_output=True,timeout=60)
assert r.returncode==0 and r.stderr==b"",(r.returncode,r.stderr)
rankn=json.loads(r.stdout);assert rankn["status"]=="PASS_ALL_COMPLETE_EVIDENCE_BYTES" and rankn["files"]==1021
f=C["i64_gzip"];packed=base64.b64decode(f["content"]);assert pin(packed)=={k:f[k] for k in ("bytes","sha256")}
z=zlib.decompressobj(31);raw=z.decompress(packed,32*1024*1024)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail
assert pin(raw)==dict(bytes=11514874,sha256="ceb7060d155a0aa65e8bc942209ac98e1d3442dc2f0b15a784cbe5f33dc6b7c9")
doc=json.loads(raw)
print(json.dumps(dict(schema="heptatorch.root.complete-new-qualification-custody.v1",rankn=rankn,i64=dict(raw=pin(raw),gzip_CRC32_size_EOF_checked=True,complete_JSON_parsed=True,status=doc.get("status"),top_level_keys=list(doc)),native_executed_here=False),indent=2))
