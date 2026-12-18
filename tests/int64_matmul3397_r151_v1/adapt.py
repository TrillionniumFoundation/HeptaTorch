#!/usr/bin/env python3
"""Bind unchanged Int6494, pure94 and fixed92 contracts to one explicit new3397 image."""
import argparse,ast,hashlib,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE.parent/"int64_matmul3033_v1"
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
    index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
    census={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(census==set(index["files"])|{"source-index.json"},"entire fixed adapter and predecessor source census")
    inputs={str(HERE/"source-index.json"):pin(index_raw)}
    for name,wanted in index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded relative source name")
        raw=read(HERE/name);need(pin(raw)==wanted,"whole frozen source "+name);inputs[str(HERE/name)]=wanted
    return {**inputs,**original_and_inverse_inputs()}

def original_and_inverse_inputs():
    raw=read(BASIS/"source-index.json")
    need(pin(raw)==dict(bytes=6225,sha256="3782c7491d8fdbb6ebfdf19b528ca4ac395dceb5ce1b35b0926eb0e0ad5f6fa4"),"entire original3033 source-index identity")
    index=json.loads(raw);census={p.relative_to(BASIS).as_posix() for p in BASIS.rglob("*") if p.is_file()}
    need(len(index["files"])==40 and census==set(index["files"])|{"source-index.json"},"all original41 physical source members")
    inputs={str(BASIS/"source-index.json"):pin(raw)}
    for name,wanted in index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded original member")
        body=read(BASIS/name);need(pin(body)==wanted,"every whole original source member "+name);inputs[str(BASIS/name)]=wanted
    proof_raw=read(HERE/"adapter-inverses.json");proof=json.loads(proof_raw)
    need(set(proof["files"])=={"adapt.py","run.py","source-check.py"},"all original consumer source inverses")
    for name,row in proof["files"].items():
        old=read(BASIS/name);new=read(HERE/name)
        need(pin(old)==row["original"] and pin(new)==row["effective"],"complete consumer inverse identity "+name)
        value=new.decode()
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"])==edit["count"],"whole consumer inverse cardinality "+name)
            value=value.replace(edit["after"],edit["before"])
        need(value.encode()==old,"every original consumer byte restored "+name)
    inputs[str(HERE/"adapter-inverses.json")]=pin(proof_raw)
    return inputs
def shared_actual_cold_admission(cfg):
    import types
    path=HERE/"image_admission.py";raw=read(path)
    module=types.ModuleType("int64_original94_complete_a38_image_admission");module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.admit(cfg,read,pin,need)
    result["inputs"][str(path)]=pin(raw)
    return result
def native_pair_admission(cfg):
    return """    need(pin(pair_raw)=="""+repr(cfg["paired_report"])+"""
         and pair['schema']=='heptatorch.original-native-block-current-source.r150.v1'
         and pair['status']=='PASS_COMPLETE_SOURCE_BOUND_PAIRED_NATIVE_PRODUCTS'
         and pair['functions']==count and pair['source']==pin(src) and pair['native']==pin(elf)
         and pair['partition_units']==29 and pair['product_count']==94
         and pair['complete_products_identical'] and pair['all_inputs_unchanged']
         and pair['complete_frozen_builder_copies'] and pair['complete_products_and_reports_reread_after_both_builds']
         and pair['original_native_block_unmodified'] and pair['source_report']=="""+repr(cfg["source_admission"])+""",
         'entire actual a38 paired cold predicates and fixed whole report')
    source_admission_raw=(a.build.parent/'composed/source-admission.json').read_bytes()
    source_admission=json.loads(source_admission_raw)
    need(pin(source_admission_raw)=="""+repr(cfg["source_admission"])+"""
         and source_admission['source']==pin(src) and source_admission['functions']==count
         and source_admission['whole_parent_inverse_exact'] and source_admission['whole_edit_roundtrip_exact']
         and source_admission['all3397_original_SSA_checks'] and source_admission['original_call_ABI_and_DAG_checked']
         and source_admission['original_dense_parser_checked'] and source_admission['all_inputs_unchanged']
         and source_admission['kernel_all170_admission_functions_unchanged']
         and source_admission['actual_kernel_both_admissions_dominate_first_allocation'],
         'complete current parent inverse and every original whole-source static gate')
"""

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
    ast.parse(current);compile(current,"<new3397-complete-producer>","exec")
    return current,dict(original=pin(original),derived=pin(current),edits=proof,whole_original_inverse=True)
def config_inputs(path,wanted_sha):
    raw=read(path);need(pin(raw)["sha256"]==wanted_sha,"complete immutable new-image config")
    cfg=json.loads(raw)
    need(cfg["schema"]=="heptatorch.int643397-complete-image-admission.v1" and cfg["functions"]==3397,"one explicit new3397 image scope")
    need(type(cfg["units_planned"]) is int and cfg["units_planned"]>0 and type(cfg["products_per_build"]) is int and cfg["products_per_build"]>0,"actual complete cold census")
    for name in ("source","image","build_report","paired_report"):
        value=cfg[name];need(set(value)=={"bytes","sha256"} and type(value["bytes"]) is int and value["bytes"]>0 and len(value["sha256"])==64 and set(value["sha256"])<=set("0123456789abcdef"),"whole actual identity "+name)
    build=Path(cfg["build_directory"]);pair_path=Path(cfg["paired_report_path"])
    need(build.is_absolute() and pair_path==build.parent/"report.json","original complete paired report position")
    need(Path(cfg["reference_directory"])==REFERENCE and cfg["reference_suite"]==SUITE,"same completed original92 reference, no new oracle")
    bodies={str(path):raw}
    for p,key in ((build/"runtime.hepta","source"),(build/"heptatorch","image"),(build/"build.json","build_report"),(pair_path,"paired_report"),(REFERENCE/"report.json","reference_suite")):
        data=read(p);need(pin(data)==cfg[key],"whole new image or original reference "+key);bodies[str(p)]=data
    report=json.loads(bodies[str(build/"build.json")]);paired=json.loads(bodies[str(pair_path)])
    need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["functions"]==3397 and report["units_planned"]==cfg["units_planned"]
         and report["source_sha256"]==cfg["source"]["sha256"] and report["native_sha256"]==cfg["image"]["sha256"]
         and not report["objects_reused"] and report["all_inputs_unchanged"],"actual complete new-image cold predicates")
    cold=shared_actual_cold_admission(cfg)
    need(cold["status"]=="PASS_SHARED_A38_ORIGINAL_COLD_READER_AND_BOTH94_PRODUCTS"
         and cold["source"]==cfg["source"] and cold["native"]==cfg["image"]
         and cold["complete_products_and_modes_identical"] and cold["all_inputs_unchanged"]
         and cold["original_shared_object_link_stack_process_predicates_executed"],
         "original paired, source-inverse, object, process, stack and whole94 product predicates through the established shared reader")
    matches=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",bodies[str(build/"runtime.hepta")].decode(),re.M))
    functions={m[1]:m[0] for m in matches};need(len(functions)==len(matches)==3397,"actual complete function census")
    contracts=json.loads(read(BASIS/"basis-native/basis/original-true-asstrided-contracts.json"))
    need(len(contracts)==10 and all(functions[name]==body for name,body in contracts.items()),"all ten original complete AsStrided and release contracts")
    return cfg,{**{p:pin(b) for p,b in bodies.items()},**cold['inputs']},cold
def derive_native(original,cfg):
    need(pin(original)==NATIVE_PRODUCER,"entire original v6 producer")
    changes=[
        (OLD_SOURCE,cfg["source"]["sha256"],1),
        (OLD_IMAGE,cfg["image"]["sha256"],1),
        ("count=2846 if a.baseline else 2856","count=2846 if a.baseline else 3397",1),
        ("build['units_planned']==55","build['units_planned']=="+str(cfg["units_planned"]),1),
        ('and build["units_planned"]==55','and build["units_planned"]=='+str(cfg["units_planned"]),1),
        ("original55-unit cold report","original"+str(cfg["units_planned"])+"-unit cold report",1),
        ("'2856 candidate.'","'3397 unified candidate.'",1),
        ("p.add_argument('--baseline',action='store_true');a=p.parse_args()","p.add_argument('--baseline',action='store_true');a=p.parse_args();need(not a.baseline,'new3397 only; no predecessor numerical replay')",1),
        ("# UInt64 is deliberately absent from original rank-N factory147. Use its\n    # actual low-rank factory97/query/release so the refusal is really matmul32.",
         "# UInt64 remains an explicit factory97-only refusal control. Its original\n    # complete helper never submits matmul32 and claims no native UInt64 Tensor.",1)
    ]
    changes.append(("    need(pair['functions']==count and pair['source']==pin(src) and pair['native_sha256']==pin(elf)['sha256']\n         and pair['complete_products_identical'] and pair['complete_parent_inverse'] and pair['all_inputs_unchanged'],\n         'entire actual original paired cold predicates')\n",native_pair_admission(cfg),1))
    return edit_all(original,changes)
def derive_strict(original,cfg):
    need(pin(original)==STRICT_PRODUCER,"entire original strict92 producer")
    changes=[
        ("BASIS=dict(bytes=15556,sha256='5392eb4c067a25ddb833ee7f3422c2003981b4df6971b6c2d5781708e718a5c4')",
         "BASIS=dict(bytes=15557,sha256='e04872db390baad23409e0d46f768206d318cc661b794018c2c8c39bfd4ef797')",1),
        (OLD_SOURCE,cfg["source"]["sha256"],1),
        (OLD_IMAGE,cfg["image"]["sha256"],1),
        ("functions=2856","functions=3397",1),
        ("int642856","int643397",2),
        ("Int642856","Int643397",1),
        ("int64-matmul2856","int64-matmul3397",2),
        ('build["units_planned"]==55','build["units_planned"]=='+str(cfg["units_planned"]),1)
    ]
    return edit_all(original,changes)
def materialize(cfg,out):
    out.mkdir(parents=True,exist_ok=False);proofs={}
    for section in ("native","pure","strict"):
        source=BASIS/("basis-"+section);target=out/(section+"-producer");target.mkdir()
        for p in sorted(source.rglob("*")):
            if p.is_file():
                q=target/p.relative_to(source);q.parent.mkdir(parents=True,exist_ok=True)
                with q.open("xb") as f:f.write(read(p))
    original_native=read(BASIS/"basis-native/prepare-v6.py").decode()
    original_strict=read(BASIS/"basis-strict/prepare.py").decode()
    native,proofs["native"]=derive_native(original_native,cfg);strict,proofs["strict"]=derive_strict(original_strict,cfg)
    for section,text in (("native",native),("strict",strict)):
        (out/(section+"-producer")/"prepare3397.py").write_text(text)
        save(out/(section+"-producer")/"image-adaptation-inverse.json",proofs[section])
    need(pin(read(out/"pure-producer/pure.py"))==PURE,"complete independent pure program unchanged")
    need(pin(read(out/"strict-producer/basis-typed2821-compare.py"))==STRICT_BASIS,"published complete strict basis including original trailing LF")
    need(pin(read(out/"native-producer/cases94-original.json"))==PLAN,"all exact94 literal bytes preserved")
    save(out/"binding.json",dict(schema="heptatorch.int643397-complete-suite-source-binding.v1",config=cfg,whole_producer_inverses=proofs,
        native_cases=94,forward_cases=80,matmul_refusals=11,UInt64_factory_only_controls=1,resource_controls=2,actual_reference_cases=92,
        actual_reference_rerun=False,pure_program_changed=False,old_v6_historical_outcome="unknown",old_2973_cloud_cold_outcome="unknown",
        current3397_numerical_executed=False,old_numeric_qualification_transferred=False))
    manifest={p.relative_to(out).as_posix():pin(read(p)) for p in sorted(out.rglob("*")) if p.is_file()}
    save(out/"prepared-source-index.json",dict(files=manifest))
    return proofs
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated adapter")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    inputs=package_inputs();cfg,external,cold=config_inputs(a.config,a.config_sha256);proofs=materialize(cfg,a.output)
    for path,wanted in {**inputs,**external}.items():need(pin(read(path))==wanted,"every entire source/build/reference input unchanged")
    report=dict(status="PASS_NEW3397_COMPLETE_SOURCE_ADAPTATION_ONLY",image=cfg,inputs={**inputs,**external},whole_producer_inverses=proofs,complete_current_cold_admission=cold,
                numerical_executed=False,Torch_executed=False,old_unknown_replayed=False,full_rewrite_complete=False)
    save(a.output/"source-admission.json",report)
    print(json.dumps(dict(status=report["status"],functions=3397,source=cfg["source"],native=cfg["image"],source_admission=pin(read(a.output/"source-admission.json")))),flush=True)
if __name__=="__main__":main()
