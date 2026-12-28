import sys,os,json,hashlib,zlib,base64,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
base=Path("/home/qq/HeptaTorch-work/r47-afcab-getw-machine-census-root-v2");out=base/"selection-v1";out.mkdir(exist_ok=False);t=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("SELECT.py",sys.argv[2].encode());sraw=sys.argv[1].encode();assert pin(sraw)==dict(bytes=53831,sha256="847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc");S=json.loads(sraw);put("GETW25_SPEC.json",sraw)
rraw=(base/"REPORT.json").read_bytes();assert pin(rraw)==dict(bytes=17089,sha256="0a90efb96f9359da2a09174ce28a2c5a762bd8d4b040dc47b960b7ba7a1b439d");R=json.loads(rraw)
raw=(base/"COMPLETE_ORIGINAL64_STACK_RECORDS.json").read_bytes();assert pin(raw)==dict(bytes=3457648,sha256="079d07bd5b053e19b390860377d79477810e1a2ab8d45c110c8c9cbf3ae65fe9");V=json.loads(raw)
assert len(V["units"])==64 and R["native"]==dict(bytes=16756736,sha256="afcab5cdf5c091018a770ae7cbf29ed95c19cbb5d80f2b4ff08253b43b340aea")
rows=R["selected_functions"];aliases={x["name"]:x for x in rows if x["name"].startswith("r43_local_getw_")};canon=[x for x in rows if x["name"]=="getw"and x["symbol"]];private=[x for x in rows if x["name"]=="getw"and not x["symbol"]]
assert len(rows)==34 and len(aliases)==32 and len(canon)==len(private)==1 and canon[0]["unit"]=="scan3920v1_00"and private[0]["unit"]=="rng03"
assert set(S["functions"])<set(aliases)and len(S["functions"])==25
chosen=[];cold=Path("/home/qq/HeptaTorch-work/r47-latest7f-compiler-correction-original64-numeric-v1/original-cold-v1/cold")
for name,f in S["functions"].items():
 row=aliases[name];assert row["unit"]==f["owner"]and row["size"]==942 and row["decoded_frame"]==992
 original=f["before_utf8"].encode();assert pin(original)==f["before"]
 src=(cold/(row["unit"]+".hepta")).read_bytes();assert src.count(original)==1
 u=next(u for u in V["units"]if any(r["name"]==name and not r["imported"]for r in u["records"]));assert hashlib.sha256(src).hexdigest()==u["source_sha256"]
 chosen.append(row)
encoded=base64.b64encode(zlib.compress(raw,6))+b"\n";archive=put("COMPLETE_ORIGINAL64_STACK_RECORDS.json.zlib.b64",encoded)
packed=base64.b64decode(encoded[:-1],validate=True);assert zlib.decompress(packed)==raw
report=put("REPORT.json",dict(schema="r47.afcab.getw25.namespace-qualified-machine-baseline.v1",status="PASS_ORIGINAL_IMAGE_BASELINE_ONLY",selected_aliases=chosen,selected_alias_count=25,selected_old_machine_bytes=sum(x["size"]for x in chosen),all32_alias_count=32,all32_old_machine_bytes=sum(x["size"]for x in aliases.values()),canonical_runtime_reader=canon[0],separate_rng_private_reader=private[0],complete_original64_records=dict(transport=archive,compressed=pin(packed),decoded=pin(raw)),selection_spec=pin(sraw),existing_image=R["native"],original_stack=R["original_stack"],elapsed_seconds=time.monotonic()-t,new_wrapper_machine_bytes=None,new_image_bytes=None,new_stack_measurement=False,source_executed=False,compiler_executed=False,native_executed=False))
print(json.dumps(dict(status="PASS_ORIGINAL_IMAGE_BASELINE_ONLY",report=report,archive=archive,elapsed_seconds=time.monotonic()-t)),flush=True)
