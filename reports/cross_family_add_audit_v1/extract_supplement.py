import hashlib,json,pathlib,re
p=pathlib.Path('/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/runtime.hepta')
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd'
text=raw.decode();marks=list(re.finditer(r'(?m)^fn ([a-zA-Z0-9_]+)\(',text));assert len(marks)==2230
bodies={m[1]:text[m.start():marks[i+1].start() if i+1<len(marks) else len(text)] for i,m in enumerate(marks)}
names=['record','dtype_original_graph_node_release','tensor_row_release','finish_command','graph_parent_at','graph_edge_enabled','gradient_binding','gradient_reference_retain','gradient_reference_release','tb221_chain_leaf','tb221_vjp_tensor','tb221_vjp_admit','tb_ieee_accumulation_pass','tb221_gc_finalize']
out=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-cross-add-audit-v1')
index={}
for n in names:
 if n not in bodies:continue
 body=bodies[n].encode();target=out/(n+'.hepta');assert not target.exists();target.write_bytes(body);target.chmod(0o644)
 index[n]=dict(path=str(target),bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),calls=sorted(set(re.findall(r'"function":"([^"]+)"',body.decode()))))
(out/'supplement-index.json').write_text(json.dumps(dict(source=str(p),source_sha256=hashlib.sha256(raw).hexdigest(),functions=index),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(functions=index,missing=sorted(set(names)-set(index))),sort_keys=True))
