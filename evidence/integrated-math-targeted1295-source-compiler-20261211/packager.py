#!/usr/bin/env python3
"""Package frozen1295 source and actual26 compiler units without executing any qualification."""
import ast,base64,hashlib,io,json,lzma,os,stat,struct,sys,tarfile,traceback,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";R=B/"HeptaTorch"
S=B/"integrated-math-targeted1295-draft-v1/source-v1"
Q=B/"integrated-math-targeted1295-draft-v1/compiler-v1"
PREP=B/"integrated-math-targeted1295-draft-v1/validation-preparation-v1"
P=B/"publication-integrated-math-targeted1295-source-compiler-v2"
E="evidence/integrated-math-targeted1295-source-compiler-20261211"
D="tools/current_runtime/integrated_math_targeted1295_v1"
SOURCE="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
RESTORE_SOURCE="#!/usr/bin/env python3\n\"\"\"Restore every declared original from the exact multipart CAS archive, then verify bytes and modes.\"\"\"\nimport argparse,hashlib,io,json,os,stat,tarfile\nfrom pathlib import Path,PurePosixPath\ndef sha(raw):return hashlib.sha256(raw).hexdigest()\ndef need(ok,message):\n if not ok:raise AssertionError(message)\ndef safe(root,name):\n p=PurePosixPath(name)\n need(not p.is_absolute() and p.parts and all(x not in(\"..\",\".\",\"\")for x in p.parts),\"safe relative original path\")\n target=root.joinpath(*p.parts)\n need(target.is_relative_to(root),\"restored path inside fresh output\")\n return target\ndef restore(index_path,output):\n index_path=Path(index_path).resolve(strict=True);index=json.loads(index_path.read_bytes())\n output=Path(output).absolute();need(not output.exists(),\"fresh restoration directory\")\n output.mkdir(parents=True);root=output/\"restored\";root.mkdir();objects=output/\"objects\";objects.mkdir()\n parts=[]\n for row in index[\"parts\"]:\n  raw=safe(index_path.parent,row[\"path\"]).read_bytes()\n  need(len(raw)==row[\"bytes\"] and sha(raw)==row[\"sha256\"],\"entire archive part\")\n  parts.append(raw)\n archive=b\"\".join(parts)\n need(len(archive)==index[\"archive_bytes\"] and sha(archive)==index[\"archive_sha256\"],\"entire deterministic archive\")\n with tarfile.open(fileobj=io.BytesIO(archive),mode=\"r:xz\")as tf:\n  members=tf.getmembers()\n  need(len({m.name for m in members})==len(members) and all(m.isfile()and not(m.issym()or m.islnk())for m in members),\"only unique ordinary CAS members\")\n  catalog_raw=tf.extractfile(\"catalog.json\").read()\n  need(sha(catalog_raw)==index[\"catalog_sha256\"],\"entire original member catalog\")\n  catalog=json.loads(catalog_raw)\n  declared={\"catalog.json\"}|{\"objects/\"+row[\"sha256\"]for row in catalog[\"objects\"]}\n  need({m.name for m in members}==declared,\"exact entire CAS archive census\")\n  for row in catalog[\"objects\"]:\n   raw=tf.extractfile(\"objects/\"+row[\"sha256\"]).read()\n   need(len(raw)==row[\"bytes\"] and sha(raw)==row[\"sha256\"],\"whole actual CAS object\")\n   with(objects/row[\"sha256\"]).open(\"xb\")as f:f.write(raw)\n   (objects/row[\"sha256\"]).chmod(0o400)\n for row in catalog[\"files\"]:\n  p=safe(root,row[\"path\"]);p.parent.mkdir(parents=True,exist_ok=True)\n  raw=(objects/row[\"sha256\"]).read_bytes()\n  need(len(raw)==row[\"bytes\"],\"whole original extent\")\n  with p.open(\"xb\")as f:f.write(raw)\n  p.chmod(row[\"mode\"])\n  s=p.lstat()\n  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row[\"mode\"] and\n   s.st_size==row[\"bytes\"] and sha(p.read_bytes())==row[\"sha256\"],\"actual restored original bytes and physical mode\")\n actual=sorted(p.relative_to(root).as_posix()for p in root.rglob(\"*\")if p.is_file())\n need(actual==[row[\"path\"]for row in catalog[\"files\"]],\"complete restored original path census\")\n result=dict(status=\"PASS_COMPLETE_ARCHIVE_PHYSICAL_RESTORATION_ONLY\",originals=len(catalog[\"files\"]),\n  original_bytes=sum(row[\"bytes\"]for row in catalog[\"files\"]),objects=len(catalog[\"objects\"]),\n  cas_bytes=sum(row[\"bytes\"]for row in catalog[\"objects\"]),all_original_bytes_and_modes=True,\n  archive_sha256=index[\"archive_sha256\"],catalog_sha256=index[\"catalog_sha256\"],\n  native_executed=False,compiler_executed=False)\n (output/\"report.json\").write_text(json.dumps(result,sort_keys=True,indent=2)+\"\\n\")\n return result\nif __name__==\"__main__\":\n p=argparse.ArgumentParser(description=__doc__);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True)\n a=p.parse_args();print(json.dumps(restore(a.index,a.output),sort_keys=True))\n"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def stable(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular original "+str(path))
 raw=path.read_bytes();b=path.lstat()
 signature=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(signature(a)==signature(b) and len(raw)==a.st_size,"unchanged full original "+str(path))
 need(pin is None or sha(raw)==pin,"whole original pin "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def write(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode)
def dump(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def authority(terminal,output,job):
 need(terminal["job_id"]==output["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0,"actual successful original job")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[k]is True,"complete authority "+k)
 need(terminal["timed_out"]is terminal["cancelled"]is False and
  terminal["log_synced"]==dict(stdout=True,stderr=True) and terminal["log_errors"]==dict(stdout=None,stderr=None) and
  terminal["log_truncated"]==dict(stdout=False,stderr=False),"actual durable untruncated original logs")
 for stream in("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw) and
   row["text"].encode()==raw and terminal["log_bytes"][stream]==dict(seen=len(raw),stored=len(raw)),"whole original stream")
 need(output["stderr"]["size"]==0,"actual completed original stderr empty")

ROOT_PINS={
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/source-v1/report.json": "04383e60894d03d64a7b3da39da662aba67fba65fff67a4ecb9c06aeb39368b5",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/source-v1/aggregate.hepta": "aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/source-v1/whole-parent-inverses.json": "48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/source-v1/input-inventory.json": "aaf39f4b3fc0e52a53f25188e9ac6b44e4b1e6a51b848822d134756522f8eeb2",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/source-v1/actual-authority-raw-v1.json": "ff4861f5b51b4de990f07f1bf61c9a55841f6cd2e25eb8e87ac6ade984adccff",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/compiler-v1/report.json": "ad74609a3bee8d244d1abfc217096716466e64def6e77595805e3d11d6d6d7be",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/compiler-v1/authoritative-terminal.json": "5ddab71c515639f60c8257b942202dfc996375e0d3853fcd9388e522ac994997",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/compiler-v1/authoritative-output.json": "91fd671e8503ff32ca98a74d72d3562ac1fbee3380f7f70f67134d4363bac53f",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/validation-preparation-v1/report.json": "b85677a23c327e50aeae36d4aca0495c95227a0d464d4b2f11a490d47abfcc7e",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/validation-preparation-v1/authoritative-terminal.json": "39bfb2b1d5a2ebb69a540462831fafa33e057e8eededd16438b40b37c1a86d08",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/validation-preparation-v1/authoritative-output.json": "542adf7fe3db518826141c7f15e43cd0ed6a074ef2db537e3b075ee9d2f0a479",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-integrated-math-targeted1295-v1.py": "f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-integrated-math-targeted1295-v1.py": "87f78dbc1e91ed3a067b64ba79202852e72091d943d3aba9f1e518ed50469e1e",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-integrated-math-targeted1295-v1.py": "b3e9934a8cd08a87405fa3f6710c1d09d6bcc53dcfd0f0cb741addad883559e2",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-integrated-math-targeted1295-v1-derivation.json": "e7bb4abf0057122fe812ca23c7abe57d2481c4900b0a7e5a42647c1b96af13ab",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-targeted-retained1271-v1.py": "64d9512e4270a15ff21bb4f88bf5b0c19d3937a4372ee26362a0489633aeaeaa",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-targeted-retained1271-v1-derivation.json": "c9d878931e27789aa84d55036976e1669d5c106ab723df31c007807b8d407cc0",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-single-owner-targeted-subset1251-v1.py": "fe04d0aa05bde525034e9dcda9081b8b2b580cf8f913b5f73d0579747dedf328",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-integrated1295-original250-and26-v1.py": "7732254149edced6781d99a0d42bb0de749ca5b8beb78061b91721c6111ecca9",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-integrated-math-targeted1295-original250-v12.py": "82e089d2374d2b1fb99c81154dc76d9c40f4d4ce2e1ce126f3717a9eca0f0121",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-integrated-math-targeted1295-original250-v12-derivation.json": "a9d3860d91a151418f382e05c8baa8bc22428d2ea4d314f3bed0b71c4df7e94a",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-retained-intermediate-v11.py": "aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-retained-intermediate-v11-derivation.json": "f12acc667d03142cfea85f1aca3cb62deb532556f208195b6fc7e0645e3496f8",
 "/home/qq/heptatorch-work/20261210-96be4b2d/targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl": "820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da",
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-softmax-exact1247-two-cold-increment-v1.py": "25a25e7b1604b7af8e458c31c6cec0171cc9867585d4a9ef4fb2825832aaa761"
}

PACKAGER_DERIVATION=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-integrated-math-targeted1295-source-compiler-v2-derivation.json")
ROOT_PINS.update({
 "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-integrated-math-targeted1295-source-compiler-v1.py": "2935074878ff158f709536b3e6e1601c164162e99c134fbe700be3da9ae18e72",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/package-preparation-v1/v1-authoritative-terminal.json": "018eea57e55bb28f38137c41f5a24842c302eaf32ad239529144eb74f85aef2d",
 "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-math-targeted1295-draft-v1/package-preparation-v1/v1-authoritative-output.json": "35c57fe659283be683eaee2aa20b6756520685d5efcafb38f25a8ca2ce624650"
})
def jsonfile(path,pin=None):return json.loads(stable(path,pin)[0])
def exact_tree(root):
 root=Path(root);need(root.is_dir()and not root.is_symlink(),"whole original directory");result=[]
 for p in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
  mode=p.lstat().st_mode;need(not p.is_symlink()and(stat.S_ISDIR(mode)or stat.S_ISREG(mode)),"ordinary complete directory member")
  if stat.S_ISREG(mode):result.append(p)
 return result
def raw_call(bundle,key):
 call=bundle[key];need(call.get("isError",False)is False,"actual original successful tool response")
 chunks=[x["text"]for x in call["content"]if x["type"]=="text"];need(len(chunks)==1,"one complete original raw object")
 return json.loads(chunks[0])
def complete_inverse(source,derivation,marker,previous):
 text=stable(source)[0].decode();d=jsonfile(derivation);old=stable(previous,d["previous_sha256"])[0]
 a=text.index("\n # BEGIN "+marker+"\n")+1;z=text.index("\n # END "+marker+"\n")+len("\n # END "+marker+"\n")
 core=text[:a]+text[z:];need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"whole controller derived core")
 inverse=core
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"exact controller inverse count");inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==old,"entire original controller recovered")
 return dict(source=str(source),source_sha256=sha(text.encode()),derivation=str(derivation),derivation_sha256=sha(stable(derivation)[0]),
  previous=str(previous),previous_sha256=sha(old),edits=len(d["edits"]),whole_file_inverse=True)
def main():
 P.mkdir(parents=True,exist_ok=False)
 try:
  pack_derivation=jsonfile(PACKAGER_DERIVATION);pack_new=Path(__file__).read_bytes()
  need(sha(pack_new)==pack_derivation["after_sha256"],"entire v2 packager identity")
  pack_inverse=pack_new.decode()
  for edit in reversed(pack_derivation["edits"]):
   need(pack_inverse.count(edit["after"])==edit["count"],"whole packager correction inverse count")
   pack_inverse=pack_inverse.replace(edit["after"],edit["before"],edit["count"])
  need(pack_inverse.encode()==stable(Path(pack_derivation["before_path"]),pack_derivation["before_sha256"])[0],"complete original failed v1 packager bytes")
  for p,pin in ROOT_PINS.items():stable(Path(p),pin)
  sr=jsonfile(S/"report.json");cr=jsonfile(Q/"report.json");ar=jsonfile(S/"actual-authority-raw-v1.json")
  st=raw_call(ar,"status_raw_call_tool_result");so=raw_call(ar,"output_raw_call_tool_result")
  authority(st,so,"1a266b1a8de-10ced-a831")
  need(json.loads(so["stdout"]["text"])=={k:sr[k]for k in("status","source_sha256","functions","blocks","physical_units","whole_two_parent_and_common_byte_inverses","compiler_executed","native_executed")},"entire actual source emitted summary")
  ct=jsonfile(Q/"authoritative-terminal.json");co=jsonfile(Q/"authoritative-output.json")
  authority(ct,co,"1a266c1ceeb-10ced-a8fe")
  authority(jsonfile(PREP/"authoritative-terminal.json"),jsonfile(PREP/"authoritative-output.json"),"1a266c16889-10ced-a8f5")
  need(sr["source_sha256"]==cr["source_sha256"]==SOURCE and sr["functions"]==cr["functions"]==1295 and
   sr["physical_units"]==cr["units"]==26 and sr["blocks"]==cr["blocks"]==17077 and sr["all_inputs_unchanged"]is cr["all_inputs_unchanged"]is True,"same actual source/compiler complete identity")
  need(cr["status"]=="PASS_INTEGRATED1295_ALL_ORIGINAL_PHYSICAL_COMPILER_UNITS_ONLY"and
   cr["linker_executed"]is cr["model_executed"]is cr["native_runtime_executed"]is cr["whole800_source_seal"]is False and
   cr["objects_reused_by_cold_build"]is False and len(cr["processes"])==26,"compiler-only exact scope")
  emitted=[json.loads(x)for x in co["stdout"]["text"].splitlines()]
  need(len(emitted)==28 and emitted[-1]=={k:cr[k]for k in("status","source_sha256","functions","units")}and
   emitted[0]==dict(stage="all-physical-units",source_sha256=SOURCE,units=26,per_unit_timeout_seconds=120),"all original actual compiler stdout records")
  need([r["unit"]for r in emitted[1:-1]]==[r["name"]for r in cr["processes"]]and
   [r["completed"]for r in emitted[1:-1]]==list(range(1,27))and all(r["units"]==26 and r["status"]=="PASS_COMPILER_ONLY"for r in emitted[1:-1]),"all26 actual compiler completion lines")
  inverses=[
   complete_inverse(C/"compile-integrated-math-targeted1295-v1.py",C/"compile-integrated-math-targeted1295-v1-derivation.json","INTEGRATED1295 COMPILER WHOLE INVERSE",C/"compile-targeted-retained1271-v1.py"),
   complete_inverse(C/"compile-targeted-retained1271-v1.py",C/"compile-targeted-retained1271-v1-derivation.json","RETAINED COMPILER FULL INVERSE",C/"compile-single-owner-targeted-subset1251-v1.py")]
  old_ast=ast.parse(stable(C/"compile-targeted-retained1271-v1.py")[0]);new_ast=ast.parse(stable(C/"compile-integrated-math-targeted1295-v1.py")[0])
  def loop(tree):
   matches=[n for n in ast.walk(tree)if isinstance(n,ast.For)and isinstance(n.target,ast.Tuple)and[n.id for n in n.target.elts if isinstance(n,ast.Name)]==["entry","unit","description"]]
   need(len(matches)==1,"one whole original physical compiler loop");return ast.dump(matches[0],include_attributes=False)
  need(loop(old_ast)==loop(new_ast),"complete original physical compilation/120-second/object-bound loop AST unchanged")
  source_inventory=jsonfile(S/"input-inventory.json");supplied={}
  def expected(path,meta):
   path=Path(path);need(path.is_absolute(),"absolute original input");raw,mode=stable(path,meta["sha256"])
   need(len(raw)==meta["bytes"],"entire exact frozen input extent")
   if str(path)in supplied:need(supplied[str(path)]["sha256"]==meta["sha256"]and supplied[str(path)]["bytes"]==meta["bytes"],"one complete input identity")
   supplied[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=mode)
  for p,m in source_inventory.items():expected(p,m)
  for p,m in cr["input_manifest"].items():expected(p,m)
  source_roots=[("source",S),("compiler",Q),("preparation",PREP)]
  trees={label:exact_tree(root)for label,root in source_roots}
  all_selected={str(p)for paths in trees.values()for p in paths}|set(supplied)|set(ROOT_PINS)|{str(Path(__file__).resolve()),str(PACKAGER_DERIVATION)}
  logical=sum(Path(p).stat().st_size for p in all_selected)
  required=16*1024**3+8*logical+64*1024**2;available=os.statvfs(B).f_bavail*os.statvfs(B).f_frsize
  need(available>=required,"preserve original16GiB reserve plus measured full package and restoration headroom")
  originals={};byphysical={};objects={};cas=P/"objects";cas.mkdir()
  def add(path,name,pin=None):
   path=Path(path);raw,mode=stable(path,pin);need(not name.startswith("/")and".."not in Path(name).parts,"safe original archive name")
   if str(path)in byphysical:return byphysical[str(path)]
   need(name not in originals,"unique complete original archive name");digest=sha(raw)
   if digest not in objects:write(cas/digest,raw,0o400);objects[digest]=dict(sha256=digest,bytes=len(raw))
   else:need((cas/digest).read_bytes()==raw,"whole duplicate CAS equality")
   row=dict(path=name,physical_path=str(path),bytes=len(raw),sha256=digest,mode=mode);originals[name]=row;byphysical[str(path)]=row;return row
  for label,root in source_roots:
   for p in trees[label]:add(p,label+"/"+p.relative_to(root).as_posix(),ROOT_PINS.get(str(p)))
  for p,meta in sorted(supplied.items()):add(Path(p),"inputs/"+Path(p).relative_to("/").as_posix(),meta["sha256"])
  for p,pin in sorted(ROOT_PINS.items()):add(Path(p),"controllers/"+Path(p).name if Path(p).parent==C else "inputs/"+Path(p).relative_to("/").as_posix(),pin)
  add(Path(__file__).resolve(),"packager/"+Path(__file__).name)
  add(PACKAGER_DERIVATION,"packager/"+PACKAGER_DERIVATION.name)
  products=[]
  for row in cr["processes"]:
   name=row["name"];need(row["exit_code"]==0 and row["timed_out"]is False and row["timeout_seconds"]==120 and row["stdout_EOF"]is row["stderr_EOF"]is True and row["stderr_bytes"]==0,"actual whole compiler process success")
   need(jsonfile(Q/"objects"/(name+".process.json"))==row,"entire actual compiler process receipt")
   unit=stable(Q/"objects"/(name+".hepta"),row["input_sha256"])[0];obj=stable(Q/"objects"/(name+".o"),row["stdout_sha256"])[0];err=stable(Q/"objects"/(name+".stderr"),row["stderr_sha256"])[0]
   need(len(unit)==row["input_bytes"]and len(obj)==row["stdout_bytes"]and err==b""and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62 and len(obj)<=cr["original_limits"]["object_bytes"],"all26 complete original x86-64 objects and bounded physical streams")
   products.append(dict(name=name,source=byphysical[str(Q/"objects"/(name+".hepta"))],object=byphysical[str(Q/"objects"/(name+".o"))],stderr=byphysical[str(Q/"objects"/(name+".stderr"))],process=byphysical[str(Q/"objects"/(name+".process.json"))]))
  need({p.name for p in (Q/"objects").glob("*.o")}=={r["name"]+".o"for r in cr["processes"]},"exact complete26 object census")
  proof=jsonfile(S/"whole-parent-inverses.json");parents=[]
  for p in proof["parents"]:
   raw=stable(Path(p["source_path"]),p["sha256"])[0];restored=stable(S/"restored-parents"/(p["name"]+".hepta"),p["sha256"])[0]
   need(raw==restored and len(raw)==p["bytes"],"all three complete original parent source bytes");need(str(Path(p["source_path"]))in byphysical,"complete parent physical file archived")
   parents.append(dict(name=p["name"],original=byphysical[p["source_path"]],restored=byphysical[str(S/"restored-parents"/(p["name"]+".hepta"))]))
  need(len(parents)==3,"all3 complete parents")
  root_census=[dict(label=label,path=str(root),files=[p.relative_to(root).as_posix()for p in trees[label]])for label,root in source_roots]
  files=sorted(originals.values(),key=lambda r:r["path"])
  scope=dict(source_sha256=SOURCE,functions=1295,blocks=17077,physical_compiler_units=26,all26_objects_and_streams=True,complete_source_root=True,complete_compiler_root=True,all_three_complete_parent_sources=True,
   source_generation_inputs=len(source_inventory),compiler_inputs=len(cr["input_manifest"]),all_frozen_generation_and_compiler_input_bytes=True,
   model_results_included=False,model_directory_enumerated=False,model_job="1a266c1d396-10ced-a8ff",linker_executed=False,native_runtime_executed=False,whole800_source_seal=False,cold_build_qualification=False,transitive_historical_source_proof_closure_claimed=False,previous_qualification_transferred=False)
  catalog=dict(schema="heptatorch.integrated1295.complete-source-compiler-cas.v1",files=files,objects=[objects[k]for k in sorted(objects)],closed_roots=root_census,scope=scope)
  ep=P/"payload"/E;dp=P/"payload"/D;ep.mkdir(parents=True);dp.mkdir(parents=True)
  catalog_raw=(json.dumps(catalog,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();write(ep/"complete-members.json",catalog_raw)
  print(json.dumps(dict(stage="frozen-complete-source-and26-products",originals=len(files),original_bytes=sum(r["bytes"]for r in files),cas_objects=len(objects),cas_bytes=sum(r["bytes"]for r in objects.values()),free_bytes_before=available,required_bytes=required)),flush=True)
  archive=P/"complete.cas.tar.xz"
  with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6)as z:
   with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as tf:
    def member(name,raw):
     info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o400;info.mtime=info.uid=info.gid=0;info.uname=info.gname=""
     tf.addfile(info,io.BytesIO(raw))
    member("catalog.json",catalog_raw)
    for digest in sorted(objects):member("objects/"+digest,(cas/digest).read_bytes())
  raw=archive.read_bytes();parts=[]
  for ordinal,off in enumerate(range(0,len(raw),9000000)):
   part=raw[off:off+9000000];name="archive/complete.cas.tar.xz.part-%04d"%ordinal;write(ep/name,part);parts.append(dict(path=name,bytes=len(part),sha256=sha(part),git_blob_sha1=gitsha(part)))
  index=dict(schema="heptatorch.integrated1295.source-compiler-archive-index.v1",archive_bytes=len(raw),archive_sha256=sha(raw),catalog_sha256=sha(catalog_raw),parts=parts,complete_original_files=len(files),complete_original_bytes=sum(r["bytes"]for r in files),binary_blobs_uploaded=False,scope=scope)
  dump(ep/"archive-index.json",index);write(ep/"restore.py",RESTORE_SOURCE.encode())
  module=type(sys)("actual1295_restore");exec(compile(RESTORE_SOURCE,str(ep/"restore.py"),"exec"),module.__dict__)
  restoration=module.restore(ep/"archive-index.json",P/"roundtrip")
  for row in files:
   actual,mode=stable(Path(row["physical_path"]),row["sha256"]);restored=P/"roundtrip/restored"/row["path"]
   need(restored.read_bytes()==actual and len(actual)==row["bytes"]and mode==row["mode"]==stat.S_IMODE(restored.stat().st_mode),"all original entire bytes and physical modes independently restored")
  for label,root in source_roots:need([p.relative_to(root).as_posix()for p in exact_tree(root)]==next(r["files"]for r in root_census if r["label"]==label),"each complete frozen directory census unchanged")
  production=[]
  for name in("aggregate.hepta","build.py","partition.py","owners.hepta","step_impl.hepta","whole-parent-inverses.json","input-inventory.json"):
   src=S/name;data,mode=stable(src);write(dp/name,data,mode);production.append(dict(path=D+"/"+name,original=str(src),sha256=sha(data)))
  for folder in("before","after","added"):
   for src in exact_tree(S/folder):
    name=folder+"/"+src.relative_to(S/folder).as_posix();data,mode=stable(src);write(dp/name,data,mode);production.append(dict(path=D+"/"+name,original=str(src),sha256=sha(data)))
  for name in("derive-integrated-math-targeted1295-v1.py","admit-integrated-math-targeted1295-v1.py","compile-integrated-math-targeted1295-v1.py","compile-integrated-math-targeted1295-v1-derivation.json"):
   data,mode=stable(C/name,ROOT_PINS[str(C/name)]);write(dp/"validation"/name,data,mode);production.append(dict(path=D+"/validation/"+name,original=str(C/name),sha256=sha(data)))
  for label,root,names in(("source",S,("report.json","actual-authority-raw-v1.json","partition/manifest.json")),
   ("compiler",Q,("report.json","authoritative-terminal.json","authoritative-output.json","source/manifest.json","partition-and-identity.json","integrated1295-complete-source-admission.json")),
   ("preparation",PREP,("report.json","authoritative-terminal.json","authoritative-output.json","compiler-launch-receipt.json","model-launch-receipt.json"))):
   for name in names:write(ep/"actual"/label/name,stable(root/name)[0])
  for name in("compile-targeted-retained1271-v1.py","compile-targeted-retained1271-v1-derivation.json","compile-single-owner-targeted-subset1251-v1.py","prepare-integrated1295-original250-and26-v1.py"):write(ep/"controllers"/name,stable(C/name)[0])
  write(ep/"packager.py",stable(Path(__file__))[0])
  write(ep/"packager-derivation.json",stable(PACKAGER_DERIVATION)[0])
  for name in("v1-authoritative-terminal.json","v1-authoritative-output.json"):write(ep/"preserved-packager-failure"/name,stable(B/"integrated-math-targeted1295-draft-v1/package-preparation-v1"/name)[0])
  dump(ep/"frozen-inputs.json",dict(source_generation=source_inventory,compiler=cr["input_manifest"],all_complete_physical_bytes_in_archive=True))
  dump(ep/"all26-products.json",products);dump(ep/"whole-controller-inverses.json",inverses);dump(ep/"three-complete-parents.json",parents);dump(ep/"production-map.json",production)
  dump(ep/"validation.json",dict(status="PASS_COMPLETE_SOURCE_AND26_COMPILER_EVIDENCE_PHYSICAL_RESTORATION_ONLY",scope=scope,source_job=st["job_id"],compiler_job=ct["job_id"],actual_source_and_compiler_authority=True,all26_objects_and_full_process_streams=True,complete_controller_inverses=inverses,original_compiler_loop_AST_unchanged=True,all_directory_censuses_unchanged=True,all_original_live_bytes_and_modes_unchanged=True,restore=restoration,packager_compiler_executed=False,packager_linker_executed=False,packager_model_executed=False,packager_native_executed=False))
  notes=("# Integrated mathematical and targeted-autograd1295: source and compiler evidence\n\n"
   "Frozen aggregate aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78 contains1295 functions and17077 blocks. Original source job1a266b1a8de-10ced-a831 succeeded, preserving complete byte inverses to canonical1233, logsoftmax1257 and retained1271. All1224 common complete functions remain identical; the composition keeps the explicitly recorded5 mathematical and4 graph/dispatch replacements,24 mathematical helpers and38 targeted/Neg helpers. The complete aggregate, changed/added whole bodies, before bodies, three original aggregate files, full inverses and unchanged owners/build/partition support are recoverable. The full source directory is archived.\n\n"
   "Original compiler job1a266c1ceeb-10ced-a8fe succeeded for every26 partition produced by the unchanged partition algorithm. Every unit retained its120-second limit and the original3600-second outer budget. All26 complete source units, x86-64 relocatable objects, complete stdout objects, stderr files, process records, manifests, compiler snapshot and source-generation/compiler inputs are archived and restored with full byte and physical-mode checks. Full controller inverses recover the prior retained1271 and single-owner1251 harnesses; the original compilation loop and ELF/size assertions remain identical. Raw H terminal and complete stdout/stderr objects are retained.\n\n"
   "This package is source/composition and compiler evidence only. It does not include or claim a link, cold build, runtime, whole800 source seal or numerical qualification for1295. The distinct original250/1000 model job1a266c1d396-10ced-a8ff is excluded: its directory and evolving records were not enumerated. Frozen preparation/model controller inputs are included only as source and do not transfer parent model/native results. Historical transitive ancestor proof packages are not claimed closed offline; the three exact parent aggregates and every input actually consumed by these source/compiler operations are complete here.\n\n"
   "Use the accompanying restore.py with archive-index.json and a new output directory to restore every declared original. The archive catalog maps complete original paths, byte lengths, SHA256 and physical modes. Git modes normalize executable bits independently. Binary upload status is supplied only by subsequent actual Git receipts. This packager executes no compiler, linker, interpreter model, Torch reference or native runtime. Root alone updates Git trees, commits and refs.\n")
  write(dp/"README.md",notes.encode());write(ep/"README.md",notes.encode());write(ep/"RESULTS.md",notes.encode())
  manifest=[];entries=[]
  for p in sorted((P/"payload").rglob("*"),key=lambda p:p.relative_to(P/"payload").as_posix()):
   if not p.is_file():continue
   data,mode=stable(p);name=p.relative_to(P/"payload").as_posix();gitmode="100755"if mode&0o111 else"100644"
   row=dict(path=name,bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),mode=gitmode,physical_mode=mode,physical_path=str(p));manifest.append(row);ent=dict(path=name,mode=gitmode,type="blob")
   if "/archive/"in name:ent["sha"]=row["git_blob_sha1"]
   else:ent["content"]=data.decode("utf-8")
   entries.append(ent)
  dump(P/"manifest.json",dict(schema="heptatorch.complete-publication-files.v1",files=manifest,scope=scope,root_owns_commit_and_ref=True,binary_blobs_uploaded=False));dump(P/"tree-entries.json",entries)
  summary=dict(status="PASS_PREPARED_INTEGRATED1295_COMPLETE_SOURCE_AND26_COMPILER_PACKAGE_ONLY",source_sha256=SOURCE,functions=1295,compiler_units=26,payload_files=len(manifest),payload_bytes=sum(r["bytes"]for r in manifest),original_files=len(files),original_bytes=sum(r["bytes"]for r in files),cas_objects=len(objects),cas_bytes=sum(r["bytes"]for r in objects.values()),archive_bytes=len(raw),archive_sha256=sha(raw),parts=parts,manifest_sha256=sha((P/"manifest.json").read_bytes()),tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),actual_physical_roundtrip=True,all_source_and_compiler_inputs_included=True,all26_objects_included=True,model_directory_excluded=True,numerical_qualification=False,binary_blobs_uploaded=False,git_mutated=False)
  dump(P/"report.json",summary);transport=P/"zlib-transport-v1";transport.mkdir();rows=[]
  for label,name in(("integrated1295-tree","tree-entries.json"),("integrated1295-manifest","manifest.json"),("integrated1295-report","report.json")):
   data=stable(P/name)[0];compressed=zlib.compress(data,9);folder=transport/label;folder.mkdir();write(folder/"complete-original.zlib",compressed);chunks=[]
   for i,off in enumerate(range(0,len(compressed),45000)):
    piece=compressed[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded);chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   row=dict(label=label,original_path=str(P/name),original_bytes=len(data),original_sha256=sha(data),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),chunks=chunks);dump(folder/"index.json",row);rows.append(row)
  dump(transport/"report.json",dict(status="PASS_COMPLETE_TEXT_TRANSPORT_PREPARATION_ONLY",files=rows));binary=P/"binary-transport-v1";binary.mkdir()
  for ordinal,part in enumerate(parts):
   data=stable(ep/part["path"],part["sha256"])[0];folder=binary/("part-%04d"%ordinal);folder.mkdir();chunks=[]
   for i,off in enumerate(range(0,len(data),45000)):
    piece=data[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded);chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   dump(folder/"index.json",dict(original_path=str(ep/part["path"]),bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),chunks=chunks,encoding="base64",chunk_raw_bytes=45000))
  print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  if not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_READ_ONLY_INTEGRATED1295_SOURCE_COMPILER_PACKAGE",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False))
  raise
if __name__=="__main__":main()
