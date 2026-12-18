#!/usr/bin/env python3
"""Source-only admission for corrected160 complete physical readers."""
import argparse, ast, collections, hashlib, json, pathlib, re, runpy, sys, textwrap

def need(value, message):
    if not value: raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def definitions(raw):
    text=raw.decode()
    return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def guards(raw):
    tree=ast.parse(raw)
    return [n for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="need"]

def guard_map(raw):
    out=collections.defaultdict(list)
    for n in guards(raw):
        need(len(n.args)==2, "complete physical guard arguments")
        message = n.args[1].value if isinstance(n.args[1],ast.Constant) and isinstance(n.args[1].value,str) else "$AST:" + ast.dump(n.args[1],include_attributes=False)
        out[message].append(ast.dump(n.args[0],include_attributes=False))
    return dict(out)

def inverse(row, original, actual):
    need(pin(original)==row["original"] and pin(actual)==row["derived"],"complete source pins")
    need(original==row["whole_original_source"].encode(),"complete immediate ancestor bytes")
    text=original.decode()
    for edit in row["edits"]:
        need(type(edit["count"]) is int and edit["count"]>0 and text.count(edit["before"])==edit["count"],"exact forward edit domain")
        text=text.replace(edit["before"],edit["after"])
    need(text.encode()==actual,"whole source forward exact")
    for edit in reversed(row["edits"]):
        need(text.count(edit["after"])==edit["count"],"exact inverse edit domain")
        text=text.replace(edit["after"],edit["before"])
    need(text.encode()==original,"whole source inverse exact")

def run(root, output, cfg):
    before={}
    for relative, expected in cfg["inputs"].items():
        raw=(root/relative).read_bytes()
        need(pin(raw)==expected,"whole frozen source input "+relative)
        before[relative]=raw
    need(pin(pathlib.Path(__file__).read_bytes())==cfg["admitter"],"whole new admitter pin")
    audit={"process_attempts":0,"network_attempts":0,"torch_import_attempts":0}
    def hook(event,args):
        if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.exec","os.posix_spawn"):
            audit["process_attempts"]+=1; raise RuntimeError("source-only admission denies process execution")
        if event in ("socket.__new__","socket.connect","socket.bind","socket.getaddrinfo"):
            audit["network_attempts"]+=1; raise RuntimeError("source-only admission denies network")
        if event=="import" and args and str(args[0]).split(".")[0]=="torch":
            audit["torch_import_attempts"]+=1; raise RuntimeError("source-only admission denies Torch")
    sys.addaudithook(hook)
    output.mkdir(parents=True,exist_ok=False)
    parent_output=output/"typed-parent-gate"
    parent_output.mkdir()
    module=runpy.run_path(str(root/"run_typed.py"),run_name="heptatorch_frozen_typed_source_only")
    typed=module["source_admission"](root,parent_output)
    need(typed["status"]=="PASS_CORRECTED160_COMPLETE_PARENT_AND_DIRECT_READER_SOURCE_INVERSES",
         "actual original parent and current typed source gates")
    need(pin((parent_output/"original-parent-admission.json").read_bytes())==cfg["original_parent_report"],
         "actual complete original80 source result unchanged")

    ledger=json.loads(before["reader/whole-physical-inverses.json"])
    need(set(ledger["module_inverses"])=={"join_reports.py","restore_reports.py","exact_json.py","physical_owner.py","verify_physical.py"},
         "complete five-module inverse census")
    rows={}
    for name,row in ledger["module_inverses"].items():
        original=before["parent/reader/"+name]
        actual=before["reader/"+name]
        inverse(row,original,actual)
        ast.parse(original);ast.parse(actual)
        rows[name]={"original":pin(original),"derived":pin(actual),"edits":len(row["edits"]),
                    "whole_source_inverse_exact":True,"whole_source_forward_exact":True}
    old_owner=before["parent/reader/physical_owner.py"]
    new_owner=before["reader/physical_owner.py"]
    old_defs,new_defs=definitions(old_owner),definitions(new_owner)
    need(set(old_defs)==set(new_defs),"same physical module function/class census")
    unchanged_owner={}
    for name in old_defs:
        if name!="join_reference_events":
            need(old_defs[name]==new_defs[name],"whole original Owner/physical function "+name)
            unchanged_owner[name]=pin(old_defs[name].encode())
    old_join,new_join=old_defs["join_reference_events"].encode(),new_defs["join_reference_events"].encode()
    old_guard=guard_map(old_join);new_guard=guard_map(new_join)
    changed_message="physical division kind and both complete parent edges"
    effective_message="physical declared add/sub kind and both complete parent edges"
    added_messages={"closed actual add/sub160 operation population",
                    "only the complete checked released constant loses its old reference mapping"}
    need(changed_message in old_guard and effective_message in new_guard,"explicit operation guard adaptation")
    for message,values in old_guard.items():
        if message!=changed_message:
            need(new_guard.get(message)==values,"original complete physical guard retained: "+message)
    old_call=[n for n in guards(old_join) if isinstance(n.args[1],ast.Constant) and n.args[1].value==changed_message]
    need(len(old_call)==1,"one old operation guard")
    old_call_text=ast.get_source_segment(old_join.decode(),old_call[0])
    adapted=old_call_text.replace("target[5] == 4","target[5] == sample[\"operation_selector\"]").replace(changed_message,effective_message)
    need(guard_map(adapted.encode())[effective_message]==new_guard[effective_message],"only declared kind changes inside old full edge predicate")
    need(set(new_guard)-set(old_guard)==added_messages|{effective_message}
         and set(old_guard)-set(new_guard)=={changed_message},"exact two additional physical guard domains")
    need(len(guards(old_join))==29 and len(guards(new_join))==31,"all29 original join-function guards plus2 new")
    need(len(guards(old_owner))==71 and len(guards(new_owner))==73,"whole module71 original guards plus2 new")
    owner_edits=ledger["module_inverses"]["physical_owner.py"]["edits"]
    retirement=owner_edits[1]
    need("del by_identity[identity]" in retirement["after"] and "del expected" not in retirement["after"],"only retired reference association removed")
    need('if by_identity.get(identity) == name:' in retirement["after"],"never remove a newer gradient's reused reference identity")
    need('if event["after"][role] is None:' in retirement["after"]
         and 'need(name in absent_after,' in retirement["after"],"retirement only after complete admitted None/released-constant path")

    old_verify=before["parent/reader/verify_physical.py"]
    new_verify=before["reader/verify_physical.py"]
    old_vdefs,new_vdefs=definitions(old_verify),definitions(new_verify)
    need(set(old_vdefs)==set(new_vdefs),"same full physical verifier function census")
    unchanged_verify={}
    for name in old_vdefs:
        if name!="verify":
            need(old_vdefs[name]==new_vdefs[name],"whole original verifier helper "+name)
            unchanged_verify[name]=pin(old_vdefs[name].encode())
    edits=ledger["module_inverses"]["verify_physical.py"]["edits"]
    stream=[e for e in edits if e["before"].startswith("    decoder = zlib.decompressobj")]
    need(len(stream)==1,"one complete decompression/iteration block adaptation")
    stream=stream[0]
    intermediate=old_verify.decode()
    for edit in edits:
        if edit is not stream:
            need(intermediate.count(edit["before"])==edit["count"],"exact metadata substitution outside archive block")
            intermediate=intermediate.replace(edit["before"],edit["after"])
    need(intermediate.count(stream["before"])==1 and new_verify.decode().count(stream["after"])==1,"one entire old/new archive block")
    sentinel="    pass  # complete archive block compared separately\n"
    need(intermediate.replace(stream["before"],sentinel)==new_verify.decode().replace(stream["after"],sentinel),
         "whole source outside streaming block retains every original statement after exact declared metadata adaptation")
    old_block=guard_map(textwrap.dedent(stream["before"]).encode())
    new_block=guard_map(textwrap.dedent(stream["after"]).encode())
    changed_archive={"complete exact tar block extent","complete zero-filled tar terminal blocks"}
    for message,conditions in old_block.items():
        if message not in changed_archive:
            need(new_block.get(message)==conditions,"whole original archive guard retained "+message)
    need(set(new_block)-set(old_block)=={"complete exact tar stream extent bound",
             "complete gzip stream makes progress to original EOF","complete original raw tar SHA256"},
         "exact three stronger stream guards")
    need(set(old_block)<=set(new_block),"no original archive guard message omitted")
    old_member=re.search(r"        for member in archive:\n(.*?)        need\(archive_raw\[last_end:\]",stream["before"],re.S).group(1)
    new_member=re.search(r"            for member in archive:\n(.*?)            archive_raw.seek\(last_end\)",stream["after"],re.S).group(1)
    need(textwrap.dedent(old_member)==textwrap.dedent(new_member),"entire original per-member loop body remains byte-identical after indentation")
    need(len(guards(old_verify))==89 and len(guards(new_verify))==92,"all89 original verifier guards plus3 stream checks")
    need(before["reader/control_frames.py"]==before["parent/reader/control_frames.py"]
         ==before["parent/basis/control_frames.py"],"whole original8039-byte frame/refusal predicates unchanged")
    archive=json.loads(before["inputs/complete-archive-report.json"])
    need(archive["original_runtime_job"]=="1a28a90fd62-774e-624e" and archive["status"]=="PASS_COMPLETE_EXISTING160_ARTIFACTS_AND_LOSSLESS_GZIP_ONLY",
         "complete actual corrected160 existing-only archive record")
    need(archive["artifact_files"]==11348 and archive["artifact_bytes"]==413211294
         and archive["unique_owner_files"]==3452 and archive["logical_owner_bytes"]==2238272448
         and archive["individual_reports"]==320,"new physical populations come from full actual transport report")
    need(archive["uncompressed_tar"]==dict(bytes=425328640,sha256="3be71b3cf3968b519f35d2b831fb400d0476e2512b3254e2b87bc139149efd34")
         and archive["archive"]==dict(bytes=22916056,sha256="9aeffc95a3ffcc31cd6fe89b0efb8a2020609a41e338b7d04f05e1e593f52a3c"),"full original gzip and raw tar identities")
    need(archive["manifest"]==dict(bytes=3105416,sha256="4ab29cae80432809f817940dee8a7a40bfff74727c96fa32812191a42845831b"),"complete actual manifest binding")
    report={
        "status":"PASS_CORRECTED160_COMPLETE_PHYSICAL_READER_SOURCE_ADMISSION",
        "original_parent_and_typed_source_gate_actually_executed":True,
        "typed_source_admission":pin((parent_output/"source-admission.json").read_bytes()),
        "complete_original_parent_admission":pin((parent_output/"original-parent-admission.json").read_bytes()),
        "module_whole_inverses":rows,"whole_unchanged_owner_functions":unchanged_owner,
        "whole_unchanged_verifier_functions":unchanged_verify,
        "whole_control_frames":pin(before["reader/control_frames.py"]),
        "original_join_guard_calls":29,"new_join_guard_calls":31,
        "original_physical_module_guard_calls":71,"new_physical_module_guard_calls":73,
        "original_verifier_guard_calls":89,"new_verifier_guard_calls":92,
        "retirement_only_of_ended_reference_association":True,
        "complete_expected_physical_snapshot_retained":True,
        "original_per_tar_member_loop_preserved":True,
        "archive_block":{"original":pin(stream["before"].encode()),"derived":pin(stream["after"].encode()),
                         "all_original_guard_messages_preserved":True,"added_checks":3},
        "complete_actual_archive_report":pin(before["inputs/complete-archive-report.json"]),
        "physical_data_join_executed":False,"runtime_qualification_claimed":False,
        "native_Torch_or_observer_executed":False,"audit":audit,
        "input_pins":{k:pin(v) for k,v in before.items()}}
    for relative,raw in before.items():
        need((root/relative).read_bytes()==raw,"whole source input unchanged after admission")
    (output/"report.json").write_bytes(encoded(report))
    print(json.dumps({k:report[k] for k in ("status","original_join_guard_calls","new_join_guard_calls",
          "original_verifier_guard_calls","new_verifier_guard_calls","physical_data_join_executed","audit")},sort_keys=True))
    return report

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",required=True);ap.add_argument("--sha256",required=True)
    args=ap.parse_args();path=pathlib.Path(args.config)
    raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==args.sha256,"complete config SHA")
    cfg=json.loads(raw);run(pathlib.Path(cfg["root"]),pathlib.Path(cfg["output"]),cfg)

if __name__=="__main__":
    main()
