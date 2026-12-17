#!/usr/bin/env python3
import hashlib,json,re
from pathlib import Path
R=Path('/workspace/scratch/26f138161a0c/HeptaTorch-clone-view100-empty-version-fix-v1')
P=Path('/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/source2774-v3/paired-build-derived.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
raw=P.read_bytes();need(pin(raw)['sha256']=='6dc72f823a9e29af2f203bb121e55c4203940671b8ffe5e649ec712ab268d305','whole original v12 paired builder')
old=raw.decode();current=old;edits=[]
def edit(a,b,count=1):
 global current
 need(current.count(a)==count and b not in current,'complete builder source edit')
 current=current.replace(a,b);edits.append(dict(before=a,after=b,count=count))
edit('ROOT = RETAIN_BUILD_PROJECT.resolve(strict=True)\nCURRENT = ROOT / "tools/current_runtime"',
     'ROOT = None\nCURRENT = None')
edit('PARENT_SHA = "012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27"',
     'PARENT_SHA = "2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"')
edit('def main():\n    parser = argparse.ArgumentParser(description=__doc__)',
     'def main():\n    global ROOT, CURRENT\n    verify_source()\n    parser = argparse.ArgumentParser(description=__doc__)\n    parser.add_argument("--project",type=Path,required=True)')
edit('    args = parser.parse_args()\n    need(__debug__',
     '    args = parser.parse_args()\n    ROOT=args.project.resolve(strict=True)\n    CURRENT=ROOT/"tools/current_runtime"\n    need(__debug__')
edit('"build_derivation": CLONE_BUILD_DERIVATION,',
     '"build_derivation": json.loads(read(HERE/"paired-source-inverse.json")),')
edit('"parent_mode": "provided_exact_2748" if args.parent else "reconstructed_and_cold_built_2743",',
     '"parent_mode": "provided_exact_2774_v12",\n        "new_leaf_gradient_version_successor": True,')
edit('        bind(CLONE_BUILD_ORIGINAL, CLONE_BUILD_ORIGINAL_SHA)',
     '        bind(HERE/"basis-v12-paired-build.py","6dc72f823a9e29af2f203bb121e55c4203940671b8ffe5e649ec712ab268d305")')
edit('        need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 2748, "complete 2748 parent function census")\n        report["parent"] = {"path": str(parent), **identity(parent), "functions": 2748}',
     '        need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 2774, "complete exact v12 2774 parent function census")\n        report["parent"] = {"path": str(parent), **identity(parent), "functions": 2774}')
edit('        admission = child("compose", output / "composed/source-admission.json",\n                          "PASS_COMPLETE_SOURCE_INVERSE")',
     '        admission = child("compose", output / "composed/source-inverse.json",\n                          "PASS_COMPLETE_SOURCE_INVERSE_ONLY")')
edit('        need(admission["complete_parent_inverse"] and admission["parent"]["sha256"] == PARENT_SHA\n             and admission["source"] == source and admission["functions"] == count and count == 2774,\n             "complete triangular source and whole fixed parent inverse")',
     '        need(admission["parent"]["sha256"] == PARENT_SHA and\n             {k:admission["derived"][k] for k in ("bytes","sha256")} == source and count == 2774 and\n             admission["all2774_function_names_unchanged"] is True and admission["unchanged_function_count"] == 2773 and\n             admission["function"] == "cloneview2748_chain_backward",\n             "whole exact v12 source inverse and single-function empty-gradient successor")')
edit('            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)',
     '            row.update(pid=process.pid, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)')
verify="""def verify_source():
    basis=read(HERE/"basis-v12-paired-build.py")
    proof=json.loads(read(HERE/"paired-source-inverse.json"))
    need(dict(bytes=len(basis),sha256=hashlib.sha256(basis).hexdigest())=={k:proof["basis"][k] for k in ("bytes","sha256")},"whole original v12 paired builder")
    new=basis.decode()
    for edit in proof["edits"]:
        need(new.count(edit["before"])==edit["count"],"counted paired forward edit")
        new=new.replace(edit["before"],edit["after"])
    current=read(__file__)
    need(new.encode()==current,"whole current paired source equals explicit derivation")
    back=new
    for edit in reversed(proof["edits"]):
        need(back.count(edit["after"])==edit["count"],"counted paired reverse edit")
        back=back.replace(edit["after"],edit["before"])
    need(back.encode()==basis,"complete prior build predicates recovered")
    expected=json.loads(read(HERE/"producer-manifest.json"))
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(expected["files"])|{"producer-manifest.json"},"all and only frozen paired producer")
    for name,pin in expected["files"].items():
        b=read(HERE/name)
        need(identity(HERE/name)=={k:pin[k] for k in ("bytes","sha256")} and
             hashlib.sha1(("blob "+str(len(b))+"\\\\0").encode()+b).hexdigest()==pin["blob"],"entire frozen paired producer bytes and Git identity")


"""
verify=verify.replace('"\\\\0"','"\\0"')
edit('if __name__ == "__main__":\n    main()\n',verify+'if __name__ == "__main__":\n    main()\n')
back=current
for e in reversed(edits):
 need(back.count(e['after'])==e['count'],'complete inverse count')
 back=back.replace(e['after'],e['before'])
need(back==old,'whole paired source inverse')
out=R/'builder-source-v2';out.mkdir(exist_ok=False)
files={'basis-v12-paired-build.py':raw,'paired.py':current.encode(),'compose.py':(R/'derive-v2.py').read_bytes()}
proof=dict(schema='heptatorch.clone-view-empty-version.paired-source-inverse.v1',basis=pin(raw),derived=pin(current.encode()),edits=edits,
 only_runtime_change='one bounded empty-output chain leaf-gradient version bump',
 all_original53_units_and166_products_per_cold_required=True,original_all_inputs_unchanged_and_product_equality_predicates_retained=True,
 original_process_streams_and_timeouts_retained=True,real_child_pids_added_to_receipts=True)
files['paired-source-inverse.json']=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()
for n,b in files.items():(out/n).write_bytes(b)
manifest=dict(schema='heptatorch.empty-version.paired-producer-manifest.v1',files={n:pin(b) for n,b in sorted(files.items())})
(out/'producer-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE_PAIRED_SOURCE_INVERSE_ONLY',files=len(files)+1,paired=pin(current.encode()),manifest=pin((out/'producer-manifest.json').read_bytes())),sort_keys=True))
