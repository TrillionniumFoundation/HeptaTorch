import ast,hashlib,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v3")
REPO=ROOT/"repository"
D=Path("/home/qian-qi/heptatorch-1b03-signbit97-source-census-diagnosis-v1")
D.mkdir(exist_ok=False);os.umask(0o077);(D/"producer.py").write_text(sys.argv[1])
def sha(raw):return hashlib.sha256(raw).hexdigest()
driver=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-run-v3/driver.py").read_bytes()
assert sha(driver)=="e22f4d5870c93c383ca3ac6e9382061f81d9cffd099ce12cd8f3b229f2a045a1"
names={"sha","read","pin","protocol_sources","sources"}
tree=ast.parse(driver);defs=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names]
assert {n.name for n in defs}==names
namespace=dict(ast=ast,hashlib=hashlib,json=json,stat=stat,Path=Path,ROOT=ROOT,REPO=REPO)
exec(compile(ast.Module(body=defs,type_ignores=[]),str(D/"exact-original-driver-source-definitions"),"exec",dont_inherit=True,optimize=0),namespace)
stage_raw=namespace["read"](ROOT/"derivation.json","d2e77ffdc9afc07406948d471bf029ef52e74cac77a4b07cb482ad733d27e4ad")
stage=json.loads(stage_raw);namespace.update(stage_raw=stage_raw,stage=stage)
binding=namespace["sources"]()
assert binding["files"]==len(stage["files"])==504
expected=stage["files"]
included={};excluded={}
for p in sorted(REPO.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 assert not p.is_symlink() and p.lstat().st_nlink==1
 name=p.relative_to(REPO).as_posix()
 if name.startswith("build/"):excluded[name]=p.stat().st_size
 else:included[name]=namespace["pin"](p)
missing=sorted(set(expected)-set(included));extra=sorted(set(included)-set(expected))
report=dict(status="PASS_EXACT_ORIGINAL504_SOURCE_BINDING_AND_FULL_ARCHIVE_DIFFERENCE",
 source_stage=dict(bytes=len(stage_raw),sha256=sha(stage_raw)),
 original_driver=dict(bytes=len(driver),sha256=sha(driver)),original_sources_binding=binding,
 original_source_files=expected,selected_nonbuild_files=included,
 source_files_excluded_by_old_build_prefix={n:expected[n]for n in missing},
 extra_nonbuild_files_not_in_original504={n:included[n]for n in extra},
 selected_nonbuild_count=len(included),original_source_count=len(expected),
 exact_bound_source_under_build=len([n for n in expected if n.startswith("build/")]),
 excluded_build_total_files=len(excluded),excluded_build_total_bytes=sum(excluded.values()),
 excluded_build_population=excluded,any_original_source_modified=False,native_executed=False,Torch_executed=False)
(D/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
assert namespace["sources"]()==binding and namespace["read"](ROOT/"derivation.json")==stage_raw
print(json.dumps({k:report[k]for k in("status","original_source_count","selected_nonbuild_count","exact_bound_source_under_build","source_files_excluded_by_old_build_prefix","extra_nonbuild_files_not_in_original504","excluded_build_total_files","excluded_build_total_bytes")},sort_keys=True))
