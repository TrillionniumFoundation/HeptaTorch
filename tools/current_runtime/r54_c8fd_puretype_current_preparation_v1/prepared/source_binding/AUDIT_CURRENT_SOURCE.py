from pathlib import Path
import hashlib,io,json,re,tarfile
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
index_raw=(ROOT/"SOURCE_INDEX.json").read_bytes();index=json.loads(index_raw)
archive=(ROOT/"SOURCE.tar.xz").read_bytes()
assert pin(archive)=={k:index["archive"][k]for k in("bytes","sha256")}
assert len(index["files"])==110
members={}
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
 for m in tf.getmembers():
  assert m.isfile()and m.name not in members and m.name in index["files"]
  assert not m.name.startswith("/")and ".."not in Path(m.name).parts
  raw=tf.extractfile(m).read()
  assert len(raw)==m.size and pin(raw)==index["files"][m.name]
  members[m.name]=raw
assert set(members)==set(index["files"])
runtime_name="source82/tools/current_runtime/source/runtime.hepta"
runtime=members[runtime_name];runtime.decode("utf-8","strict")
matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",runtime,re.M))
functions={}
for m in matches:
 name=m[1].decode();assert name not in functions;functions[name]=m[0]
assert len(functions)==4470
old=json.loads((ROOT/"R53_RELATIONS.json").read_bytes())
original={row["function"]:row["current_r53"] for row in old["scalar"]+old["entry"]}
for name,row in original.items():assert pin(row["utf8"].encode())=={k:row[k]for k in("bytes","sha256")}
root_names=old["scalar_roots"]
closure=set();queue=list(root_names)
while queue:
 name=queue.pop()
 if name in closure:continue
 assert name in functions
 closure.add(name)
 queue.extend(json.loads(x)["function"]for x in re.findall(rb"\bcall\([^\n]*\) (\{[^\n]*\})",functions[name]))
assert closure==set(old["current_scalar_closure"]) and len(closure)==11
rows=[]
for name in sorted(original):
 raw=functions[name];prior=original[name]["utf8"].encode()
 rows.append(dict(function=name,original_r53=original[name],current=dict(**pin(raw),utf8=raw.decode()),whole_equal=raw==prior,signature=raw.splitlines()[0].decode(),calls=[json.loads(x)["function"]for x in re.findall(rb"\bcall\([^\n]*\) (\{[^\n]*\})",raw)]))
entry_names={row["function"]for row in old["entry"]}
new_entry={name:functions[name].decode()for name in sorted(entry_names)}
result=dict(schema="r54.c8fd.puretype.source-full-byte-binding-review.v1",status="PASS_COMPLETE_LOCAL_SOURCE_BYTES_AND_EXPLICIT_FUNCTION_COMPARISON_ONLY",source_index=pin(index_raw),archive=pin(archive),source=pin(runtime),all110_files=[dict(path=k,**pin(v))for k,v in sorted(members.items())],complete_function_census=len(functions),roots=root_names,recursive_scalar_closure=sorted(closure),original_scalar_closure=old["current_scalar_closure"],complete_selected_functions=rows,scalar_closure_unchanged=all(functions[n]==original[n]["utf8"].encode()for n in closure),entry17_unchanged=all(functions[n]==original[n]["utf8"].encode()for n in entry_names),native_executed=False,H_process_started=False,original64_gates_executed=False,original_matrix_reexecuted=False,full_contract_qualified=False)
(ROOT/"CURRENT_SOURCE_BINDING.json").write_bytes(enc(result))
(ROOT/"CURRENT_ENTRY17.json").write_bytes(enc(new_entry))
(ROOT/"CURRENT_MANIFEST.json").write_bytes(members["source82/tools/current_runtime/source/manifest.json"])
print(json.dumps(dict(result=pin(enc(result)),source=pin(runtime),files=110,functions=len(functions),closure=len(closure),scalar_same=result["scalar_closure_unchanged"],entry_same=result["entry17_unchanged"],changed=[r["function"]for r in rows if not r["whole_equal"]],selected=len(rows),entry=pin(enc(new_entry))),sort_keys=True))
