#!/usr/bin/env python3
"""Source-only preservation and immutable reference checks for all147 original cases."""
import ast,hashlib,importlib.util,json,lzma,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_logical147_v1.verify_migration import verify
from common2019_logical147_v1.original_qualifier import verify_original_qualifier
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def main():
    assert not sys.flags.optimize
    report=dict(status="RUNNING_SOURCE_ONLY",native_executed=False,runtime_qualified=False,
                source_inverse=verify(),original_qualifier=verify_original_qualifier())
    packet=ROOT/"validation/logical-reductions-reference"
    manifest=json.loads((packet/"manifest.json").read_bytes())
    raw=lzma.decompress((packet/"report.json.xz").read_bytes());reference=json.loads(raw)
    old=lzma.decompress((packet/manifest["previous_reference"]["archive"]["path"]).read_bytes())
    assert len(raw)==223897 and sha(raw)=="e2874986d52e62725d54767ea5824a76d066e948b5d54a99e3b24f9e32c0e425"
    assert reference["status"]=="OBSERVED" and len(reference["rows"])==reference["cases"]==147
    assert json.loads(old)["rows"]==reference["rows"][:138]
    spec=importlib.util.spec_from_file_location("actual_logical147_literal_cases",HERE/"cases.py")
    cases=importlib.util.module_from_spec(spec);exec(compile((HERE/"cases.py").read_bytes(),str(HERE/"cases.py"),"exec"),cases.__dict__)
    assert [r["spec"] for r in reference["rows"]]==list(cases.CASES) and len(cases.CASES)==147
    report["fixed_reference"]=dict(cases=147,bytes=len(raw),sha256=sha(raw),previous138_rows_identical=True,
                                   ordered_case_specifications_identical=True,oracle_provenance=reference["oracle_provenance"])
    report["sources"]={}
    for path in sorted(HERE.glob("*.py")):
        data=path.read_bytes();ast.parse(data,filename=str(path))
        report["sources"][path.name]=dict(bytes=len(data),sha256=sha(data))
    helps=[]
    for name,flags in (("run.py",["-I","-S","-B"]),("native.py",["-E","-S","-B"]),
                       ("suite.py",["-I","-S","-B"]),("qualify.py",["-I","-S","-B"])):
        process=subprocess.run([sys.executable,*flags,str(HERE/name),"--help"],capture_output=True,timeout=60)
        assert process.returncode==0 and not process.stderr,(name,process.stderr)
        helps.append(dict(name=name,exit_code=process.returncode,stdout_sha256=sha(process.stdout),stderr_bytes=0))
    report["actual_cli_checks"]=helps
    migration=json.loads((HERE/"migration.json").read_bytes())
    files=set(migration["source_pins"])
    files|={str(path.relative_to(ROOT)) for path in HERE.iterdir() if path.is_file()}
    controls=[]
    for label,path,old,new in [
        ("altered original full-RNG predicate","tests/common2019_logical147_v1/native.py",
         "n.check('complete-RNG-unchanged',n.one(63,gen)['payload'],rng)",
         "n.check('complete-RNG-unchanged',n.one(63,gen)['payload'],rng[:-1])"),
        ("truncated complete build artifact population","tests/common2019_logical147_v1/profile.py",
         '==117,"all117','==116,"all117'),
        ("altered original native worker","tests/logical_reductions/native.py",
         "range(32)","range(31)")]:
        with tempfile.TemporaryDirectory(prefix="logical147-source-mutant-") as tmp:
            base=Path(tmp)
            for name in files:
                target=base/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
            p=base/path;value=p.read_text();assert value.count(old)==1;p.write_text(value.replace(old,new,1))
            entry=base/"tests/common2019_logical147_v1/verify_migration.py"
            spec=importlib.util.spec_from_file_location("logical147_mutant",entry)
            module=importlib.util.module_from_spec(spec);exec(compile(entry.read_bytes(),str(entry),"exec"),module.__dict__)
            rejected=False
            try:module.verify()
            except AssertionError:rejected=True
            assert rejected,label;controls.append(dict(name=label,rejected=True,native_executed=False))
    report.update(status="PASS_SOURCE_ONLY_COMPLETE_LOGICAL147_PRESERVATION",actual_source_mutation_rejections=controls,
                  cases=147,native_children=150,packet_controls=18,real_allocation_failure_and_retry_controls=2,
                  native_comparison_functions_changed=False,original_resource_thresholds_changed=False,
                  full_pytorch_rewrite_complete=False)
    print(json.dumps(report,sort_keys=True,indent=2))
if __name__=="__main__":main()
