#!/usr/bin/env python3
"""Derive the complete original full-field, custody and provenance join for four Int64 VM cases."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=dict(bytes=15557,sha256="e04872db390baad23409e0d46f768206d318cc661b794018c2c8c39bfd4ef797")
SOURCE="9fe0ded2eb9af34ada4729614f423abca4822fd4e6e6153e2d73af32c0507b31"
IMAGE="9b5c9b8dcdbd8699c16c61e5e4c0490f93eac50991b536135b0a56b524d73b5c"
PLAN=dict(bytes=1925,sha256="32e59bbed099e0f37065d52f6deb94f6a4bdd4f22591d1766e4a80f77a31509d")
REFERENCE_INDEX=dict(bytes=1627,sha256="686b413dfee1f2a4b48ff52affaf7b17d53b77c15be1c59c01993cf9fede0f46")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"whole input stable");return b
def save(p,j):
    with Path(p).open("x") as f:f.write(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source derivation")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("native-report","pure-report","reference","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    nr=read(a.native_report);pr=read(a.pure_report);sr=read(a.reference/"report.json")
    n=json.loads(nr);pure=json.loads(pr);suite=json.loads(sr)
    need(a.reference==Path("/data/heptatorch-int64-vm4-fixed-reference-v1/actual4"),"new independent actual4 reference identity")
    need(n["status"]=="PASS_ALL4_INT64_MATMUL_CASES_AND_COMPLETE_OWNER" and n["cases"]==len(n["rows"])==4 and n["failed_cases"]==[] and n["baseline"] is False,"complete actual4 normal cases")
    need(n["source"]["sha256"]==SOURCE and n["native"]["sha256"]==IMAGE and n["complete_Owner_endpoints"]==2*n["frames"],"whole fixed-image identity")
    need(pure["status"]=="PASS_ALL4_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==4 and pure["frames"]==n["frames"]
         and pure["Owner_endpoints"]==n["complete_Owner_endpoints"] and pure["original_report"]==pin(nr) and pure["all_inputs_unchanged"]
         and pure["complete_original_case_reports_equal"] and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),"same complete independent physical replay")
    need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH4_AND_FULL_CUSTODY" and suite["cases"]==4 and suite["source_manifest"]==REFERENCE_INDEX
         and suite["environment"]==dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),"same complete actual4 and fixed original environment")
    original=read(HERE/"basis-typed2821-compare.py");need(pin(original)==BASIS,"whole published original full-field join including terminal LF")
    old=original.decode();current=old;edits=[]
    def edit(before,after):
        nonlocal current
        count=current.count(before);need(count>0 and before!=after and after not in current,("unambiguous complete strict edit",before,count))
        current=current.replace(before,after);edits.append(dict(before=before,after=after,count=count))
    cfg=dict(functions=3033,source=SOURCE,image=IMAGE,report=pin(nr),pure=pin(pr),frames=n["frames"],Owners=n["complete_Owner_endpoints"],physical_files=pure["physical_files"],logical_Owner_bytes=pure["logical_Owner_bytes"])
    line=next(x for x in current.splitlines() if x.startswith("    cfg=json.loads("))
    edit(line,"    cfg=json.loads("+repr(json.dumps({"int64vm4":cfg},separators=(",",":")))+")[a.variant]")
    changes=[
        ('choices=("typed2821",)','choices=("int64vm4",)'),
        ("heptatorch.typed-rankn2821-fixed-Torch48.complete-join.v1","heptatorch.int64-vm4-output-version.complete-fixed-Torch4-join.v1"),
        ("PASS_ALL52_NORMAL_RANKN_CASES_AND_COMPLETE_OWNER","PASS_ALL4_INT64_MATMUL_CASES_AND_COMPLETE_OWNER"),
        ('n["cases"]==len(n["rows"])==52','n["cases"]==len(n["rows"])==4'),
        ('n["frames"]==948 and n["complete_Owner_endpoints"]==1896','n["frames"]==cfg["frames"] and n["complete_Owner_endpoints"]==cfg["Owners"]'),
        ('build["units_planned"]==54','build["units_planned"]==57'),
        ("PASS_ALL52_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY","PASS_ALL4_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY"),
        ('pure["cases"]==52','pure["cases"]==4'),
        ('pure["frames"]==948 and pure["Owner_endpoints"]==1896 and pure["physical_files"]==629','pure["frames"]==cfg["frames"] and pure["Owner_endpoints"]==cfg["Owners"] and pure["physical_files"]==cfg["physical_files"]'),
        ('pure["logical_Owner_bytes"]==1289000256','pure["logical_Owner_bytes"]==cfg["logical_Owner_bytes"]'),
        ('dict(bytes=58497,sha256="dc574adc455a889805ba1ee75eb54a27bf43f7267268cb6d9c4a8188ec73a1e2")','dict(bytes=1925,sha256="32e59bbed099e0f37065d52f6deb94f6a4bdd4f22591d1766e4a80f77a31509d")'),
        ('dict(bytes=15833,sha256="2b1281d99ab759270e2691f28aafb9c0ca2469009eddd8809b42e1f5277e0a74")',"dict(bytes="+str(len(sr))+",sha256="+repr(pin(sr)["sha256"])+")"),
        ("PASS_COMPLETE_FIXED_TORCH48_AND_FULL_CUSTODY","PASS_COMPLETE_FIXED_TORCH4_AND_FULL_CUSTODY"),
        ("OBSERVED_ALL48_ACTUAL_FIXED_TORCH_MATMUL","OBSERVED_ALL4_ACTUAL_FIXED_TORCH_MATMUL"),
        ('t["cases"]==len(t["rows"])==48','t["cases"]==len(t["rows"])==4'),
        ("/data/heptatorch-typed-rankn2821-reference48-v1/source/cases.json","/data/heptatorch-int64-vm4-fixed-reference-v1/source/cases.json"),
        ('[x for x in plan["cases"] if x["scope"]!="native-resource-bound-only"]','[x for x in plan["cases"] if x["actual_reference"] is True]'),
        ('len({x["name"] for x in t["rows"]})==48','len({x["name"] for x in t["rows"]})==4'),
        ("all actual48 literal specs/order exactly equal native52 except four explicit resource controls","all four actual vector-matrix literal specs and order exactly equal the four normal native cases"),
        ('if spec["scope"]=="native-resource-bound-only":','if spec["actual_reference"] is False:'),
        ('elif spec["scope"]=="unsupported-native-gradient":','elif spec.get("scope")=="unsupported-native-gradient":'),
        ('need((successes,exceptions,grad,values,resources,ref_index)==(36,10,2,344,4,48),"entire original36+10+2+4 and344 values")',
         'need((successes,exceptions,grad,values,resources,ref_index)==(4,0,0,4,0,4),"all four VM cases, four actual result values, and no exception or native-only scope")\n        field_count=sum(len(c["fields"]) for row in rows for c in row.get("comparisons",[]))\n        need(field_count==168,"all twelve Tensor observations and fourteen fields")'),
        ('report.update(rows=rows,cases=52,','report.update(rows=rows,cases=4,native_Torch_tensor_field_comparisons=field_count,'),
        ('whole_report_native_frames=948,whole_report_Owner_endpoints=1896','whole_report_native_frames=cfg["frames"],whole_report_Owner_endpoints=cfg["Owners"]'),
        ("PASS_ALL36_FORWARD344_VALUES_AND_ALL52_EXPLICIT_SCOPE_WITH_ORIGINAL_FIXED_TORCH48","PASS_ALL4_INT64_VM_CASES_AND168_FIELDS_WITH_ACTUAL_FIXED_TORCH4")]
    for before,after in changes:edit(before,after)
    inverse=current
    for e in reversed(edits):
        need(inverse.count(e["after"])==e["count"],"whole strict inverse count");inverse=inverse.replace(e["after"],e["before"])
    need(inverse==old,"entire original strict reader recovered")
    start=old.index('        need(prov["status"]');end=old.index('        need(t["status"]',start)
    need(old[start:end] in current,"all original11 PID argv flags predicates unchanged byte for byte")
    ot=ast.parse(old);nt=ast.parse(current)
    for name in ("audit","need","pin","read","simple"):
        x=next(n for n in ot.body if isinstance(n,ast.FunctionDef) and n.name==name);y=next(n for n in nt.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False),"whole unchanged source function "+name)
    compile(current,"<VM4 full strict>","exec")
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"compare.py").write_text(current);(a.output/"basis-typed2821-compare.py").write_bytes(original)
    save(a.output/"source-inverse.json",dict(schema="heptatorch.int64-vm4-full-strict.whole-inverse.v1",basis=pin(original),derived=pin(current),
         edits=edits,whole_original_inverse=True,all_original_eleven_PID_argv_flags_predicates_retained=True,native=pin(nr),pure=pin(pr),reference=pin(sr),
         actual_cases=4,native_cases=4,result_values=4,tensor_fields=168,numerical_qualified=False))
    relocations={path:path for path in set(suite["inputs"])|set(suite["fixed_sources"])|{suite["before"]["path"],suite["after"]["path"]}}
    save(a.output/"reference-relocations.json",relocations)
    save(a.output/"source-index.json",dict(files={p.name:pin(read(p)) for p in sorted(a.output.iterdir()) if p.is_file()}))
    need(read(a.native_report)==nr and read(a.pure_report)==pr and read(a.reference/"report.json")==sr,"all actual inputs unchanged")
    print(json.dumps(dict(status="PASS_COMPLETE_VM4_STRICT_SOURCE_INVERSE_ONLY",derived=pin(current),native=pin(nr),pure=pin(pr),reference=pin(sr),tensor_fields=168,qualification_executed=False)),flush=True)
if __name__=="__main__":main()
