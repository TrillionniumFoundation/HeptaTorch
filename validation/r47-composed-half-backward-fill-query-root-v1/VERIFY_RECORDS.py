import base64,hashlib,json,lzma,os,pathlib,resource,signal,sys,time,zlib
P=pathlib.Path
q=json.loads(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);started=time.monotonic()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,p):return pin(b)=={k:p[k]for k in("bytes","sha256")}
def read(p,e=None):
 p=P(p);assert not any(v.is_symlink()for v in(p,*p.parents));a=p.stat();b=p.read_bytes();c=p.stat();assert (a.st_ino,a.st_size,a.st_mtime_ns)==(c.st_ino,c.st_size,c.st_mtime_ns)
 if e is not None:assert same(b,e),str(p)
 return b
root=P(q["package"])
package_files={}
for e in q["files"]:
 name=e["name"]
 b=q["inline"][name].encode()if name in q["inline"]else read(q["sources"].get(name,str(root/name)),e)
 assert same(b,e),name;package_files[name]=b
ix=json.loads(read(root/"RECORD_INDEX.json"));parts=[];offset=0
for e in ix["transport"]["parts"]:
 assert e["offset"]==offset;b=read(root/e["name"],e);parts.append(b);offset+=len(b)
assert offset==ix["transport"]["bytes"]
compressed=base64.b64decode(b"".join(parts),validate=True);assert same(compressed,ix["compressed"])
dec=lzma.LZMADecompressor();raw=dec.decompress(compressed);assert dec.eof and not dec.unused_data and same(raw,ix["decoded"])
archive=json.loads(raw);assert set(archive["files"])==set(ix["members"])
payload={}
for name,e in archive["files"].items():
 expected=ix["members"][name];assert {k:e[k]for k in expected}==expected
 data=base64.b64decode(e["data"],validate=True);assert same(data,expected);payload[name]=data
assert len(payload)==ix["count"]==51 and sum(map(len,payload.values()))==ix["total_record_bytes"]
for name in("APPLY_SOURCE.py","COMPOSITION.json","VERIFY_MODELS.py"):assert package_files[name]==payload["controls/"+name]
h=json.loads(payload["source/HANDOFF.json"]);r=json.loads(payload["source/REPORT.json"]);index=json.loads(payload["source/STATIC_SOURCE_INDEX.json"])
act=json.loads(payload["actual/receipts/half318-backward-fill-query-warning-v1/RECEIPT.json"]);obs=json.loads(payload["actual/receipts/half318-backward-fill-query-warning-v1/OBSERVED_CGROUP.json"])
assert act["exit_code"]==0 and act["error"] is None and not act["supervisor_timeout"] and act["output_complete"]
assert act["timeout_seconds"]==180 and act["memory_max_bytes"]==2147483648 and obs["memory_max"]=="2147483648" and obs["runtime_max_seconds"]==180
for k in("stdout","stderr","request","launch","observed_cgroup","unit_before","unit_after"):
 e=act[k];matches=[b for n,b in payload.items()if ix["members"][n]["original_path"]==e["path"]];assert len(matches)==1 and same(matches[0],e)
assert act["stderr"]["bytes"]==0
v=h["full_source_inverse"];packed=read(v["file"]["path"],v["file"]);d=zlib.decompressobj();invraw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and same(invraw,v["decoded"]);inv=json.loads(invraw)
counts={};changed={}
for group,rows in inv["groups"].items():
 counts[group]=len(rows);changed[group]=[]
 for name,e in rows.items():
  for side in("before","after"):assert same(e[side+"_utf8"].encode(),e[side])
  assert read(inv["after_index"][group][name]["path"],e["after"])==e["after_utf8"].encode()
  if e["before"]!=e["after"]:changed[group].append(name)
assert counts=={"source82":82,"client14":14,"canonical_client14":14}
assert len(changed["source82"])==5 and changed["client14"]==changed["canonical_client14"]==["heptatorch/_tensor.py"]
assert r["counts_after"]=={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")}
assert [index[k]for k in("functions","blocks","instructions","external_calls","unit_count")]==[4455,44691,211306,25278,64]
assert r["all64_original14_passed"]and r["complete82_forward_inverse"]and r["complete28_forward_inverse"]and r["all_functions_and64_native_ssa_passed"]and r["other26_clients_unchanged"]
assert r["actual_cold"]is None and r["actual_native"]is None and r["full_SOURCE_admission"]is None
ssa=h["native_ssa_proof"];z=payload["source/ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib"];assert same(z,ssa["file"]);dz=zlib.decompressobj();sb=dz.decompress(z)+dz.flush();assert dz.eof and not dz.unused_data and same(sb,ssa["decoded"])
result={"schema":"r47.composed-source-root-record-verifier.v1","status":"PASS_WHOLE_RECORDS_AND_EXISTING110_INVERSE_ONLY","record_files":51,"record_bytes":ix["total_record_bytes"],"source110_counts":counts,"changed_files":changed,"whole_external_inverse":v,"source_counts":r["counts_after"],"native_ssa_counts":h["native_ssa_counts"],"recorded_source_actual":{"exit_code":act["exit_code"],"elapsed_seconds":act["elapsed_seconds"],"timeout_seconds":act["timeout_seconds"],"memory_max_bytes":act["memory_max_bytes"],"pid":obs["pid"]},"root_record_verifier_elapsed_seconds":time.monotonic()-started,"root_wall_limit_seconds":120,"root_address_space_limit_bytes":2147483648,"new_source_execution":False,"new_cold":None,"new_native":None,"full_SOURCE_admission":None}
out=P(q["output"]);out.mkdir(parents=True,exist_ok=False);(out/"CONTROLLER.py").write_text(q["controller"]);(out/"REQUEST.json").write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
rb=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(rb);signal.alarm(0);print(json.dumps({"report":{"path":str(out/"REPORT.json"),**pin(rb)},"result":result},sort_keys=True))
