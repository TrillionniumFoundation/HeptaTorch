"""Materialize all110 exact ef9b source/client bytes from the frozen complete parent and edits."""
import concurrent.futures,argparse,ast,copy,hashlib,json,os,re,stat,subprocess,sys,time,traceback,types,zlib
from pathlib import Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(value):
    return {key: value[key] for key in ("bytes", "sha256")}

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    need(type(name) is str, "relative name type")
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and "\\" not in name and path.as_posix() == name, "normalized relative path")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path")

def read(path, expected=None):
    path = Path(path)
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, field) == getattr(after, field) == getattr(current, field)
             for field in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "whole file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(raw)
        target.flush()
        os.fsync(target.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory")
    result = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member")
        if stat.S_ISREG(mode):
            result.add(path.relative_to(root).as_posix())
    return result

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail)

def module(name, body, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(body, str(path), "exec"), result.__dict__)
    return result



PACKAGE={"bytes":20418,"sha256":"f75c910426eeb6eb7ae54420bc1bae1fa20f51aea6cba02407abdf6efcf455f0"}
PARENT={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"}
EXPECTED={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_28.hepta"

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--source-package",required=True,type=Path);ap.add_argument("--inputs",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 source,inputs,out=absolute(a.source_package),absolute(a.inputs),absolute(a.output)
 for p in(source,inputs,out):no_links(p)
 need(source.is_dir()and inputs.is_dir()and not out.exists()and out!=source and out!=inputs
      and source not in out.parents and inputs not in out.parents and out not in source.parents and out not in inputs.parents,"fresh separate output")
 out.mkdir(parents=True);started=time.monotonic();seen={}
 R=dict(schema="r47.exact-ef9b-materialization.v1",status="PREPARING",source_executed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,historical_native_qualification_transferred=False,actual_cold=None,actual_native=None)
 def bind(path,e=None):
  b=read(path,e);key=str(path);need(key not in seen or seen[key]==pin(b),"stable declared input");seen[key]=pin(b);return b
 try:
  manifest=parse(bind(source/"PACKAGE_MANIFEST.json",PACKAGE))
  need(members(source)==set(manifest["files"])|{"PACKAGE_MANIFEST.json"},"complete frozen125 package")
  raw={n:bind(source/relative(n),e)for n,e in manifest["files"].items()}
  parent_raw=raw["controls/PARENT_SOURCE_INDEX.json"];expected_raw=raw["actual-source/STATIC_SOURCE_INDEX.json"]
  need(pin(parent_raw)==PARENT and pin(expected_raw)==EXPECTED,"exact original source indexes")
  I=parse(parent_raw);J=parse(expected_raw);cm=parse(raw["controls/CONTROL_MANIFEST.json"])
  control_names=set(cm["files"])|{"CONTROL_MANIFEST.json"}
  need(members(inputs/"controls")==control_names and len(control_names)==80,"all80 original materialized controls")
  for n in control_names:need(bind(inputs/"controls"/relative(n))==raw["controls/"+n],"whole relocated control")
  U=module("_exact_ef9b_common",raw["controls/COMMON_SOURCE.original.py"],inputs/"controls/COMMON_SOURCE.original.py")
  H=module("HIA_APPLY",raw["controls/component/HIA_APPLY.py"],inputs/"controls/component/HIA_APPLY.py")
  Post=module("_exact_ef9b_post",raw["controls/POST28_APPLY.py"],inputs/"controls/POST28_APPLY.py")
  Diag=module("APPLY",raw["controls/component/APPLY.py"],inputs/"controls/component/APPLY.py")
  HS=parse(raw["controls/component/HIA_PATCH_SPEC.json"]);PS=parse(raw["controls/POST28_SPEC.json"]);DS=parse(raw["controls/component/PATCH_SPEC.json"]);GS=parse(raw["controls/GRAPH_SPEC.json"])
  before={}
  for group,directory,count in GROUPS:
   root=inputs/"parent110"/directory
   need(len(I[group])==len(J[group])==count and set(I[group])==set(J[group])==members(root),"all110 original parent members")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  after={g:dict(v)for g,v in before.items()}
  old,new=H.function_pair(HS)
  for n,profile in((RP,"repaired0ebe"),(OWNER,"owner")):
   after["source82"][n]=H.apply(before["source82"][n],profile,HS)
   need(after["source82"][n].count(new)==1 and after["source82"][n].replace(new,old,1)==before["source82"][n],"whole HIA inverse")
  original_manifest=parse(before["source82"][MP]);m=copy.deepcopy(original_manifest)
  need(U.enc(original_manifest)==before["source82"][MP]and "expected_native_sha256"not in m,"original source-only manifest")
  m["name"]="current96_integral_leaf_diagnostics_graph_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:J[k]for k in("functions","blocks","instructions")})
  changed=[]
  for row in m["units"]:
   if "tools/current_runtime/source/"+row["path"]==OWNER:
    need("expected_object_sha256"not in row,"no reused owner object");row["sha256"]=pin(after["source82"][OWNER])["sha256"];changed.append(row["name"])
  need(changed==["scan3920v1_28"],"one original owner")
  after["source82"][MP]=U.enc(m)
  restored=copy.deepcopy(m);restored["name"]=original_manifest["name"];restored["runtime"]=copy.deepcopy(original_manifest["runtime"])
  for current,previous in zip(restored["units"],original_manifest["units"]):
   if "tools/current_runtime/source/"+current["path"]==OWNER:current["sha256"]=previous["sha256"]
  need(U.enc(restored)==before["source82"][MP],"whole original manifest inverse")
  gb=GS["whole_before_utf8"].encode();ga=GS["whole_after_utf8"].encode()
  need(pin(gb)==GS["before"]and pin(ga)==GS["after"],"fixed entire graph request pair")
  def replace_once(b,a,z):
   need(b.count(a)==1,"unique complete edit");result=b.replace(a,z,1)
   need(result.count(z)==1 and result.replace(z,a,1)==b,"complete edit inverse");return result
  for group,directory,count in GROUPS:
   if group=="source82":continue
   name="heptatorch/_tensor.py";original=before[group][name]
   middle=Post.apply(original,group,PS)
   need(middle==raw["controls/component/original/"+group+"/_tensor.py"],"whole post28 intermediate")
   diagnostic=Diag.apply(middle,group,DS)
   need(diagnostic==raw["controls/component/candidate/"+group+"/_tensor.py"],"whole diagnostic intermediate")
   after[group][name]=replace_once(diagnostic,gb,ga)
   ast.parse(after[group][name],filename=group+"/"+name)
  need(I["limits"]==J["limits"]and len(J["limits"])==14 and J["unit_count"]==64,"original64 and14")
  jobs=[];changes=[]
  for group,directory,count in GROUPS:
   for n,b in after[group].items():
    need(pin(b)==ident(J[group][n]),"every full output byte equals ef9b: "+group+"/"+n)
    if b!=before[group][n]:changes.append(group+"/"+n)
    jobs.append((group,n,out/"candidate"/directory/relative(n),b))
  need(sorted(changes)==sorted(["source82/"+RP,"source82/"+MP,"source82/"+OWNER,
       "client14/heptatorch/_tensor.py","canonical_client14/heptatorch/_tensor.py"]),"exact five changed files")
  def write_one(job):
   group,n,path,b=job;return group,n,put(path,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(write_one,job)for job in jobs];written=[f.result()for f in futures]
  need(len(written)==110,"all110 created outputs")
  physical={g:{}for g,_,_ in GROUPS}
  for g,n,e in written:physical[g][n]=e
  for group,directory,count in GROUPS:
   need(members(out/"candidate"/directory)==set(J[group]),"exact final membership")
   for n,e in physical[group].items():read(Path(e["path"]),J[group][n])
  for path,e in seen.items():read(Path(path),e)
  original=put(out/"STATIC_SOURCE_INDEX.original.json",expected_raw)
  original_report=put(out/"SOURCE_REPORT.original.json",raw["actual-source/REPORT.json"])
  original_handoff=put(out/"SOURCE_HANDOFF.original.json",raw["actual-source/HANDOFF.json"])
  mapping=put(out/"MATERIALIZED_FILES.json",dict(schema="r47.exact-ef9b-materialized-file-map.v1",
       source_executed=False,native_executed=False,original_source_index=original,files=physical))
  R.update(status="PASS_EXACT_EF9B_BYTES_MATERIALIZATION_ONLY",original_source_index=original,original_source_report=original_report,
       original_source_handoff=original_handoff,materialized_files=mapping,assembly=str(out/"candidate"),
       total_files=110,changed_from_0ebe=changes,all110_output_bytes_equal_original_ef9b=True,
       all_inputs_unchanged=True,input_pins=seen,models_executed=False,only_recorded_exact_source_bytes_materialized=True)
 except BaseException as e:R.update(status="FAIL_EXACT_EF9B_MATERIALIZATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["elapsed_seconds"]=time.monotonic()-started;report=put(out/"REPORT.json",R)
  put(out/"HANDOFF.json",dict(status=R["status"],report=report,assembly=R.get("assembly"),original_source_index=R.get("original_source_index"),
       materialized_files=R.get("materialized_files"),source_executed=False,native_executed=False,actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],report=report,assembly=R.get("assembly"),source_executed=False,native_executed=False),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_EXACT_EF9B_BYTES_MATERIALIZATION_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
