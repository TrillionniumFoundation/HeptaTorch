#!/usr/bin/env python3
"""Derive the complete original zero-process join for fixed Int642856 and actual92."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=dict(bytes=15556,sha256='5392eb4c067a25ddb833ee7f3422c2003981b4df6971b6c2d5781708e718a5c4')
SOURCE='72e526bb094879656228094e5efdb1d0ab672977ae64952be0b4b8cb6f1e6a85'
IMAGE='b56c95027144efab3d389a5ca70aa4b32a7b0321788c198c4c7554dddfbf2004'
SUITE=dict(bytes=12978,sha256='863d1e9c5092c8509ab2a816c103430880f6ea8942a0faaffcd0e5cbd27da021')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary full source/report')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable full read');return b
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated source producer')
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('native-report','pure-report','reference','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--native-report-sha256',required=True);p.add_argument('--pure-report-sha256',required=True);a=p.parse_args()
    nr=read(a.native_report);pr=read(a.pure_report);sr=read(a.reference/'report.json')
    need(pin(nr)['sha256']==a.native_report_sha256 and pin(pr)['sha256']==a.pure_report_sha256 and pin(sr)==SUITE,'fixed complete actual report identities')
    n=json.loads(nr);pure=json.loads(pr);suite=json.loads(sr)
    need(n['status']=='PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER' and n['cases']==len(n['rows'])==94 and n['failed_cases']==[] and n['baseline'] is False,'completed whole candidate94')
    need(n['source']['sha256']==SOURCE and n['native']['sha256']==IMAGE and n['complete_Owner_endpoints']==2*n['frames'],'exact admitted production source/image and endpoints')
    need(pure['status']=='PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY' and pure['cases']==94 and pure['frames']==n['frames'] and pure['Owner_endpoints']==n['complete_Owner_endpoints'] and pure['original_report']==pin(nr),'same complete original raw native replay')
    need(pure['all_inputs_unchanged'] and pure['complete_original_case_reports_equal'] and pure['audit']==dict(process_attempts=0,torch_import_attempts=0),'earliest pure audit and all raw predicates')
    need(suite['status']=='PASS_COMPLETE_FIXED_TORCH92_AND_FULL_CUSTODY','complete real reference suite')
    basis=read(HERE/'basis-typed2821-compare.py');need(pin(basis)==BASIS,'entire original strict source')
    old=basis.decode();current=old;edits=[]
    def edit(before,after):
        nonlocal current
        count=current.count(before);need(count>0 and before!=after and after not in current,('unambiguous strict source edit',before,count))
        current=current.replace(before,after);edits.append(dict(before=before,after=after,count=count))
    cfg=dict(functions=2856,source=SOURCE,image=IMAGE,report=pin(nr),pure=pin(pr),frames=n['frames'],Owners=n['complete_Owner_endpoints'],physical_files=pure['physical_files'],logical_Owner_bytes=pure['logical_Owner_bytes'])
    line=next(line for line in current.splitlines() if line.startswith('    cfg=json.loads('))
    edit(line,'    cfg=json.loads('+repr(json.dumps({'int642856':cfg},separators=(',',':')))+')[a.variant]')
    edit('choices=("typed2821",)','choices=("int642856",)')
    edit('heptatorch.typed-rankn2821-fixed-Torch48.complete-join.v1','heptatorch.int64-matmul2856-fixed-Torch92.complete-join.v1')
    edit('PASS_ALL52_NORMAL_RANKN_CASES_AND_COMPLETE_OWNER','PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER')
    edit('n["cases"]==len(n["rows"])==52','n["cases"]==len(n["rows"])==94')
    edit('n["frames"]==948 and n["complete_Owner_endpoints"]==1896','n["frames"]==cfg["frames"] and n["complete_Owner_endpoints"]==cfg["Owners"]')
    edit('build["units_planned"]==54','build["units_planned"]==55')
    edit('PASS_ALL52_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY','PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY')
    edit('pure["cases"]==52','pure["cases"]==94')
    edit('pure["frames"]==948 and pure["Owner_endpoints"]==1896 and pure["physical_files"]==629','pure["frames"]==cfg["frames"] and pure["Owner_endpoints"]==cfg["Owners"] and pure["physical_files"]==cfg["physical_files"]')
    edit('pure["logical_Owner_bytes"]==1289000256','pure["logical_Owner_bytes"]==cfg["logical_Owner_bytes"]')
    edit('dict(bytes=58497,sha256="dc574adc455a889805ba1ee75eb54a27bf43f7267268cb6d9c4a8188ec73a1e2")','dict(bytes=108508,sha256="6a6794cd25f634034482790d85652f299689061a54082dad9a4b892d5c1f0db5")')
    edit('dict(bytes=15833,sha256="2b1281d99ab759270e2691f28aafb9c0ca2469009eddd8809b42e1f5277e0a74")','dict(bytes=12978,sha256="863d1e9c5092c8509ab2a816c103430880f6ea8942a0faaffcd0e5cbd27da021")')
    edit('PASS_COMPLETE_FIXED_TORCH48_AND_FULL_CUSTODY','PASS_COMPLETE_FIXED_TORCH92_AND_FULL_CUSTODY')
    edit('OBSERVED_ALL48_ACTUAL_FIXED_TORCH_MATMUL','OBSERVED_ALL92_ACTUAL_FIXED_TORCH_MATMUL')
    edit('t["cases"]==len(t["rows"])==48','t["cases"]==len(t["rows"])==92')
    edit('/data/heptatorch-typed-rankn2821-reference48-v1/source/cases.json','/data/heptatorch-int64-matmul92-fixed-reference-v1/source/cases.json')
    edit('[x for x in plan["cases"] if x["scope"]!="native-resource-bound-only"]','[x for x in plan["cases"] if x["actual_reference"] is True]')
    edit('len({x["name"] for x in t["rows"]})==48','len({x["name"] for x in t["rows"]})==92')
    edit('all actual48 literal specs/order exactly equal native52 except four explicit resource controls','all actual92 literal specs/order exactly equal native94 except two explicit native resource controls')
    edit('rows=[];successes=exceptions=grad=values=resources=ref_index=0','rows=[];successes=exceptions=grad=values=resources=ref_index=factories=0')
    edit('nr["observed_matmul_status"]==spec["error"],"complete native52 row"','nr["observed_matmul_status"]==(None if spec["name"]=="refuse_UInt64" else spec["error"]),"complete native94 row with explicit factory-only scope"')
    edit('if spec["scope"]=="native-resource-bound-only":','if spec["actual_reference"] is False:')
    marker='            need(nr["status"]=="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER" and nr["error"] is None and nr["native_exit_code"]==0\n                 and nr["observed_matmul_status"]==spec["error"] and tr["actual_pid"]==receipt["pid"],"actual per-case native and Torch identities")'
    factory='''            if spec["name"]=="refuse_UInt64":
                need(nr["matmul_executed"] is False and nr["UInt64_tensor_creation_supported"] is False and nr["native_scope"]=="UInt64 factory refusal only"
                     and nr["observed_matmul_status"] is None and len(nr["factory_observations"])==2 and tr["actual_pid"]==receipt["pid"]
                     and tr["exception"] is not None and tr["result"] is None,"explicit unsupported factory; no native Tensor/matmul parity claimed")
                for role,observation in zip(("a","b"),nr["factory_observations"],strict=True):
                    need(observation["role"]==role and observation["opcode"]==97 and observation["native_status"]==7 and observation["entire_before_after_Owner_equal"] is True,
                         "both complete actual factory refusal observations were independently replayed")
                    literal=spec[role];expected_bytes=b"".join(int(v).to_bytes(8,"little",signed=False) for v in literal["values"])
                    actual=tr["input_"+role]
                    need(literal["dtype"]==3 and literal["shape"]==[2,2] and literal["requires"]==0 and actual["dtype"]==3 and actual["element_size"]==8
                         and actual["shape"]==[2,2] and actual["strides"]==[2,1] and actual["numel"]==4 and actual["storage_bytes"]==32
                         and actual["storage_offset"]==0 and actual["version"]==0 and actual["requires_grad"] is False and actual["is_leaf"] is True
                         and actual["is_view"] is False and actual["retains_grad"] is False and actual["logical_hex"]==actual["storage_hex"]==expected_bytes.hex()
                         and observation["literal_storage"]==pin(expected_bytes),"all actual UInt64 input fields equal original literal; native factory-only raw input equal")
                rows.append(dict(name=spec["name"],native_pid=nr["actual_pid"],Torch_pid=tr["actual_pid"],native_scope="factory-only refusal; matmul not executed",native_factory_refusals=2,native_Torch_tensor_comparisons=0))
                factories+=1;continue
'''+marker
    edit(marker,factory)
    edit('elif spec["scope"]=="unsupported-native-gradient":','elif spec.get("scope")=="unsupported-native-gradient":')
    edit('need((successes,exceptions,grad,values,resources,ref_index)==(36,10,2,344,4,48),"entire original36+10+2+4 and344 values")',
         'need((successes,exceptions,grad,values,resources,ref_index,factories)==(80,11,0,351,2,92,1),"all80 supported Int64 forwards351 values,11 matmul refusals,one UInt64 factory control,two resource controls and fixed92")\n        field_count=sum(len(c["fields"]) for row in rows for c in row.get("comparisons",[]))\n        need(field_count==3668,"all262 native-Torch Tensor snapshots and14 fields")')
    edit('report.update(rows=rows,cases=52,','report.update(rows=rows,cases=94,native_factory_refusal_cases=factories,native_Torch_tensor_field_comparisons=field_count,')
    edit('whole_report_native_frames=948,whole_report_Owner_endpoints=1896','whole_report_native_frames=cfg["frames"],whole_report_Owner_endpoints=cfg["Owners"]')
    edit('PASS_ALL36_FORWARD344_VALUES_AND_ALL52_EXPLICIT_SCOPE_WITH_ORIGINAL_FIXED_TORCH48','PASS_ALL80_INT64_FORWARD351_VALUES_AND_ALL94_EXPLICIT_SCOPES_WITH_FIXED_TORCH92')
    inverse=current
    for e in reversed(edits):
        need(inverse.count(e['after'])==e['count'],'whole strict inverse count');inverse=inverse.replace(e['after'],e['before'])
    need(inverse==old,'entire original complete strict reader recovered')
    old_tree=ast.parse(old);new_tree=ast.parse(current)
    for name in ('audit','need','pin','read','simple'):
        x=next(n for n in old_tree.body if isinstance(n,ast.FunctionDef) and n.name==name);y=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False),'whole unchanged source function '+name)
    start=old.index('        need(prov["status"]');end=old.index('        need(t["status"]',start)
    need(old[start:end] in current,'entire original11 PID argv flags predicate block byte-for-byte retained')
    compile(current,str(a.output/'compare.py'),'exec')
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'compare.py').write_text(current);(a.output/'basis-typed2821-compare.py').write_bytes(basis)
    save(a.output/'source-inverse.json',dict(schema='heptatorch.int64-matmul2856.strict-whole-inverse.v1',basis=BASIS,derived=pin(current.encode()),edits=edits,whole_original_inverse=True,all_original_eleven_PID_argv_flags_predicates_retained=True,
        original_native=pin(nr),original_pure=pin(pr),original_reference_suite=pin(sr),counts=dict(native_cases=94,actual_reference_cases=92,native_forward=80,values=351,matmul_refusals=11,factory_only_refusal=1,native_resources=2,native_Torch_tensor_fields=3668),qualification_executed=False))
    relocations={path:path for path in set(suite['inputs'])|set(suite['fixed_sources'])|{suite['before']['path'],suite['after']['path']}}
    save(a.output/'reference-relocations.json',relocations)
    save(a.output/'source-index.json',dict(files={p.name:pin(p.read_bytes()) for p in sorted(a.output.iterdir()) if p.is_file()}))
    need(read(a.native_report)==nr and read(a.pure_report)==pr and read(a.reference/'report.json')==sr,'whole actual inputs unchanged during derivation')
    print(json.dumps(dict(status='PASS_COMPLETE_INT64_STRICT_SOURCE_INVERSE_ONLY',derived=pin(current.encode()),source_index=pin((a.output/'source-index.json').read_bytes()),native=pin(nr),pure=pin(pr),actual_reference=pin(sr),all_actual_native_Torch_fields=3668,qualification_executed=False)),flush=True)
if __name__=='__main__':main()
