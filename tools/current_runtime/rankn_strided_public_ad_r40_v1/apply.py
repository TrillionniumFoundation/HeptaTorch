"""Exact q6 -> rank-N strided public AD source/frontend transform; no compilation."""
import argparse,base64,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
if not __debug__:raise SystemExit("optimized execution is not admitted")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
FILES={"apply.py","CONTRACT.json","functions.json","manifest-before.json","manifest-after.json","frontend-literals.json","frontend-before-index.json","frontend-after-index.json","unit-layout.json.gz.b64"}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def read(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink not admitted")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link ordinary input");raw=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)for k in P)and len(raw)==z.st_size,"input changed while read")
 return raw,{"bytes":len(raw),"sha256":sha(raw),"physical":{k:str(getattr(z,k))for k in P}}
def write(p,b):
 p=Path(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);raw,pin=read(p);need(raw==b,"full writeback");return pin
def main(argv=None):
 os.umask(0o077);need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
 parser=argparse.ArgumentParser();parser.add_argument("--basis",required=True,type=Path);parser.add_argument("--output",required=True,type=Path);parser.add_argument("--reverse",action="store_true");parser.add_argument("--frontend",action="store_true")
 a=parser.parse_args(argv);need(a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists(),"new absolute output")
 need(not any(p.is_symlink()for p in(a.basis,*a.basis.parents,a.output.parent,*a.output.parent.parents)),"nonlinked roots")
 need(a.basis!=a.output and a.basis not in a.output.parents and a.output not in a.basis.parents,"disjoint basis and output roots")
 root=Path(__file__).resolve().parent;watch={};out={}
 def checked(path,pin):
  raw,actual=read(path);need(len(raw)==pin["bytes"]and sha(raw)==pin["sha256"],"exact pin "+str(path));watch[str(path)]=(raw,actual);return raw
 index_raw,index_pin=read(root/"INPUTS.json");watch[str(root/"INPUTS.json")]=(index_raw,index_pin);index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.rankn-strided-public-ad.package-inputs.r40.v1"and set(index["files"])==FILES,"complete fixed package membership")
 package={name:checked(root/name,pin)for name,pin in index["files"].items()}
 contract=json.loads(package["CONTRACT.json"]);need(contract["schema"]=="heptatorch.rankn-strided-public-ad.exact-transform.r40.v1","contract schema")
 src,dst=("after","before")if a.reverse else("before","after")
 a.output.mkdir(mode=0o700,parents=True,exist_ok=False)
 if a.frontend:
  pins={side:json.loads(package["frontend-"+side+"-index.json"])for side in("before","after")}
  need(len(pins[src])==len(pins[dst])==13 and set(pins[src])==set(pins[dst]),"thirteen frontend modules")
  edits=json.loads(package["frontend-literals.json"]);need(len(edits)==1,"one literal edit")
  for name,pin in pins[src].items():
   need(Path(name).name==name and name.endswith(".py"),"module name")
   old=checked(a.basis/name,pin);new=old
   for edit in(reversed(edits)if a.reverse else edits):
    if edit["file"]!=name:continue
    before,after=(edit["after"],edit["before"])if a.reverse else(edit["before"],edit["after"])
    old_literal,new_literal=before.encode("ascii"),after.encode("ascii")
    need(new.count(old_literal)==1,"unique frontend literal");new=new.replace(old_literal,new_literal)
   need(len(new)==pins[dst][name]["bytes"]and sha(new)==pins[dst][name]["sha256"],"complete target module")
   compile(new,name,"exec",dont_inherit=True);out[str(a.output/name)]=write(a.output/name,new)
  detail={"mode":"frontend","modules":13,"literal_edits":1,"exact_target_pins":True}
 else:
  tools={rel:checked(a.basis/rel,pin)for rel,pin in contract["tools"].items()}
  spec=importlib.util.spec_from_file_location("rankn_strided_public_ad_fixed_builder",a.basis/"tools/current_runtime/build.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
  need(B.LIMITS==contract["limits"],"fourteen unchanged capacity limits")
  manifests={side:json.loads(package["manifest-"+side+".json"])for side in("before","after")}
  base=a.basis/"tools/current_runtime/source"
  mraw=checked(base/"manifest.json",contract[src]["manifest"]);need(mraw==package["manifest-"+src+".json"],"whole parent manifest")
  runtime=checked(base/"runtime.hepta",contract[src]["runtime"]);parsed=B.parse_source(runtime)
  functions=json.loads(package["functions.json"]);need(len(functions)==5,"five whole function edits")
  transformed=runtime;changed=set()
  for name,entry in functions.items():
   old,new=entry[src]["text"].encode("ascii"),entry[dst]["text"].encode("ascii")
   for side,body in((src,old),(dst,new)):need(len(body)==entry[side]["bytes"]and sha(body)==entry[side]["sha256"],"whole function pin")
   need(parsed["definitions"].get(name)==old and transformed.count(old)==1,"unique parent whole function")
   transformed=transformed.replace(old,new);changed.add(name)
  target=B.parse_source(transformed)
  need(len(transformed)==contract[dst]["runtime"]["bytes"]and sha(transformed)==contract[dst]["runtime"]["sha256"],"whole target aggregate")
  need(parsed["functions"]==target["functions"]==3941,"whole function census unchanged")
  need(all(body==target["definitions"][name]for name,body in parsed["definitions"].items()if name not in changed),"3936 unchanged bodies")
  inverse=transformed
  for name,entry in reversed(list(functions.items())):
   old,new=entry[src]["text"].encode("ascii"),entry[dst]["text"].encode("ascii")
   need(inverse.count(new)==1,"inverse body unique");inverse=inverse.replace(new,old)
  need(inverse==runtime,"complete aggregate inverse")
  layouts=json.loads(gzip.decompress(base64.b64decode(package["unit-layout.json.gz.b64"],validate=False)))
  need(set(layouts)=={"before","after"},"two exact layouts")
  unit_data={};owners={src:{},dst:{}};source_units={u["name"]:u for u in manifests[src]["units"]};target_units={u["name"]:u for u in manifests[dst]["units"]}
  need(set(source_units)==set(target_units)==set(layouts[src])==set(layouts[dst]) and len(source_units)==41,"forty-one exact units")
  for name,unit in source_units.items():
   rel=unit["path"];need(rel.startswith("units/")and Path(rel).parts==("units",Path(rel).name),"unit path")
   raw,pin=read(base/rel);need(sha(raw)==unit["sha256"],"complete source unit");watch[str(base/rel)]=(raw,pin);u=B.parse_source(raw,unit=True)
   target_unit=target_units[name];need(target_unit["path"]==rel,"stable unit paths")
   if name in B.SUPPORT:
    need(layouts[src][name]==layouts[dst][name]=={"support":True},"support identity")
    need(unit["sha256"]==target_unit["sha256"],"support bytes unchanged")
    new=raw
   else:
    ls,ld=layouts[src][name],layouts[dst][name]
    need(set(ls)==set(ld)=={"prefix","definitions"},"core layout schema")
    need(ls["definitions"]==list(u["definitions"]),"source whole-function order")
    need(raw==ls["prefix"].encode("ascii")+b"".join(parsed["definitions"][fn] for fn in ls["definitions"]),"source full reconstruction")
    new=ld["prefix"].encode("ascii")+b"".join(target["definitions"][fn] for fn in ld["definitions"])
   v=B.parse_source(new,unit=True);need(sha(new)==target_unit["sha256"],"complete target unit")
   for side,body in ((src,u),(dst,v)):
    for fn in body["exports"]:
     if fn in parsed["definitions"]:
      need(fn not in owners[side],"unique core owner");owners[side][fn]=name
   unit_data[rel]=new
  need(set(owners[src])==set(owners[dst])==set(parsed["definitions"]),"complete core ownership")
  moves=[{"name":fn,"before":owners["before"][fn],"after":owners["after"][fn],"sha256":sha(parsed["definitions"][fn])} for fn in sorted(parsed["definitions"]) if owners["before"][fn]!=owners["after"][fn]]
  need(moves==contract["whole_function_moves"] and len(moves)==6,"six exact whole-function moves")
  def bind_parent(path,expected):
   raw,pin=read(path);need(sha(raw)==expected,"parent source pin");watch[str(path)]=(raw,pin);return raw
  _,old_units,old_check=B.check_sources(manifests[src],base,bind_parent)
  need(old_check==contract[src]["source_check"],"exact complete parent source check")
  for rel,raw in tools.items():out[str(a.output/rel)]=write(a.output/rel,raw)
  output_base=a.output/"tools/current_runtime/source"
  for rel,raw in unit_data.items():out[str(output_base/rel)]=write(output_base/rel,raw)
  out[str(output_base/"runtime.hepta")]=write(output_base/"runtime.hepta",transformed)
  out[str(output_base/"manifest.json")]=write(output_base/"manifest.json",package["manifest-"+dst+".json"])
  def bind_target(path,expected):
   raw,pin=read(path);need(sha(raw)==expected,"target source pin");need(out[str(path)]==pin,"target physical identity");return raw
  _,units,check=B.check_sources(manifests[dst],output_base,bind_target);need(check==contract[dst]["source_check"],"exact complete target source check")
  counts=[]
  for family in(old_units,units):
   counts.append(sum(sum(target.decode("ascii")in unit["imports"]for body in unit["definitions"].values()for target in B.CALL.findall(body))for entry,raw,unit in family))
  need(counts==[contract[src]["external_calls"],contract[dst]["external_calls"]],"complete external call-site census")
  detail={"mode":"native-source-only","functions":3941,"changed_functions":5,"unchanged_functions":3936,"units":41,"external_calls_before_after":counts,"whole_aggregate_inverse":True,"interfaces_match_exact_layout":True,"whole_function_moves":moves,"owners":{side:{fn:owners[side][fn]for fn in changed}for side in(src,dst)},"source_check":check}
 for path,(raw,pin)in watch.items():
  now,current=read(path);need(now==raw and current==pin,"all input bytes and nine fields unchanged")
 for path,pin in out.items():need(read(path)[1]==pin,"all output bytes and nine fields unchanged")
 report={"schema":"heptatorch.rankn-strided-public-ad.apply.r40.v1","status":"PASS","direction":src+"->"+dst,"detail":detail,"inputs":{p:q for p,(_,q)in watch.items()},"outputs":out,"native_executions":0,"torch_executions":0,"all_input_and_output_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}
 result=write(a.output/"apply-report.json",js(report));print(json.dumps({"status":"PASS","report":result,"detail":detail},sort_keys=True));return report
if __name__=="__main__":main()
