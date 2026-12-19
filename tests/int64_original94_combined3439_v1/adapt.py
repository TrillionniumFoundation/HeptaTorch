#!/usr/bin/env python3
"""Bind unchanged original94 and pure94 to exact combined3439 cold images in their original workspace."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=None
COMMON_SHA="c752ea98713d4a1218897602a5490493221495a10eafb98dc830dce4219bff46"
_common_path=HERE/"common.py"
_common_raw=_common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest()!=COMMON_SHA:raise ValueError("whole fixed local application common source")
_spec=importlib.util.spec_from_file_location("Int64original94_combined3439_common",_common_path)
G=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(G)
if _common_path.read_bytes()!=_common_raw:raise ValueError("local common changed during actual import")
OLD_SOURCE="72e526bb094879656228094e5efdb1d0ab672977ae64952be0b4b8cb6f1e6a85"
OLD_IMAGE="b56c95027144efab3d389a5ca70aa4b32a7b0321788c198c4c7554dddfbf2004"
PLAN={"bytes":108508,"sha256":"6a6794cd25f634034482790d85652f299689061a54082dad9a4b892d5c1f0db5"}
REFERENCE=Path("/data/heptatorch-int64-matmul92-fixed-reference-v1/actual92")
SUITE={"bytes":12978,"sha256":"863d1e9c5092c8509ab2a816c103430880f6ea8942a0faaffcd0e5cbd27da021"}
NATIVE_PRODUCER={"bytes":9529,"sha256":"ed143eff05144f8eb4b53f5892245b5d2aa810a15ac7f93bd0a46a05a4c4261e"}
STRICT_PRODUCER={"bytes":12581,"sha256":"dbf061368185e780a3662984e39e605a92097bf1e014c02839c5bc44c673b3a5"}
STRICT_BASIS={"bytes":15557,"sha256":"e04872db390baad23409e0d46f768206d318cc661b794018c2c8c39bfd4ef797"}
PURE={"bytes":10447,"sha256":"8a9e5058dea114bddf5037aaea9592c64cd1dc6533ef6bdac2ba56db457fcf75"}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary single-link complete input "+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(path))
    return raw
def save(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def package_inputs():
    index_raw=read(ORIGINAL/"source-index.json");index=json.loads(index_raw)
    need(pin(index_raw)==dict(bytes=6225,sha256="3782c7491d8fdbb6ebfdf19b528ca4ac395dceb5ce1b35b0926eb0e0ad5f6fa4"),"whole original34da source index")
    census={p.relative_to(ORIGINAL).as_posix() for p in ORIGINAL.rglob("*") if p.is_file()}
    need(census==set(index["files"])|{"source-index.json"},"entire fixed original94 source census")
    inputs={str(ORIGINAL/"source-index.json"):pin(index_raw)}
    for name,wanted in index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded original source name")
        raw=read(ORIGINAL/name);need(pin(raw)==wanted,"whole frozen original94 source "+name);inputs[str(ORIGINAL/name)]=wanted
    fixed=G.Reads();G.source_inventory(fixed)
    inputs.update({path:row["identity"] for path,row in fixed.unchanged().items()})
    return inputs

def edit_all(original,changes):
    current=original;proof=[]
    for before,after,count in changes:
        need(before!=after and current.count(before)==count and after not in current,("exact source identity change",before,count,current.count(before)))
        current=current.replace(before,after);proof.append(dict(before=before,after=after,count=count))
    inverse=current
    for item in reversed(proof):
        need(inverse.count(item["after"])==item["count"],"whole source inverse count")
        inverse=inverse.replace(item["after"],item["before"])
    need(inverse==original,"every original producer byte restored")
    ast.parse(current);compile(current,"<combined3439-complete-producer>","exec")
    return current,dict(original=pin(original),derived=pin(current),edits=proof,whole_original_inverse=True)
def config_inputs(path,wanted_sha):
    raw=read(path);need(pin(raw)["sha256"]==wanted_sha,"complete immutable same-workspace image config")
    cfg=json.loads(raw)
    need(cfg["schema"]=="heptatorch.int64-original94-combined3439.complete-image-admission.v1"
         and cfg["functions"]==3439 and cfg["units_planned"]==62 and cfg["products_per_build"]==128
         and cfg["side"] in ("a","b") and cfg["same_producer_workspace_only"] is True
         and cfg["artifact_relocation_accepted"] is False
         and cfg["source"]==dict(bytes=11299969,sha256="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51")
         and cfg["Torch_executed_this_run"] is False,"exact combined3439, same producer workspace only")
    for name in ("source","image","build_report","paired_report","cold_binding","reference_recovery","reference_relocations"):
        value=cfg[name]
        need(set(value)=={"bytes","sha256"} and type(value["bytes"]) is int and value["bytes"]>0
             and len(value["sha256"])==64 and set(value["sha256"])<=set("0123456789abcdef"),"whole immutable identity "+name)
    build=Path(cfg["build_directory"]);pair_path=Path(cfg["paired_report_path"])
    need(build.is_absolute() and build==build.resolve(strict=True) and build.name=="native"
         and build.parent.name==cfg["side"] and build.parent.parent.name=="cold"
         and pair_path==build.parent.parent/"result.json","same original cold side and report path")
    reference=Path(cfg["reference_directory"]);recovery_path=Path(cfg["reference_recovery_path"])
    relocation_path=Path(cfg["reference_relocations_path"]);binding_path=Path(cfg["cold_binding_path"])
    need(all(p.is_absolute() and p==p.resolve(strict=True) for p in (reference,recovery_path,relocation_path,binding_path))
         and reference.name=="actual92" and recovery_path==reference.parent/"report.json"
         and relocation_path==reference.parent/"reference-relocations.json" and cfg["reference_suite"]==SUITE,
         "one complete historical92 restoration; no new Torch")
    bodies={str(path):raw};identities={str(path):pin(raw)}
    for p,key in ((build/"runtime.hepta","source"),(build/"heptatorch","image"),(build/"build.json","build_report"),
                  (pair_path,"paired_report"),(binding_path,"cold_binding"),(recovery_path,"reference_recovery"),
                  (relocation_path,"reference_relocations"),(reference/"report.json","reference_suite")):
        data=read(p);need(pin(data)==cfg[key],"whole admitted input "+key);bodies[str(p)]=data;identities[str(p)]=pin(data)
    report=json.loads(bodies[str(build/"build.json")]);paired=json.loads(bodies[str(pair_path)])
    binding=json.loads(bodies[str(binding_path)]);restored=json.loads(bodies[str(recovery_path)])
    need(binding["schema"]=="heptatorch.int64-original94-combined3439.actual-cold-binding.v1"
         and binding["status"]=="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
         and binding["source"]==cfg["source"] and binding["complete_cold_admission"]==paired
         and binding["native_application_qualified"] is False and binding["qualification"]=="HOLD"
         and all(binding[k] is False for k in ("compiler_executed_by_reader","native_executed_by_reader","Torch_executed_by_reader")),
         "complete original unchanged gate reconstruction was actually accepted")
    selected=binding["images"][cfg["side"]]
    need(selected["runtime_path"]==str(build/"heptatorch") and selected["source_path"]==str(build/"runtime.hepta")
         and selected["native"]==cfg["image"] and selected["source"]==cfg["source"],
         "the selected native is the exact same-workspace cold image")
    for file,old in binding["application_source_custody"].items():
        now=Path(file).lstat();data=read(file)
        need(pin(data)==old["identity"]
             and {key:getattr(now,key) for key in old["physical"]}==old["physical"],
             "same original cold application input physical record "+file)
        identities[file]=pin(data)
    registry_path=build.parent.parent.parent/"run.json";registry_raw=read(registry_path)
    need(json.loads(registry_raw)==binding["complete_original_registry"],
         "same entire original build registry; no relocated physical provenance")
    identities[str(registry_path)]=pin(registry_raw)
    need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["functions"]==3439
         and report["units_planned"]==62 and report["source_sha256"]==cfg["source"]["sha256"]
         and report["native_sha256"]==cfg["image"]["sha256"] and not report["objects_reused"]
         and report["all_inputs_unchanged"],"complete original actual native acceptance")
    need(paired["status"]=="PASS_EXACT_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY"
         and paired["functions"]==3439 and paired["source"]==cfg["source"] and paired["native"]==cfg["image"]
         and paired["units_per_cold"]==62 and paired["independently_produced_objects"]==124
         and paired["application_compiler_linker_children"]==126 and paired["all_fixed_inputs_unchanged"] is True
         and paired["original_build_reports"][cfg["side"]]==cfg["build_report"]
         and len(paired["complete_compared_files"])==128
         and all(row["distinct_inodes"] is True for row in paired["complete_compared_files"]),
         "entire actual double cold report including all128 complete products")
    need(restored["status"]=="PASS_COMPLETE_ORIGINAL_FIXED92_REFERENCE_AND_CUSTODY"
         and restored["original_actual_Torch_reference_received"] is True
         and restored["original_actual_Torch_reference_admission_complete"] is True
         and restored["Torch_executed_this_run"] is False and restored["native_executed_this_run"] is False
         and restored["current_private_installation_scanned"] is False
         and restored["complete_suite"]==SUITE and restored["reference_directory"]==str(reference)
         and restored["reference_relocations"]==dict(path=str(relocation_path),**cfg["reference_relocations"])
         and restored["original94_fixture"]==PLAN
         and restored["entire_original_reference_block"]==G.contract()["local_inputs"]["historical-reference-block.py"],
         "complete historical reference/custody qualification; no execution transferred")
    for file,wanted in restored["complete_recovery_inputs"].items():
        data=read(file);need(pin(data)==wanted,"every full original reference input unchanged "+file);identities[file]=pin(data)
    matches=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",bodies[str(build/"runtime.hepta")].decode(),re.M))
    functions={m[1]:m[0] for m in matches}
    need(len(functions)==len(matches)==3439,"whole combined3439 source census")
    contracts=json.loads(read(ORIGINAL/"basis-native/basis/original-true-asstrided-contracts.json"))
    need(len(contracts)==10 and all(functions[name]==body for name,body in contracts.items()),
         "all ten complete original AsStrided and release functions remain exact")
    return cfg,identities
def derive_native(original,cfg):
    need(pin(original)==NATIVE_PRODUCER,"entire original v6 producer")
    old_pair="""    need(pair['functions']==count and pair['source']==pin(src) and pair['native_sha256']==pin(elf)['sha256']
         and pair['complete_products_identical'] and pair['complete_parent_inverse'] and pair['all_inputs_unchanged'],
         'entire actual original paired cold predicates')
"""
    new_pair="""    need(pin(pair_raw)==%s and pair['status']=='PASS_EXACT_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY'
         and pair['functions']==count==3439 and pair['source']==pin(src) and pair['native']==pin(elf)
         and pair['units_per_cold']==62 and pair['independently_produced_objects']==124
         and pair['application_compiler_linker_children']==126 and pair['all_fixed_inputs_unchanged'] is True
         and a.build.parent.name==%r and pair['original_build_reports'][a.build.parent.name]==pin(build_raw)
         and len(pair['complete_compared_files'])==128
         and all(row['distinct_inodes'] is True for row in pair['complete_compared_files']),
         'same original full cold acceptance and actual128 products; no copied physical reports')
""" % (repr(cfg["paired_report"]),cfg["side"])
    changes=[
        (OLD_SOURCE,cfg["source"]["sha256"],1),
        (OLD_IMAGE,cfg["image"]["sha256"],1),
        ("count=2846 if a.baseline else 2856","count=2846 if a.baseline else 3439",1),
        ("build['units_planned']==55","build['units_planned']==62",1),
        ('and build["units_planned"]==55','and build["units_planned"]==62',1),
        ("original55-unit cold report","original62-unit cold report",1),
        ("'2856 candidate.'","'3439 Int64 combined candidate.'",1),
        ("p.add_argument('--baseline',action='store_true');a=p.parse_args()",
         "p.add_argument('--baseline',action='store_true');a=p.parse_args();need(not a.baseline,'exact combined3439 only; no predecessor numerical replay')",1),
        ("pair_raw=(a.build.parent/'report.json').read_bytes();pair=json.loads(pair_raw)",
         "pair_raw=(a.build.parent.parent/'result.json').read_bytes();pair=json.loads(pair_raw)",1),
        (old_pair,new_pair,1),
        ("# UInt64 is deliberately absent from original rank-N factory147. Use its\n    # actual low-rank factory97/query/release so the refusal is really matmul32.",
         "# UInt64 remains the original explicit factory97-only refusal control.\n    # No UInt64 Tensor creation or matmul32 acceptance is claimed.",1)
    ]
    return edit_all(original,changes)

def derive_strict(original,cfg):
    need(pin(original)==STRICT_PRODUCER,"entire original strict92 producer")
    old_relocations="""    relocations={path:path for path in set(suite['inputs'])|set(suite['fixed_sources'])|{suite['before']['path'],suite['after']['path']}}
    save(a.output/'reference-relocations.json',relocations)
"""
    new_relocations="""    relocation_raw=read(a.reference_relocations)
    need(pin(relocation_raw)['sha256']==a.reference_relocations_sha256,'whole completed original reference relocation input')
    relocations=json.loads(relocation_raw)
    need(set(relocations)==set(suite['inputs'])|set(suite['fixed_sources'])|{suite['before']['path'],suite['after']['path']},
         'exact original21 relocation population')
    for target in relocations.values():
        path=Path(target);need(path.is_absolute() and path==path.resolve(strict=True),'canonical complete relocated source')
    for group in ('inputs','fixed_sources'):
        for path,wanted in suite[group].items():
            need(pin(read(relocations[path]))=={key:wanted[key] for key in ('bytes','sha256')},'whole unchanged original reference source')
    for side in ('before','after'):
        row=suite[side];need(pin(read(relocations[row['path']]))=={key:row[key] for key in ('bytes','sha256')},'complete original custody endpoint')
    with (a.output/'reference-relocations.json').open('xb') as stream:stream.write(relocation_raw)
"""
    changes=[
        ("BASIS=dict(bytes=15556,sha256='5392eb4c067a25ddb833ee7f3422c2003981b4df6971b6c2d5781708e718a5c4')",
         "BASIS=dict(bytes=15557,sha256='e04872db390baad23409e0d46f768206d318cc661b794018c2c8c39bfd4ef797')",1),
        (OLD_SOURCE,cfg["source"]["sha256"],1),
        (OLD_IMAGE,cfg["image"]["sha256"],1),
        ("functions=2856","functions=3439",1),
        ("int642856","int64_combined3439",2),
        ("Int642856","Int64combined3439",1),
        ("int64-matmul2856","int64-original94-combined3439",2),
        ('build["units_planned"]==55','build["units_planned"]==62',1),
        ("('native-report','pure-report','reference','output')",
         "('native-report','pure-report','reference','reference-relocations','output')",1),
        ("p.add_argument('--pure-report-sha256',required=True);a=p.parse_args()",
         "p.add_argument('--pure-report-sha256',required=True);p.add_argument('--reference-relocations-sha256',required=True);a=p.parse_args()",1),
        (old_relocations,new_relocations,1),
        ("need(read(a.native_report)==nr and read(a.pure_report)==pr and read(a.reference/'report.json')==sr,'whole actual inputs unchanged during derivation')",
         "need(read(a.native_report)==nr and read(a.pure_report)==pr and read(a.reference/'report.json')==sr and read(a.reference_relocations)==relocation_raw,'whole actual inputs and completed original reference relocation unchanged during derivation')",1)
    ]
    return edit_all(original,changes)
def materialize(cfg,out):
    out.mkdir(parents=True,exist_ok=False);proofs={}
    for section in ("native","pure","strict"):
        source=ORIGINAL/("basis-"+section);target=out/(section+"-producer");target.mkdir()
        for p in sorted(source.rglob("*")):
            if p.is_file():
                q=target/p.relative_to(source);q.parent.mkdir(parents=True,exist_ok=True)
                with q.open("xb") as f:f.write(read(p))
    original_native=read(ORIGINAL/"basis-native/prepare-v6.py").decode()
    original_strict=read(ORIGINAL/"basis-strict/prepare.py").decode()
    native,proofs["native"]=derive_native(original_native,cfg);strict,proofs["strict"]=derive_strict(original_strict,cfg)
    for section,text in (("native",native),("strict",strict)):
        (out/(section+"-producer")/"prepare3439.py").write_text(text)
        save(out/(section+"-producer")/"image-adaptation-inverse.json",proofs[section])
    need(pin(read(out/"pure-producer/pure.py"))==PURE,"complete independent pure program unchanged")
    need(pin(read(out/"strict-producer/basis-typed2821-compare.py"))==STRICT_BASIS,"published complete strict basis including original trailing LF")
    need(pin(read(out/"native-producer/cases94-original.json"))==PLAN,"all exact94 literal bytes preserved")
    save(out/"binding.json",dict(schema="heptatorch.int64-original94-combined3439-complete-suite-source-binding.v1",config=cfg,whole_producer_inverses=proofs,
        native_cases=94,forward_cases=80,matmul_refusals=11,UInt64_factory_only_controls=1,resource_controls=2,actual_reference_cases=92,
        actual_reference_rerun=False,Torch_executed_this_run=False,original_actual_Torch_reference_received=True,pure_program_changed=False,old_v6_historical_outcome="unknown",old_2973_cloud_cold_outcome="unknown",
        current_combined3439_numerical_executed=False,old_numeric_qualification_transferred=False,same_producer_workspace_only=True,artifact_relocation_accepted=False))
    manifest={p.relative_to(out).as_posix():pin(read(p)) for p in sorted(out.rglob("*")) if p.is_file()}
    save(out/"prepared-source-index.json",dict(files=manifest))
    return proofs
def main():
    global ORIGINAL
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),"actual CPython3.12 isolated adapter")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--original-root",type=Path,required=True)
    p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    ORIGINAL=a.original_root.absolute()
    need(ORIGINAL==ORIGINAL.resolve(strict=True) and not ORIGINAL.is_symlink(),"canonical fixed original94 checkout")
    inputs=package_inputs();cfg,external=config_inputs(a.config,a.config_sha256);proofs=materialize(cfg,a.output)
    for path,wanted in {**inputs,**external}.items():need(pin(read(path))==wanted,"every full source/build/reference input unchanged")
    report=dict(status="PASS_COMBINED3439_ORIGINAL94_COMPLETE_SOURCE_ADAPTATION_ONLY",image=cfg,inputs={**inputs,**external},
        whole_producer_inverses=proofs,same_producer_workspace_only=True,artifact_relocation_accepted=False,
        numerical_executed=False,Torch_executed_this_run=False,original_actual_Torch_reference_received=True,
        old_numeric_qualification_transferred=False,qualification="HOLD")
    save(a.output/"source-admission.json",report)
    print(json.dumps(dict(status=report["status"],functions=3439,source=cfg["source"],native=cfg["image"],
                         source_admission=pin(read(a.output/"source-admission.json")))),flush=True)
if __name__=="__main__":main()
