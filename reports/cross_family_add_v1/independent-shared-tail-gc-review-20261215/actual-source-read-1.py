import pathlib,re,hashlib,json
p=pathlib.Path('/home/qian-qi/heptatorch-1b03-cross-add224-source-v6/composed/aggregate.hepta')
raw=p.read_bytes();s=raw.decode();fs={m.group(1):m.group(0) for m in re.finditer(r'(?ms)^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',s)}
names=['rankn_previous_private_tensor','dtype_original_gradient_gc_enqueue','tb221_view_meta','cross217220_view_meta','cross224_source_leaf','cross217220_metadata','tb221_metadata','u1542_rankn_adview_header_valid','tb221_previous_tensor_row_release']
out={'source':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'functions':{n:{'text':fs[n],'sha256':hashlib.sha256(fs[n].encode()).hexdigest()}for n in names if n in fs},'missing':[n for n in names if n not in fs]}
print(json.dumps(out,sort_keys=True))
