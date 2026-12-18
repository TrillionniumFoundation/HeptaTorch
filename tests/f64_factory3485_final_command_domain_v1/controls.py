"""Exercise the assembled source reader's fixed inputs and physical custody."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import traceback
import types

def need(ok,message):
    if not ok:raise ValueError("final command controls: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def load(path,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer","source","canonical","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated -I -S -B")
    need(not a.output.exists(),"new controls output")
    prod=load(a.producer,"_final_domain_controls_original")
    paths=prod.source_paths()
    before={str(q):prod.snapshot(q) for q in [a.source,a.canonical,*paths]}
    source=a.source.read_bytes();canonical=a.canonical.read_bytes()
    a.output.mkdir(parents=True)
    def prepare(name):
        root=a.output/name;root.mkdir()
        for origin in paths:
            target=root/origin.relative_to(a.producer.parent)
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(origin.read_bytes());target.chmod(0o644)
            need(target.read_bytes()==origin.read_bytes() and target.stat().st_ino!=origin.stat().st_ino,"independent complete reader copies")
        return root,load(root/a.producer.name,"_final_controls_"+name)
    positive,m=prepare("positive")
    records=[m.snapshot(q) for q in m.source_paths()]
    need(len(records)==22 and len(m.readers())==6,"entire copied package and its six actual reader modules")
    results=[]
    for name in ("changed_candidate","truncated_candidate","changed_canonical","swapped_sources",
                 "changed_helper","changed_manifest","hardlinked_helper","symlinked_helper","missing_helper","replaced_file_after_binding"):
        root,m=prepare(name);s,c=source,canonical
        helper=root/"deps/original/bounded_guard.py"
        before_body=helper.read_bytes()
        if name=="changed_candidate":s=source[:-1]+b" "
        elif name=="truncated_candidate":s=source[:-1]
        elif name=="changed_canonical":c=canonical+b"\n"
        elif name=="swapped_sources":s,c=canonical,source
        elif name=="changed_helper":helper.write_bytes(before_body+b"\n")
        elif name=="changed_manifest":
            path=root/"inputs.json";raw=json.loads(path.read_bytes());raw["files"].pop("deps/original/bounded_guard.py");path.write_bytes(encoded(raw))
        elif name=="hardlinked_helper":os.link(helper,root/"additional-link")
        elif name=="symlinked_helper":
            old=root/"stored-helper.py";helper.rename(old);helper.symlink_to(old)
        elif name=="missing_helper":helper.unlink()
        prior=None
        if name=="replaced_file_after_binding":
            prior=m.snapshot(helper);temp=helper.with_name("replacement.py");temp.write_bytes(before_body);temp.chmod(0o644);temp.replace(helper)
        try:
            if name in ("changed_candidate","truncated_candidate","changed_canonical","swapped_sources"):m.prove(s,c)
            elif name=="replaced_file_after_binding":m.need(prior==m.snapshot(helper),"all entire source and reader inputs unchanged")
            else:
                for q in m.source_paths():m.snapshot(q)
        except (ValueError,FileNotFoundError) as exc:
            results.append(dict(name=name,rejected=True,error_type=type(exc).__name__,error=str(exc),
                full_traceback=traceback.format_exc(),source_sha256=sha(s),canonical_sha256=sha(c)))
        else:raise AssertionError("mutated composed admission accepted: "+name)
    after={str(q):prod.snapshot(q) for q in [a.source,a.canonical,*paths]}
    need(before==after and len(results)==10,"all shared complete inputs unchanged and all ten controls executed")
    report=dict(schema="heptatorch.final3485.command-input-controls.v1",
        status="PASS_COMPOSED_INPUT_CUSTODY_CONTROLS_ONLY",positive_custody=1,rejected=len(results),
        positive_complete_copied_inputs=records,complete_refusals=results,
        whole_inputs_before=before,whole_inputs_after=after,all_shared_inputs_unchanged=True,
        complete_domain_execution_is_in_separate_production_run=True,
        native_executed=False,Torch_executed=False,full_original35_qualified=False)
    (a.output/"report.json").write_bytes(encoded(report))
    need((a.output/"report.json").read_bytes()==encoded(report),"complete report readback")
    print(json.dumps(dict(status=report["status"],positive_custody=1,rejected=10,
        report_sha256=sha(encoded(report)),report_bytes=len(encoded(report))),sort_keys=True))
if __name__=="__main__":main()
