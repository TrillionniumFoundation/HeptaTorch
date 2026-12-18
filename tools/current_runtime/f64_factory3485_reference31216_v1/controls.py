#!/usr/bin/env python3
"""Finite source and physical-input controls; never installs or imports Torch."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, sys, traceback
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated controls")
    a.output.mkdir(parents=True,exist_ok=False)
    source=load(HERE/"source.py","reference_installer_source_controls")
    prepare=load(HERE/"prepare.py","reference_installer_physical_controls")
    raw=(HERE/"basis-environment.py").read_bytes();candidate,proof=source.transform(raw)
    need(source.inverse(candidate)[0]==raw,"complete original forward and inverse")
    lock,records=prepare.inputs();need(len(prepare.source_paths())==14,"all14 actual source files")
    rows=[]
    def refuse(name,call):
        try:call()
        except Exception as error:rows.append(dict(name=name,rejected=True,error=repr(error),traceback=traceback.format_exc()))
        else:raise AssertionError("required refusal missing: "+name)
    refuse("changed original installer",lambda:source.transform(raw+b"\n"))
    for i,(old,new) in enumerate(source.REPLACEMENTS):
        refuse("each whole replacement remains mandatory "+str(i),lambda old=old,new=new:source.inverse(candidate.replace(new.encode(),old.encode(),1)))
    mutations=[
       (b'"--require-hashes"',b'"--no-deps"'),
       (b'"processes/07-actual-import",300',b'"processes/07-actual-import",301'),
       (b'"processes/02-wheel",1800',b'"processes/02-wheel",1801'),
       (b'and not timed_out',b'or not timed_out'),
       (b'and (allow_stderr or not stderr)',b''),
       (b'prefix=a.prefix.absolute()',b'prefix=a.prefix.resolve()'),
       (b'0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',b'0'*64),
       (b'DEPENDENCIES="e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"',b'DEPENDENCIES="' + b'1'*64 + b'"'),
    ]
    for i,(old,new) in enumerate(mutations):
        need(old in candidate,"meaningful actual original mutation site")
        refuse("original argv budget stream or fixed dependency changed "+str(i),lambda old=old,new=new:source.inverse(candidate.replace(old,new,1)))
    sample=a.output/"sample";prepare.write(sample,b"unchanged original bytes")
    link=a.output/"symbolic";link.symlink_to(sample)
    refuse("symbolic input refused",lambda:prepare.read(link))
    hard=a.output/"hardlink";os.link(sample,hard)
    refuse("hardlinked input refused",lambda:prepare.read(hard));hard.unlink()
    refuse("create-only output refused",lambda:prepare.write(sample,b"replacement"))
    for path,record in records.items():need(prepare.read(Path(path))[1]==record,"all actual fixed source inputs unchanged")
    need(len(rows)==15 and all(x["rejected"] for x in rows),"all15 required refusals")
    need(not any(n=="torch" or n.startswith("torch.") for n in sys.modules),"no Torch import")
    report=dict(schema="heptatorch.reference31216.source-controls.v1",
        status="PASS_COMPLETE_INSTALLER_SOURCE_AND_FINITE_PHYSICAL_CONTROLS_ONLY",
        positive_complete_source_forward_and_inverse=1,complete_source_inputs=14,
        refusals=rows,required_refusals=15,source_proof=proof,inputs=records,
        actual_reference_installation_executed=False,Torch_executed=False,native_HIA_executed=False,
        original35_executed=False,numerical_qualification_transferred=False)
    prepare.save(a.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],positive=1,required_refusals=len(rows)),sort_keys=True))
if __name__=="__main__":main()
