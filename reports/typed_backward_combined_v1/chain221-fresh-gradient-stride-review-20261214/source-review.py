import hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
data=json.load(sys.stdin)
root=Path("/data/heptatorch-1b03-audit221-strides-v1")
root.mkdir(parents=True,exist_ok=False)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 b=path.lstat()
 assert stat.S_ISREG(b.st_mode) and b.st_nlink==1
 raw=path.read_bytes();a=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 assert key(a)==key(b) and len(raw)==b.st_size
 return raw
def identity(raw):return {"bytes":len(raw),"sha256":digest(raw)}
def funcs(raw):
 found=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
 result={m[1].decode():m[0] for m in found}
 assert len(found)==len(result)==len(re.findall(rb"^fn ",raw,re.M))
 return result
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
parent=Path("/data/heptatorch-1b03-combined220/common2043-v2-a/native/runtime.hepta")
parent_raw=read(parent)
assert digest(parent_raw)=="d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
pf=funcs(parent_raw)
assert len(pf)==2043
versions={}
for version,files in data["versions"].items():
 directory=root/version;directory.mkdir()
 for name,text in files.items():
  raw=text.encode()
  with (directory/name).open("xb") as out:out.write(raw)
  assert read(directory/name)==raw
 emitter=load("audit_"+version+"_emitter",directory/"emit.py")
 assert emitter.build().encode()==read(directory/"kernels.hepta"),"complete exact emitter output"
 composer=load("audit_"+version+"_composer",directory/"compose.py")
 source,admission=composer.compose(parent)
 with (directory/"aggregate.hepta").open("xb") as out:out.write(source)
 with (directory/"source-admission.json").open("x") as out:json.dump(admission,out,sort_keys=True,indent=2);out.write("\n")
 assert read(directory/"aggregate.hepta")==source
 versions[version]=(source,funcs(source),admission,{name:identity(read(directory/name)) for name in files})
old,of,oa,oi=versions["original"]
current,cf,ca,ci=versions["current"]
assert digest(current)=="3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604"
assert len(current)==6475044 and len(cf)==2067
assert set(of)==set(cf)
changed={n for n in cf if cf[n]!=of[n]}
assert changed=={"tb221_backward"},changed
assert oi["emit.py"]==ci["emit.py"] and oi["kernels.hepta"]==ci["kernels.hepta"]
shared={"command","tensor_row_release","u1542_rankn_adview_or_original_descriptor_valid"}
assert {n for n in pf if pf[n]!=cf[n]}==shared
added=set(cf)-set(pf);assert len(added)==24
# Independently invert the entire aggregate, including its ordered exact appended tail.
tail=current[len(parent_raw):] if False else b""
matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",current,re.M))
first_added=next(m.start() for m in matches if m[1].decode() not in pf)
base=current[:first_added]
assert {m[1].decode() for m in matches if m.start()>=first_added}==added
for name in shared:
 assert base.count(cf[name])==1
 base=base.replace(cf[name],pf[name],1)
assert base==parent_raw
derived=ca["derived_whole_body_inverses"]["tb221_backward"]
body=cf["tb221_backward"]
replacements=derived["explicit_replacements"]
assert len(replacements)==2
for row in reversed(replacements):
 after=row["after"].encode();before=row["before"].encode()
 assert body.count(after)==1
 body=body.replace(after,before,1)
inverse_map={v:k for k,v in derived["callee_mapping"].items()}
body=re.sub(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")',
 lambda m:m[1]+inverse_map.get(m[2].decode(),m[2].decode()).encode()+m[3],body)
assert body.startswith(b"fn tb221_backward(")
body=body.replace(b"fn tb221_backward(",b"fn tb220_backward(",1)
assert body==pf["tb220_backward"]
layout=replacements[1]["after"].encode()
assert layout.count(b'{"function":"putw"}')==1
assert b'lg6:u64 = call(lg0,lg2) {"function":"rankn_stride_base"}' in layout
assert b'lg26:u64 = int.add.wrap(lg21,lg24)' in layout
assert b'lg28:u64 = call(lg16,lg26,lg27) {"function":"putw"}' in layout
assert b'lg3:u64 = call(lg0,lg1) {"function":"dptr"}' in layout
assert b'lg4:u64 = call(lg0,lg3) {"function":"getw"}' in layout
assert b'lg5:u64 = call(lg0,lg1) {"function":"rankn_stride_base"}' in layout
assert b'lg27:u64 = call(lg16,lg25) {"function":"getw"}' in layout
assert b'block first_layout_ready(b55:mutbuf,b56:u64,b57:u64)' in layout
# All original first-publication instructions remain after the new prefix.
old_first=of["tb221_backward"].split(b"block first(b55:mutbuf,b56:u64,b57:u64)\n",1)[1]
current_first=cf["tb221_backward"].split(b"block first_layout_ready(b55:mutbuf,b56:u64,b57:u64)\n",1)[1]
assert current_first==old_first
assert read(parent)==parent_raw
selected=["tb220_backward","u1555_rankn_typed_view_vjp_tensor","rankn_stride_base","u1555_rankn_typed_view_vjp_base_contiguous","u1542_rankn_adview_base_valid"]
selected_result={}
functions_dir=root/"parent-functions";functions_dir.mkdir()
for name in selected:
 raw=pf[name];(functions_dir/(name+".hepta")).write_bytes(raw)
 assert read(functions_dir/(name+".hepta"))==raw
 selected_result[name]={"identity":identity(raw),"body":raw.decode(),"calls":sorted(set(m.decode() for m in re.findall(rb'"function":"([^"]+)"',raw)))}
report={"schema":"heptatorch.independent-chain221-stride-source-review.v1",
 "status":"PASS_EXACT_SOURCE_AND_INVERSES_ONLY","fixed_parent":identity(parent_raw),
 "original_commit":data["original_commit"],"current_commit":data["current_commit"],
 "original_source":identity(old),"current_source":identity(current),
 "original_producers":oi,"current_producers":ci,
 "exact_whole_parent_inverse":True,"exact_corrected220_backward_inverse":True,
 "actual_function_count":len(cf),"parent_function_count":len(pf),
 "changed_from_first221":sorted(changed),"changed_parent_gateways":sorted(shared),
 "unchanged_parent_functions":len(pf)-len(shared),
 "added_functions":sorted(added),"all_other_added_functions_unchanged":True,
 "complete_emitter_outputs_match_both_checked_in_kernels":True,
 "only_new_layout_write_uses_fresh_gradient_stride_base":True,
 "old_first_bump_retain_bind_and_entire_suffix_unchanged":True,
 "all_original_parent_source_bytes_unchanged_after_review":True,
 "runtime_qualified_by_this_review":False,"full_pytorch_rewrite_complete":False,
 "selected_parent_functions":{n:{k:v for k,v in row.items() if k!="body"} for n,row in selected_result.items()}}
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
(root/"selected-parent-functions.json").write_text(json.dumps(selected_result,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
