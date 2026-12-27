import base64,hashlib,json,pathlib,sys,zlib
q=json.loads(sys.argv[1])
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def read(e):
 p=pathlib.Path(e["path"]);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)==ident(e),str(p);return b
def unique(rows):
 d={}
 for k,v in rows:
  assert k not in d,k
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def inflate(b,p):
 assert 0<p["bytes"]<=134217728
 z=zlib.decompressobj();v=z.decompress(b,p["bytes"]+1);assert not z.unconsumed_tail;v+=z.flush();assert z.eof and not z.unused_data and pin(v)==p;return v
i=parse(read(q["index"]));assert i["count"]==q["expected_count"] and i["bytes"]==q["expected_bytes"]
encoded=read(q["payload"]);packed=base64.b64decode(encoded,validate=True);assert base64.b64encode(packed)==encoded and pin(packed)==i["payload"]["compressed"]
d=parse(inflate(packed,i["payload"]["decoded"]));assert d["schema"]=="r47.case397400.complete-records.lossless-base64.v1";assert set(d["members"])==set(i["members"])
members={}
for n,e in d["members"].items():
 p=pathlib.Path(n);assert n and not p.is_absolute() and ".."not in p.parts and str(p)==n
 assert e["encoding"]=="base64"
 b=base64.b64decode(e["data_base64"],validate=True);assert base64.b64encode(b).decode()==e["data_base64"] and pin(b)==ident(e)==ident(i["members"][n])
 assert e["original_path"]==i["members"][n]["original_path"]
 assert read(dict(path=e["original_path"],**pin(b)))==b
 members[n]=b
assert len(members)==q["expected_count"] and sum(map(len,members.values()))==q["expected_bytes"]
before=parse(members["source/PARENT_SOURCE_INDEX.json"]);after=parse(members["source/STATIC_SOURCE_INDEX.json"])
iv=q["external_inverse"];assert i["external_complete110_inverse"]==iv
inverse=parse(inflate(read(iv["file"]),iv["decoded"]))
assert inverse["before_index"]==before and inverse["after_index"]==after and inverse["whole_forward_inverse"]is True
changed=[];count=0
for g,expected in(("source82",82),("client14",14),("canonical_client14",14)):
 rows=inverse["groups"][g];assert len(rows)==expected and set(rows)==set(before[g])==set(after[g])
 for n,e in rows.items():
  b=e["before_utf8"].encode();a=e["after_utf8"].encode()
  assert pin(b)==e["before"]==ident(before[g][n]) and pin(a)==e["after"]==ident(after[g][n])
  assert read(before[g][n])==b and read(after[g][n])==a
  if b!=a:changed.append([g,n])
  count+=1
assert count==110
assert sorted(changed)==sorted([["source82","tools/current_runtime/source/"+n]for n in("runtime.hepta","manifest.json","units/alpha_f64_partition_r39_v1.hepta","units/scan3920v1_27.hepta")])
print(json.dumps(dict(status="PASS_COMPLETE50_SOURCE_RECORDS_AND110_CURRENT_INVERSE",records=len(members),record_bytes=sum(map(len,members.values())),inverse_members=count,changed=changed,source_index=pin(members["source/STATIC_SOURCE_INDEX.json"]),external_inverse_decoded=iv["decoded"],source_gate_reexecuted=False,compiler_executed=False,native_executed=False)))
