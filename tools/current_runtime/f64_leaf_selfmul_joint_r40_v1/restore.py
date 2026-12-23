"""Restore F64 leaf self-multiply and guarded mutation over the qualified tracked-view source."""
import argparse,copy,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
PREFIX="tools/current_runtime/source/"
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("basis-source","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);basis=c.direct(a.basis_source);out=c.direct(a.output)
 idx=c.index(pkg,a.inputs_sha256);c.need(not out.exists()and out.parent.is_dir()and basis not in out.parents,"fresh separate source output")
 parent={name:c.read(basis/c.relative(name),pin)[0]for name,pin in idx["parent_source_outputs"].items()}
 observed={str(p.relative_to(basis))for p in basis.rglob("*")if p.is_file()}
 c.need(observed in(set(parent),set(parent)|{"restore-report.json"}),"complete exact source membership")
 m=c.module(basis/"tools/current_runtime/build.py",idx["parent_source_outputs"]["tools/current_runtime/build.py"],"tracked_seed_fixed_builder")
 def bind(path,digest):
  raw,_=c.read(path);c.need(c.sha(raw)==digest,"full manifest-bound source");return raw
 man=c.parse(parent[PREFIX+"manifest.json"]);runtime,units,summary=m.check_sources(man,basis/PREFIX,bind)
 c.need(summary["functions"]==3963 and len(units)==42 and m.LIMITS==idx["limits"],"complete parent source and fixed compiler limits")
 delta=c.parse(c.read(pkg/"SOURCE_DELTA.json",idx["files"]["SOURCE_DELTA.json"])[0]);changes=delta["functions"]
 olddefs=m.parse_source(runtime)["definitions"];changed=runtime;inverse_rows=[]
 c.need(set(changes)=={"r41_selfmul_parent","r41_selfmul_backward","native_f32_nograd_fill_admit_v1","to_strided_view"},"exact four function scope")
 for name,row in changes.items():
  old=c.read(pkg/c.relative(row["before"]),row["before_pin"])[0];new=c.read(pkg/c.relative(row["after"]),row["after_pin"])[0]
  c.need(olddefs[name]==old and changed.count(old)==1,"complete exact predecessor "+name)
  c.need(m.signature(m.HEADER.match(old))==m.signature(m.HEADER.match(new)),"unchanged function ABI "+name)
  changed=changed.replace(old,new,1);inverse_rows.append((old,new))
 inverse=changed
 for old,new in reversed(inverse_rows):
  c.need(inverse.count(new)==1,"unique complete inverse");inverse=inverse.replace(new,old,1)
 c.need(inverse==runtime,"full aggregate inverse")
 parsed=m.parse_source(changed);defs=parsed["definitions"]
 c.need(set(defs)==set(olddefs)and len(defs)==3963 and {n for n in olddefs if olddefs[n]!=defs[n]}==set(changes),"only four whole functions changed")
 heads={n:m.HEADER.match(p["definitions"][n])[0]for e,b,p in units for n in p["exports"]}
 heads.update({n:m.HEADER.match(defs[n])[0]for n in changes})
 outputs=dict(parent);outputs[PREFIX+"runtime.hepta"]=changed;newman=copy.deepcopy(man);newman["name"]=idx["manifest_name"]
 for key in("functions","blocks","instructions"):newman["runtime"][key]=parsed[key]
 newman["runtime"]["sha256"]=c.sha(changed);old_calls=0;calls=0;changed_units=[]
 for entry,body,p in units:
  old_calls+=sum(x.decode()in p["imports"]for x in m.CALL.findall(body));value=body
  unit_changes=set(changes)&set(p["definitions"])
  if unit_changes=={"to_strided_view"}:
   c.need(body.count(olddefs["to_strided_view"])==1,"complete root64 predecessor in preserved unit")
   value=body.replace(olddefs["to_strided_view"],defs["to_strided_view"],1)
   c.need(value.count(defs["to_strided_view"])==1 and value.replace(defs["to_strided_view"],olddefs["to_strided_view"],1)==body,"whole root64 unit inverse including original declarations")
  elif unit_changes:
   names=list(p["definitions"]);imports=sorted({x.decode()for n in names for x in m.CALL.findall(defs[n])}-set(names))
   declarations=[re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",heads[n])for n in imports]
   c.need(all(v.endswith(b"external()\n")for v in declarations),"complete preserved import ABI")
   value=body.splitlines(keepends=True)[0]+b"exports("+",".join(names).encode()+b")\n"+b"".join(declarations)+b"".join(defs[n]for n in names)
  pp=m.parse_source(value,unit=True);calls+=sum(x.decode()in pp["imports"]for x in m.CALL.findall(value))
  if value!=body:changed_units.append(entry["name"])
  outputs[PREFIX+entry["path"]]=value
  for row in newman["units"]:
   if row["name"]==entry["name"]:row["sha256"]=c.sha(value)
 outputs[PREFIX+"manifest.json"]=c.encoded(newman)
 c.need(old_calls==32702 and calls==32701 and changed_units==idx["changed_units"],"exact four-function source units and external call census")
 c.need(set(outputs)==set(idx["source_outputs"])and len(outputs)==60,"complete source and frontend outputs")
 for name,pin in idx["source_outputs"].items():c.need(len(outputs[name])==pin["bytes"]and c.sha(outputs[name])==pin["sha256"],"qualified output "+name)
 for name in outputs:
  if name.startswith("client/"):c.need(outputs[name]==parent[name],"unchanged paired frontend")
 c.unchanged();out.mkdir(mode=0o700);produced={name:c.put(out/c.relative(name),raw)for name,raw in sorted(outputs.items())}
 nr,nu,ns=m.check_sources(newman,out/PREFIX,bind);c.need(nr==changed and len(nu)==42 and ns["functions"]==3963,"complete source and acyclic dependencies")
 for name,pin in produced.items():c.need(c.read(out/c.relative(name),pin)[1]==pin,"all output physical identities unchanged")
 c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(outputs),"exact output membership")
 c.unchanged();report={"schema":"heptatorch.leaf-selfmul.restore.r40.v1","status":"PASS_EXACT_60_FILE_LEAF_SELFMUL_RECONSTRUCTION","restored_files":60,"functions":3963,"units":42,"external_calls":32701,"limits":m.LIMITS,"whole_function_changes":4,"new_helpers":[],"ownership_changes":[],"full_inverse_matches_published_basis":True,"all_source_bytes_and_nine_physical_fields_unchanged":True,"paired_frontend_unchanged":True,"parent_source":str(basis),"outputs":produced,"compiler_executed":False,"full_pytorch_rewrite_complete":False}
 rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp}).decode(),end="",flush=True)
if __name__=="__main__":main()
