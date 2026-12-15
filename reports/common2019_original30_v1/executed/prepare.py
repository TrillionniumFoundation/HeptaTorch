"""Derive original30 admission for actual common2019 without changing test assertions."""
import ast,hashlib,json,stat,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
original=Path("/data/heptatorch-1b03-original30-original-src-v1")
root=Path("/data/heptatorch-1b03-original30-current2019-src-v1")
assert not root.exists();root.mkdir()
manifest_raw,manifest_pin=read(original/"staging.json");manifest=json.loads(manifest_raw)
assert manifest["status"]=="PASS_ORIGINAL30_IMMUTABLE_SOURCE_RECOVERY_NOT_RUNTIME" and manifest["base_files_unchanged"] and manifest["shared_index_unchanged"]
repo=root/"repository";repo.mkdir();originals=root/"adaptation-originals";originals.mkdir()
files={}
for name,pin in manifest["files"].items():
 b,row=read(original/"repository"/name);assert row=={k:pin[k]for k in("bytes","sha256","mode")}
 p=repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row["mode"]);files[name]=row
extra=json.load(sys.stdin)
assert extra["path"]=="tools/current_runtime/source/manifest.json"
b=extra["content"].encode()
assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==extra["git_blob_sha1"]
p=repo/extra["path"];assert not p.exists();p.write_bytes(b);p.chmod(0o644);files[extra["path"]]=read(p)[1]
dump(root/"historical-manifest-source.json",dict(path=extra["path"],git_commit=extra["git_commit"],git_blob_sha1=extra["git_blob_sha1"],identity=files[extra["path"]],used_only_for_historical_source_imports=True))
edits=[]
def replace_file(name,changes,relation):
 path=repo/name;before,pin=read(path);after=before;history=[]
 for label,old,new,count in changes:
  old=old.encode()if isinstance(old,str)else old;new=new.encode()if isinstance(new,str)else new
  assert old!=new and after.count(old)==count,(name,label,after.count(old),count)
  after=after.replace(old,new,count);history.append(dict(label=label,before_hex=old.hex(),after_hex=new.hex(),count=count))
 inverse=after
 for row in reversed(history):
  old,new=bytes.fromhex(row["before_hex"]),bytes.fromhex(row["after_hex"])
  assert inverse.count(new)==row["count"],(name,row["label"],"ambiguous inverse")
  inverse=inverse.replace(new,old,row["count"])
 assert inverse==before
 op=originals/name;op.parent.mkdir(parents=True,exist_ok=True);op.write_bytes(before);op.chmod(pin["mode"])
 path.write_bytes(after);path.chmod(0o644)
 old_defs=new_defs={}
 if name.endswith(".py"):
  def defs(raw):
   lines=raw.splitlines(keepends=True)
   return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  old_defs,new_defs=defs(before),defs(after);ast.parse(after)
 row=dict(path=name,before=pin,after=read(path)[1],edits=history,whole_original_inverse_exact=True,relation=relation,changed_definitions=sorted(n for n in old_defs.keys()|new_defs.keys()if old_defs.get(n)!=new_defs.get(n)),unchanged_definitions={n:sha(v)for n,v in old_defs.items()if new_defs.get(n)==v})
 edits.append(row);files[name]=row["after"];return after
old_source="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
old_image="083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
source="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
image="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
qpath="tools/current_runtime/qualification.py";qold=read(repo/qpath)[0]
assert sha(qold)=="f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"
current_profile=read(repo/"tests/common2019_sum_f32_v1/profile.py")[0]
qualification=replace_file(qpath,[("actual complete2019 admission replaces only historical800 build admission",qold,current_profile,1)],"All117 actual artifacts and complete current parent/child source inverses; original800 admission archived and never used for runtime acceptance")
sources="tests/current_runtime_asstrided/sources.json"
raw,pin=read(repo/sources);pins=json.loads(raw)
assert sha(raw)=="28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b"
oldrow=('    "'+qpath+'": '+json.dumps(pins["repository_files"][qpath],sort_keys=True,indent=2).replace("\n","\n    ")).encode()
newrow=('    "'+qpath+'": '+json.dumps(files[qpath],sort_keys=True,indent=2).replace("\n","\n    ")).encode()
derived_sources=replace_file(sources,[
("actual source literal",old_source,source,1),("actual image literal",old_image,image,1),
("actual source function census",'"functions": 800','"functions": 2019',1),
("actual build unit census",'"units": 15','"units": 37',1),
("exact stronger admission source pin",oldrow,newrow,1)],
"Only target source/image/function/unit census and exact build-admission dependency identity")
oldpins=json.loads(raw);newpins=json.loads(derived_sources)
oldpins["target"]=newpins["target"];oldpins["repository_files"][qpath]=newpins["repository_files"][qpath]
assert oldpins==newpins
common="tests/current_runtime_asstrided/common.py"
restoration=(
"    actual_raw = inputs.bind(build/'runtime.hepta', SOURCE)\n"
"    current_inverse = module(repository/'tests/common2019_sum_f32_v1/source_binding.py',\n"
"        'original30_complete2019_to800_source_inverse', inputs)\n"
"    raw, current_source_inverse = current_inverse.restore_canonical(actual_raw, inputs.bind)\n"
"    _, actual_functions = current_inverse.functions(actual_raw, 2019)\n"
"    require(sha(raw) == '"+old_source+"',\n"
"        'reconstructed800 is historical source-proof input only, never the executing build')\n")
replace_file(common,[
("actual source literal",old_source,source,1),("actual image literal",old_image,image,1),
("exact derived source manifest","28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b",sha(derived_sources),1),
("actual target census","source_sha256=SOURCE,native_sha256=IMAGE,functions=800,units=15","source_sha256=SOURCE,native_sha256=IMAGE,functions=2019,units=37",1),
("actual admission census","(SOURCE,IMAGE,800,15)","(SOURCE,IMAGE,2019,37)",1),
("explicit complete current-to800 source inverse","    raw = inputs.bind(build/'runtime.hepta', SOURCE)\n",restoration,1),
("historical source-census label","'complete current function denominator changed'","'complete reconstructed800 function denominator changed'",1),
("historical original-domain source identity","view_route['source_sha256'] == SOURCE","view_route['source_sha256'] == '"+old_source+"'",1),
("actual executing observer layout functions","        body = functions[name]\n","        body = actual_functions[name]\n",1),
("actual executing owner tag functions","require(sha(functions[name])==pin and literal in functions[name],","require(sha(actual_functions[name])==pin and literal in actual_functions[name],",1),
("actual proof census and explicit inverse","        functions=800,units=15,original_layout_functions=layout,current_tag_functions=tags,\n","        functions=2019,units=37,original_layout_functions=layout,current_tag_functions=tags,\n        current2019_complete_source_inverse=current_source_inverse,\n        restored800_used_only_for_historical_source_proofs=True,\n        current_original_layout_and_tag_bodies_checked_against_actual2019=True,\n",1),
("historical original-domain proof scope","        public_f64_view_original_domain_route=view_route,\n","        historical800_public_f64_view_original_domain_route=view_route,\n",1)],
"All original reference provenance, full800-to736 ancestral inverses, original numeric/lifecycle denominator and actual unchanged8 layout/tag body checks retained")
qualify="tests/current_runtime_asstrided/qualify.py"
replace_file(qualify,[
("actual source schema","heptatorch.current800.asstrided16.v1","heptatorch.common2019.asstrided16.v1",2),
("actual qualification census","report['functions']==800 and report['units']==15","report['functions']==2019 and report['units']==37",1),
("actual reported census","functions=800,units=15,required_suites","functions=2019,units=37,required_suites",1)],
"All original frame/Owner/archive/EOF readback and exact16-case assertions unchanged")
metadata="tests/current_runtime_metadata10/source.json"
oldraw=read(repo/metadata)[0]
metadata_raw=replace_file(metadata,[
("actual source literal",old_source,source,1),("actual image literal",old_image,image,1)],
"Only actual source/image identity; every reference dependency, original comparison, failure and field pin unchanged")
op,np=json.loads(oldraw),json.loads(metadata_raw);op["source_sha256"]=np["source_sha256"];op["native_sha256"]=np["native_sha256"];assert op==np
replace_file("tests/current_runtime_metadata10/common.py",[
("exact derived metadata identity manifest","e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18",sha(metadata_raw),1)],
"Every original metadata function and all compare, custody, old failure and literal recipes unchanged")
assert len(edits)==6
for row in edits:
 if row["path"]=="tests/current_runtime_asstrided/common.py":assert row["changed_definitions"]==["admit"]
 if row["path"]=="tests/current_runtime_asstrided/qualify.py":assert row["changed_definitions"]==["main","qualify_asstrided16"]
 if row["path"]=="tests/current_runtime_metadata10/common.py":assert row["changed_definitions"]==[]
for name,row in files.items():assert read(repo/name)[1]==row
for name,pin in manifest["files"].items():assert read(original/"repository"/name)[1]=={k:pin[k]for k in("bytes","sha256","mode")}
dump(root/"derivation.json",dict(schema="heptatorch.original30.actual2019.explicit-admission-adaptation.v1",status="PREPARED_NOT_RUN",original_stage=manifest_pin,original_commit=manifest["git_commit"],source_sha256=source,native_sha256=image,edits=edits,complete_inverse_of_all_six_files=True,original_other_files_unchanged=True,native_executed=False,Torch_executed=False,numeric_expectations_modified=False,original_metadata_comparison_modified=False,owner_predicates_modified=False,original_runtime_PASS_transferred=False,source_files=files))
(root/"prepare.py").write_text(sys.argv[1])
print(json.dumps(dict(status="PREPARED_CURRENT2019_ORIGINAL30_NOT_RUN",source_files=len(files),adapted_files=6,whole_inverse_all=True,source_sha256=source,native_sha256=image,derivation_sha256=sha((root/"derivation.json").read_bytes())),sort_keys=True))
