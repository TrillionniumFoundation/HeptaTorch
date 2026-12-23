"""Restore the exact qualified HIA self-multiply increment over the published tracked-seed v7."""
import argparse,copy,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
PREFIX="tools/current_runtime/source/"
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
 idx=c.index(pkg,a.inputs_sha256);basepkg=repo/c.relative(idx["basis_namespace"]);basis=out.with_name(out.name+".basis");work=out.with_name(out.name+".restore-work");reverse=out.with_name(out.name+".inverse")
 c.need(not any(p.exists()for p in(out,basis,work,reverse)) and out.parent.is_dir(),"fresh restore outputs")
 oldraw,oldpin=c.read(basepkg/"INPUTS.json",idx["basis_index"]);oldidx=c.parse(oldraw)
 for name,pin in oldidx["files"].items():c.read(basepkg/c.relative(name),pin)
 c.need(oldidx["source_outputs"]==idx["basis_outputs"] and oldidx["limits"]==idx["limits"],"exact published source basis")
 c.unchanged();work.mkdir(mode=0o700)
 phase=c.phase(work,"published-seed-release-v7",[sys.executable,"-I","-S","-B",basepkg/"restore.py","--repository",repo,"--output",basis,"--inputs-sha256",idx["basis_index"]["sha256"]],900)
 parent={name:c.read(basis/c.relative(name),pin)[0]for name,pin in idx["basis_outputs"].items()}
 m=c.module(basis/"tools/current_runtime/build.py",idx["basis_outputs"]["tools/current_runtime/build.py"],"selfmul_fixed_builder")
 def bind(path,digest):
  b,_=c.read(path);c.need(c.sha(b)==digest,"complete source bytes");return b
 man=c.parse(parent[PREFIX+"manifest.json"]);runtime,units,summary=m.check_sources(man,basis/PREFIX,bind);olddefs=m.parse_source(runtime)["definitions"]
 c.need(len(olddefs)==3951 and len(units)==42 and m.LIMITS==idx["limits"],"complete unmodified source contract")
 delta=c.parse(c.read(pkg/"SOURCE_DELTA.json",idx["files"]["SOURCE_DELTA.json"])[0]);changed=runtime;changes={}
 for row in delta["functions"]:
  name=row["name"];old=c.read(pkg/c.relative(row["old"]),row["old_pin"])[0];new=c.read(pkg/c.relative(row["new"]),row["new_pin"])[0]
  c.need(name not in changes and olddefs[name]==old and changed.count(old)==1,"exact predecessor whole function")
  c.need(m.signature(m.HEADER.match(old))==m.signature(m.HEADER.match(new)),"unchanged function ABI")
  changed=changed.replace(old,new,1);changes[name]=(old,new)
 c.need(len(changes)==13,"exact thirteen changed whole functions")
 helpers={}
 for row in delta["new_helpers"]:
  name=row["name"];body=c.read(pkg/c.relative(row["source"]),row["pin"])[0]
  c.need(name not in olddefs and name not in helpers and body.startswith(("fn "+name+"(").encode())and body.endswith(b"end\n"),"explicit complete new helper")
  helpers[name]=body;changed+=body
 c.need(list(helpers)==idx["new_helper_names"]and len(helpers)==12,"exact twelve new helpers")
 inverse=changed
 for name,body in helpers.items():c.need(inverse.count(body)==1,"unique helper inverse");inverse=inverse.replace(body,b"",1)
 for old,new in reversed(list(changes.values())):c.need(inverse.count(new)==1,"unique whole inverse");inverse=inverse.replace(new,old,1)
 c.need(inverse==runtime,"full aggregate predecessor inverse")
 parsed=m.parse_source(changed);defs=parsed["definitions"]
 c.need(len(defs)==3963 and set(defs)==set(olddefs)|set(helpers),"complete new source coverage")
 c.need({n for n in olddefs if defs[n]!=olddefs[n]}==set(changes),"all remaining original functions byte identical")
 members={e["name"]:list(p["definitions"])for e,b,p in units if e["name"]not in m.SUPPORT}
 for row in delta["new_helpers"]:members[row["owner"]].append(row["name"])
 plan=c.parse(c.read(pkg/"OWNERSHIP.json",idx["files"]["OWNERSHIP.json"])[0])
 for move in plan["moves"]:
  name=move["function"];c.need(name in members[move["from"]] and name not in members[move["to"]],"exact ownership predecessor")
  c.need(name in olddefs and defs[name]==olddefs[name] and len(defs[name])==move["body_bytes"] and c.sha(defs[name])==move["body_sha256"],"whole unchanged function relocation")
  members[move["from"]].remove(name);members[move["to"]].append(name)
 heads={name:m.HEADER.match(p["definitions"][name])[0]for e,b,p in units for name in p["exports"]}
 heads.update({name:m.HEADER.match(body)[0]for name,body in defs.items()})
 newman=copy.deepcopy(man);newman.pop("expected_native_sha256",None);newman["name"]=idx["manifest_name"]
 for key in("functions","blocks","instructions"):newman["runtime"][key]=parsed[key]
 newman["runtime"]["sha256"]=c.sha(changed)
 outputs={name:raw for name,raw in parent.items()if not name.startswith(PREFIX)}
 outputs[PREFIX+"runtime.hepta"]=changed;old_external=0;external=0
 for entry,body,p in units:
  old_external+=sum(x.decode()in p["imports"]for x in m.CALL.findall(body));value=body
  if entry["name"]not in m.SUPPORT:
   names=members[entry["name"]]
   if names!=list(p["definitions"])or any(n in olddefs and olddefs[n]!=defs[n]for n in names):
    imports=sorted({x.decode()for n in names for x in m.CALL.findall(defs[n])}-set(names))
    declarations=[re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",heads[n])for n in imports]
    c.need(all(d.endswith(b"external()\n")for d in declarations),"exact external signatures")
    value=body.splitlines(keepends=True)[0]+b"exports("+",".join(names).encode()+b")\n"+b"".join(declarations)+b"".join(defs[n]for n in names)
  parsed_unit=m.parse_source(value,unit=True);external+=sum(x.decode()in parsed_unit["imports"]for x in m.CALL.findall(value))
  outputs[PREFIX+entry["path"]]=value
  for row in newman["units"]:
   if row["name"]==entry["name"]:
    if value!=body:row.pop("expected_object_sha256",None)
    row["sha256"]=c.sha(value)
 outputs[PREFIX+"manifest.json"]=c.encoded(newman)
 c.need(old_external==32768 and external==32707==plan["final_external"]and external<=32768,"exact source relocation capacity")
 c.need(set(outputs)==set(idx["source_outputs"])and len(outputs)==60,"complete source and paired client")
 for name,pin in idx["source_outputs"].items():c.need(len(outputs[name])==pin["bytes"]and c.sha(outputs[name])==pin["sha256"],"exact qualified source output "+name)
 alias=c.parse(c.read(pkg/"PRIMITIVE_ALIAS.json",idx["files"]["PRIMITIVE_ALIAS.json"])[0]);clone=alias["name"]
 c.need(defs[clone].replace(("fn "+clone+"(").encode(),b"fn getw(",1)==olddefs["getw"],"whole primitive ABI and body inverse")
 for row in alias["callees"]:
  name=row["function"];before=olddefs[name];needle=b'"function":"getw"';replacement=('"function":"'+clone+'"').encode()
  c.need(before.count(needle)==row["call_sites"]and defs[name]==before.replace(needle,replacement)and defs[name].replace(replacement,needle)==before,"complete mechanical word-load callee inverse")
 seed=defs["strided_external_seed_valid_v7"]
 c.need(seed==olddefs["strided_external_seed_valid_v7"]and len(seed)==idx["retained_seed_helper"]["bytes"]and c.sha(seed)==idx["retained_seed_helper"]["sha256"],"latest tracked-leaf arbitrary-axis seed helper byte identical")
 invdefs=m.parse_source(inverse)["definitions"];roundtrip={name:body for name,body in parent.items()if not name.startswith(PREFIX)}
 roundtrip[PREFIX+"runtime.hepta"]=inverse;roundtrip[PREFIX+"manifest.json"]=parent[PREFIX+"manifest.json"]
 for entry,body,part in units:
  if entry["name"]in m.SUPPORT:recovered=body
  else:
   names=list(part["definitions"]);first=part["definitions"][names[0]];at=body.index(first);prefix=body[:at]
   c.need(prefix+b"".join(olddefs[name]for name in names)==body,"complete original unit prefix and ordered bodies")
   recovered=prefix+b"".join(invdefs[name]for name in names)
  c.need(recovered==body,"whole module reverse byte identity");roundtrip[PREFIX+entry["path"]]=recovered
 c.need(set(roundtrip)==set(parent)==set(idx["basis_outputs"])and all(roundtrip[name]==parent[name]for name in parent),"full sixty-file inverse")
 parent_report=c.parse(c.read(basis/"restore-report.json")[0]);regression_basis=c.direct(Path(parent_report["basis"]))
 c.need(regression_basis==out.with_name(out.name+".basis.basis"),"explicit original joint-v6 source basis")
 for name,pin in idx["regression_basis_outputs"].items():c.read(regression_basis/c.relative(name),pin)
 c.unchanged();reverse.mkdir(mode=0o700);reverse_pins={name:c.put(reverse/c.relative(name),body)for name,body in sorted(roundtrip.items())}
 for name,pin in idx["basis_outputs"].items():c.need(c.read(reverse/c.relative(name),pin)[1]==reverse_pins[name],"complete inverse readback and nine physical fields")
 reverse_report=c.put(work/"inverse-report.json",c.encoded({"status":"PASS_FULL60_INVERSE","files":60,"basis":str(basis),"output":str(reverse),"outputs":reverse_pins,"full_function_and_unit_inverse":True}))
 c.unchanged();out.mkdir(mode=0o700);produced={name:c.put(out/c.relative(name),body)for name,body in sorted(outputs.items())}
 nr,nu,ns=m.check_sources(newman,out/PREFIX,bind);c.need(nr==changed and len(nu)==42 and ns["functions"]==3963,"complete parsed unit coverage and dependency graph")
 for name,pin in produced.items():c.need(c.read(out/c.relative(name),pin)[1]==pin,"output physical identity")
 c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(outputs),"complete source tree membership")
 c.unchanged();report={"schema":"heptatorch.selfmul-joint.restore.r40.v1","status":"PASS_EXACT_60_FILE_SELFMUL_RECONSTRUCTION","restored_files":60,"functions":3963,"units":42,"external_calls":32707,"limits":m.LIMITS,"whole_function_changes":13,"new_helpers":list(helpers),"ownership_changes":plan["moves"],"full_inverse_matches_published_basis":True,"full_sixty_file_inverse":True,"inverse_report":reverse_report,"regression_basis_source":str(regression_basis),"tracked_seed_helper_unchanged":True,"all_source_bytes_and_nine_physical_fields_unchanged":True,"paired_frontend_unchanged":True,"basis":str(basis),"basis_index":oldpin,"outputs":produced,"phase":phase,"compiler_executed":False,"full_pytorch_rewrite_complete":False}
 rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp}).decode(),end="",flush=True)
if __name__=="__main__":main()
