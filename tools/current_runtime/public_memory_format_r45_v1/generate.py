#!/usr/bin/env python3
"""Freeze the exact donor memory-format closure on the complete lazy-metadata public14 client."""
import argparse,ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
APPLY_SOURCE = "#!/usr/bin/env python3\n\"\"\"Apply or reverse the exact public memory-format closure on a complete 14-module client.\"\"\"\nimport argparse\nimport ast\nimport hashlib\nimport json\nimport os\nfrom pathlib import Path\nimport stat\nimport sys\n\nHERE = Path(__file__).absolute().parent\n\ndef need(value, message):\n    if not value:\n        raise ValueError(message)\n\ndef pin(raw):\n    return {\"bytes\": len(raw), \"sha256\": hashlib.sha256(raw).hexdigest()}\n\ndef no_links(path):\n    for part in (path, *path.parents):\n        need(not part.is_symlink(), \"symlink input or output path\")\n\ndef physical(path):\n    st = path.stat()\n    return {key: str(getattr(st, key)) for key in\n            (\"st_dev\", \"st_ino\", \"st_mode\", \"st_nlink\", \"st_uid\", \"st_gid\",\n             \"st_size\", \"st_mtime_ns\", \"st_ctime_ns\")}\n\ndef main():\n    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\n         and not sys.flags.optimize, \"use -I -S -B without -O\")\n    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)\n    parser.add_argument(\"--basis\", type=Path, required=True,\n                        help=\"Complete fourteen-module heptatorch directory\")\n    parser.add_argument(\"--output\", type=Path, required=True,\n                        help=\"Absent parent directory; creates heptatorch and proof\")\n    parser.add_argument(\"--reverse\", action=\"store_true\")\n    a = parser.parse_args()\n    need(a.basis.is_absolute() and a.output.is_absolute(), \"absolute paths\")\n    basis, output = a.basis, a.output\n    for path in (HERE, basis, output):\n        no_links(path)\n    need(basis.is_dir() and output.parent.is_dir() and not output.exists(),\n         \"existing basis, existing output parent and absent output\")\n    package = json.loads((HERE / \"INPUTS.json\").read_bytes())\n    accepted = {}\n    def read(path, expected):\n        no_links(path)\n        before = physical(path)\n        need(int(before[\"st_nlink\"]) == 1 and stat.S_ISREG(int(before[\"st_mode\"])),\n             \"ordinary unlinked file\")\n        raw = path.read_bytes()\n        need(before == physical(path) and pin(raw) == expected, str(path))\n        accepted[str(path)] = {**pin(raw), \"physical\": before}\n        return raw\n    blobs = {name: read(HERE / name, expected) for name, expected in package[\"files\"].items()}\n    before_index = json.loads(blobs[\"before-index.json\"])\n    after_index = json.loads(blobs[\"after-index.json\"])\n    need(len(before_index) == len(after_index) == 14 and set(before_index) == set(after_index),\n         \"same complete fourteen-module membership\")\n    source_index, target_index = ((after_index, before_index) if a.reverse\n                                  else (before_index, after_index))\n    need({path.name for path in basis.iterdir()} == set(source_index),\n         \"exact input module membership\")\n    original = {name: read(basis / name, expected) for name, expected in source_index.items()}\n    target = {}\n    for name, raw in original.items():\n        if name in package[\"changed_modules\"]:\n            old = blobs[\"before/\" + name]\n            new = blobs[\"after/\" + name]\n            need(raw == (new if a.reverse else old), \"whole source module binding\")\n            target[name] = old if a.reverse else new\n        else:\n            target[name] = raw\n        need(pin(target[name]) == target_index[name], \"whole target module binding\")\n        ast.parse(target[name], filename=name)\n    transform = json.loads(blobs[\"TRANSFORM.json\"])\n    for name in package[\"changed_modules\"]:\n        raw = blobs[\"before/\" + name]\n        for edit in transform[\"edits\"][name]:\n            old, new = edit[\"before\"].encode(), edit[\"after\"].encode()\n            if edit[\"operation\"] == \"append\":\n                need(edit[\"byte_offset\"] == len(raw) and old == b\"\", \"exact append position\")\n                raw += new\n            else:\n                need(raw.count(old) == 1, \"unique literal transform\")\n                raw = raw.replace(old, new, 1)\n        need(raw == blobs[\"after/\" + name], \"complete forward module inverse\")\n        for edit in reversed(transform[\"edits\"][name]):\n            old, new = edit[\"before\"].encode(), edit[\"after\"].encode()\n            if edit[\"operation\"] == \"append\":\n                need(raw.endswith(new) and len(raw) - len(new) == edit[\"byte_offset\"],\n                     \"exact inverse append position\")\n                raw = raw[:-len(new)]\n            else:\n                need(raw.count(new) == 1, \"unique literal inverse\")\n                raw = raw.replace(new, old, 1)\n        need(raw == blobs[\"before/\" + name], \"complete reverse module inverse\")\n    output.mkdir(mode=0o700)\n    client = output / \"heptatorch\"\n    client.mkdir(mode=0o700)\n    for name, raw in target.items():\n        path = client / name\n        with path.open(\"xb\") as stream:\n            stream.write(raw)\n            stream.flush()\n            os.fsync(stream.fileno())\n        path.chmod(stat.S_IMODE((basis / name).stat().st_mode))\n        need(path.read_bytes() == raw, \"written whole module readback\")\n    def save(path, raw):\n        with path.open(\"xb\") as stream:\n            stream.write(raw)\n            stream.flush()\n            os.fsync(stream.fileno())\n    index_raw = blobs[\"before-index.json\" if a.reverse else \"after-index.json\"]\n    save(output / \"client-index.json\", index_raw)\n    for name, state in accepted.items():\n        path = Path(name)\n        need(physical(path) == state[\"physical\"]\n             and pin(path.read_bytes()) == {key: state[key] for key in (\"bytes\", \"sha256\")},\n             \"input bytes or nine physical fields changed\")\n    result = {\"status\": \"PASS_EXACT_CLIENT_REVERSE\" if a.reverse else \"PASS_EXACT_CLIENT_FORWARD\",\n              \"direction\": \"reverse\" if a.reverse else \"forward\",\n              \"modules\": target_index, \"module_count\": 14,\n              \"client_index\": pin(index_raw), \"changed_modules\": package[\"changed_modules\"],\n              \"all_other_module_bytes_unchanged\": True, \"all_inputs_unchanged\": True,\n              \"whole_module_forward_and_reverse_verified\": True, \"inputs\": accepted}\n    save(output / \"report.json\", (json.dumps(result, sort_keys=True, indent=2) + \"\\n\").encode())\n    print(json.dumps({\"status\": result[\"status\"], \"output\": str(output),\n                      \"client_index\": result[\"client_index\"], \"modules\": 14}, sort_keys=True),\n          flush=True)\n\nif __name__ == \"__main__\":\n    main()\n"
BEFORE_INDEX={"bytes":1786,"sha256":"8baa30a54f1986b8e2365959e3dd6af9eb4329151acdfe9001acc7de6dda29ba"}
DONOR_INDEX={"bytes":1649,"sha256":"749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def physical(p):
 s=p.stat();return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return pin(b)
def top(b,name):
 found=[n for n in ast.parse(b).body if getattr(n,"name",None)==name];need(len(found)==1,"one "+name);return found[0]
def method(b,cls,name):
 found=[n for n in top(b,cls).body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(found)==1,"one "+cls+"."+name);return found[0]
def span(b,n):
 first=min([n.lineno]+[d.lineno for d in getattr(n,"decorator_list",[])]);return b"".join(b.splitlines(keepends=True)[first-1:n.end_lineno])
def functions(b):
 out={}
 for n in ast.parse(b).body:
  if isinstance(n,ast.FunctionDef):out[n.name]=span(b,n)
  elif isinstance(n,ast.ClassDef):
   for d in n.body:
    if isinstance(d,ast.FunctionDef):out[n.name+"."+d.name]=span(b,d)
 return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"-I -S -B")
 a=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in("basis","donor","package","output","reverse_output"):a.add_argument("--"+n.replace("_","-"),type=Path,required=True)
 q=a.parse_args()
 for p in vars(q).values():
  need(p.is_absolute(),"absolute paths")
  for x in(p,*p.parents):need(not x.is_symlink(),"no symlinks")
 need(q.basis.is_dir()and q.donor.is_dir(),"existing clients")
 need(all(not p.exists()and p.parent.is_dir()for p in(q.package,q.output,q.reverse_output)),"fresh outputs")
 accepted={}
 def read(p):
  s=physical(p);need(int(s["st_nlink"])==1,"single-link source");b=p.read_bytes();need(s==physical(p),"stable source")
  accepted[str(p)]={**pin(b),"physical":s};return b
 basis={p.name:read(p)for p in sorted(q.basis.iterdir())if p.is_file()}
 donor={p.name:read(p)for p in sorted(q.donor.iterdir())if p.is_file()}
 need(set(basis)=={p.name for p in q.basis.iterdir()}and len(basis)==14,"exact14 membership")
 need(set(donor)=={p.name for p in q.donor.iterdir()}and len(donor)==13,"exact13 donor")
 bi={n:pin(b)for n,b in basis.items()};di={n:pin(b)for n,b in donor.items()}
 need(pin(enc(bi))==BEFORE_INDEX and pin(enc(di))==DONOR_INDEX,"whole fixed client indices")
 cur=dict(basis);edits={}
 def replace(name,old,new,why,declarations):
  need(cur[name].count(old)==1,"unique source hunk");cur[name]=cur[name].replace(old,new,1)
  edits.setdefault(name,[]).append({"operation":"replace","before":old.decode(),"after":new.decode(),"description":why,"donor_declarations":declarations})
 dt=donor["_tensor.py"];bt=basis["_tensor.py"];lines=dt.splitlines(keepends=True)
 need(b"from enum import Enum\n"in bt,"existing Enum import")
 mf=top(dt,"memory_format");ma=top(dt,"_memory_format_args")
 need(len([n for n in ast.parse(dt).body if mf.lineno<=n.lineno<=ma.end_lineno])==6,"complete enum, four aliases and parser")
 global_block=b"".join(lines[mf.lineno-1:ma.end_lineno])
 need(b"class memory_format("not in bt and b"def _memory_format_args("not in bt,"new exact globals")
 anchor=b"class DType(Enum):\n"
 replace("_tensor.py",anchor,global_block+b"\n\n"+anchor,"exact donor symbolic formats and argument parser",["memory_format","contiguous_format","preserve_format","channels_last","channels_last_3d","_memory_format_args"])
 names=["_memory_format_metadata","_is_contiguous_native","_memory_format_copy","is_contiguous","contiguous","clone"]
 nodes=[method(dt,"Tensor",n)for n in names]
 need([n.name for n in top(dt,"Tensor").body if isinstance(n,ast.FunctionDef)and nodes[0].lineno<=n.lineno<=nodes[-1].lineno]==names,"exact six-method closure")
 methods=b"".join(lines[nodes[0].lineno-1:nodes[-1].end_lineno])
 replace("_tensor.py",span(bt,method(bt,"Tensor","clone")),methods,"five added exact layout methods and exact clone",["Tensor."+n for n in names])
 fo="_functional_ops.py";replace(fo,span(basis[fo],top(basis[fo],"clone")),span(donor[fo],top(donor[fo],"clone")),"exact donor public clone forwarding",["clone"])
 tree=ast.parse(donor["__init__.py"]);il=donor["__init__.py"].splitlines(keepends=True)
 pairs=[(i,n)for i,n in enumerate(tree.body)if isinstance(n,ast.ImportFrom)and n.module=="_tensor"and any(x.name=="memory_format"for x in n.names)]
 need(len(pairs)==1,"one public export block");i,n=pairs[0];last=tree.body[i+1]
 need(isinstance(last,ast.AugAssign)and isinstance(last.target,ast.Name)and last.target.id=="__all__","exact public export")
 exports=ast.literal_eval(last.value);need(exports==["memory_format","contiguous_format","preserve_format","channels_last","channels_last_3d"],"all five exports")
 append=b"\n"+b"".join(il[n.lineno-1:last.end_lineno])
 edits["__init__.py"]=[{"operation":"append","byte_offset":len(cur["__init__.py"]),"before":"","after":append.decode(),"description":"exact public exports preserving every existing export","donor_declarations":exports}]
 cur["__init__.py"]+=append

 changed=sorted(n for n in cur if cur[n]!=basis[n]);need(changed==["__init__.py","_functional_ops.py","_tensor.py"],"only three closure modules")
 inventory={}
 for name,b in cur.items():
  ast.parse(b,filename=name);oldf,newf=functions(basis[name]),functions(b)
  allowed={"Tensor.clone"}if name=="_tensor.py"else({"clone"}if name=="_functional_ops.py"else set())
  need(set(oldf)<=set(newf),"all existing methods retained")
  actual={fn for fn in oldf if oldf[fn]!=newf[fn]};need(actual==allowed,"only two declared clone methods changed")
  inventory[name]={"before":{n:pin(v)for n,v in oldf.items()},"after":{n:pin(v)for n,v in newf.items()},"changed_existing":sorted(actual),"added":sorted(set(newf)-set(oldf))}
 need(len(set(cur)-set(changed))==11,"eleven unchanged modules")
 for name in changed:
  inverse=cur[name]
  for e in reversed(edits[name]):
   old,new=e["before"].encode(),e["after"].encode()
   if e["operation"]=="append":need(inverse.endswith(new)and len(inverse)-len(new)==e["byte_offset"],"exact append inverse");inverse=inverse[:-len(new)]
   else:need(inverse.count(new)==1,"unique literal inverse");inverse=inverse.replace(new,old,1)
  need(inverse==basis[name],"whole module inverse")
 q.package.mkdir(mode=0o700);files={}
 for name in changed:
  for label,values in[("before",basis),("after",cur),("donor",donor)]:files[label+"/"+name]=put(q.package/label/name,values[name])
 ai={n:pin(b)for n,b in cur.items()}
 for name,b in[("before-index.json",enc(bi)),("after-index.json",enc(ai)),("donor-index.json",enc(di)),("apply.py",APPLY_SOURCE.encode()),("generate.py",Path(__file__).read_bytes())]:files[name]=put(q.package/name,b)
 files["TRANSFORM.json"]=put(q.package/"TRANSFORM.json",{"schema":"heptatorch.public-memory-format.exact-closure.r45.v1","status":"PASS_SOURCE_ONLY","edits":edits,"changed_modules":changed,"whole_module_inverse":True,"native_image_modified":False,"no_python_numeric_or_layout_implementation":True})
 closure={"schema":"heptatorch.public-memory-format.source-closure.r45.v1","status":"PASS_SOURCE_ONLY","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"donor_index":DONOR_INDEX,"changed_modules":changed,"unchanged_module_count":11,"method_inventory":inventory,"all_existing_methods_except_two_clone_wrappers_byte_unchanged":True,"lazy_metadata_is_leaf_grad_fn_ack_partition_modes_preserved":True,"donor_declared_memory_domain":"Real and bool rank 0..4; default clone retains exact donor opcode18 fallback outside that memory-copy domain.","native_routes":{"is_contiguous":144,"contiguous_copy":145,"clone_memory_format":143,"default_clone_fallback":18},"inputs":accepted}
 files["SOURCE_CLOSURE.json"]=put(q.package/"SOURCE_CLOSURE.json",closure)
 put(q.package/"INPUTS.json",{"schema":"heptatorch.public-memory-format.exact-transform-inputs.r45.v1","changed_modules":changed,"files":files})
 commands=[]
 for direction,source,out in[("forward",q.basis,q.output),("reverse",q.output/"heptatorch",q.reverse_output)]:
  argv=[sys.executable,"-I","-S","-B",str(q.package/"apply.py"),"--basis",str(source),"--output",str(out)]
  if direction=="reverse":argv.append("--reverse")
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  put(q.package/(direction+".request.json"),{"argv":argv,"stdin_bytes":0});put(q.package/(direction+".stdout"),p.stdout);put(q.package/(direction+".stderr"),p.stderr)
  commands.append({"direction":direction,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)})
  need(p.returncode==0,"actual "+direction+" applier")
 for name,b in basis.items():
  p=q.reverse_output/"heptatorch"/name;need(p.read_bytes()==b,"actual fourteen-module roundtrip")
  need(stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE((q.basis/name).stat().st_mode),"original source file mode")
 for name,e in accepted.items():
  p=Path(name);need(physical(p)==e["physical"]and pin(p.read_bytes())=={k:e[k]for k in("bytes","sha256")},"original source unchanged")
 report={"status":"PASS_COMPLETE_14_MODULE_SOURCE_ROUNDTRIP","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"changed_modules":changed,"full_membership":sorted(cur),"all_existing_methods_except_two_clone_wrappers_byte_unchanged":True,"whole_module_inverse":True,"commands":commands,"all_inputs_unchanged":True,"native_qualification":"NOT_RUN_BY_THIS_SOURCE_PREPARER"}
 rp=put(q.package/"ROUNDTRIP.json",report)
 print(json.dumps({"status":report["status"],"package":str(q.package),"client":str(q.output),"index":report["after_index"],"changed":changed,"apply":pin(APPLY_SOURCE.encode()),"roundtrip":rp},sort_keys=True),flush=True)

if __name__=="__main__":
 main()
