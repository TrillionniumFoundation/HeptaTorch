#!/usr/bin/env python3
"""Source-only preservation, immutable-reference and rejection checks; no native execution."""
import ast,base64,hashlib,importlib.util,json,shutil,subprocess,sys,tarfile,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_original76_gradfn_v1.verify_migration import verify
from common2019_original76_gradfn_v1.original_qualifier import verify_original_qualifier
sha=lambda value:hashlib.sha256(value).hexdigest()
def main():
    assert not sys.flags.optimize
    report=dict(status="RUNNING_SOURCE_ONLY",native_executed=False,runtime_qualified=False)
    report["migration"]=verify();report["original_qualifier"]=verify_original_qualifier()
    intent=json.loads((ROOT/"continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json").read_bytes())
    config=json.loads(intent["source_payloads"]["configuration.json"]["text"])
    wanted={r[k]["sha256"]:(r["name"],k,r[k]["bytes"]) for r in config["suites"] for k in ("reference","probe")}
    seen={};references={}
    with tarfile.open(ROOT/"validation/current-runtime76-reference/complete.tar.xz","r:xz") as archive:
        for member in archive:
            if not member.isfile():continue
            raw=archive.extractfile(member).read();digest=sha(raw)
            if digest in wanted:
                name,kind,size=wanted[digest]
                assert digest not in seen and len(raw)==size
                seen[digest]=dict(suite=name,kind=kind,bytes=size,member=member.name)
                if kind=="reference":references[name]=json.loads(raw)
    assert set(seen)==set(wanted)
    assert [len(references[name]["rows"]) for name in ("view26","scalar32","view14","input4")]==[26,32,14,4]
    report["original_references"]=[dict(name=r["name"],cases=len(references[r["name"]]["rows"]),
        events=sum(len(c["events"]) for c in references[r["name"]]["rows"]),
        reference=r["reference"]["sha256"],probe=r["probe"]["sha256"]) for r in config["suites"]]
    report["all_eight_reference_and_probe_bytes"]=sum(r["bytes"] for r in seen.values())
    report["archive_members_matched"]=seen
    report["python_sources"]={}
    for path in sorted(HERE.glob("*.py")):
        raw=path.read_bytes();ast.parse(raw,filename=str(path))
        report["python_sources"][str(path.relative_to(ROOT))]=dict(bytes=len(raw),sha256=sha(raw))
    helps=[]
    for name in ("run.py","qualify.py","suite.py"):
        process=subprocess.run([sys.executable,"-I","-S","-B",str(HERE/name),"--help"],
                               capture_output=True,timeout=60)
        assert process.returncode==0 and process.stderr==b""
        helps.append(dict(name=name,exit_code=process.returncode,stdout_bytes=len(process.stdout),
                          stdout_sha256=sha(process.stdout),stderr_bytes=0))
    report["actual_cli_help"]=helps
    from common2019_original76_gradfn_v1.observer_binding import load_adapter
    from common2019_original35_v1.binding import Inputs
    adapter=load_adapter(Inputs())
    originals={role:((ROOT/"tests/differentiable_view_native_review/replay_direct_view14.py").read_bytes() if role=="support"
        else intent["source_payloads"][name]["text"].encode()) for role,(name,pin,count) in adapter.PINS.items()}
    with tempfile.TemporaryDirectory(prefix="original76-gradfn-source-only-") as temp:
        paths,proof=adapter.prepare(originals,Path(temp)/"derived")
        assert proof["complete_original_file_inverse"] and proof["comparisons_and_expectations_byte_unchanged"]
        assert sum(e["count"] for r in proof["readers"].values() for e in r["edits"] if e["reason"]=="actual recorded grad_fn getter")==5
        report["existing_explicit_getter_derivation"]=proof
        rejects=[]
        for role in ("support","view14","scalar32"):
            actual=paths[role].read_bytes();bad=actual.replace(adapter.AFTER,adapter.BEFORE,1)
            rejected=False
            try:adapter.verify_generated(role,originals[role],bad,proof["readers"][role],proof["readers"]["support"]["derived_sha256"])
            except ValueError:rejected=True
            assert rejected
            rejects.append(dict(role=role,rejected_wrong_getter_mode=True,native_executed=False))
        report["actual_adapter_mutation_rejections"]=rejects

    manifest=json.loads((HERE/"migration.json").read_bytes())
    files=set(manifest["dependency_pins"])|{manifest["executed_path"],"tests/common2019_original76_gradfn_v1/migration.json",
                                        "tests/common2019_original76_gradfn_v1/verify_migration.py"}
    rejections=[]
    for label,relative,old,new in (
        ("changed original native timeout","tests/common2019_original76_gradfn_v1/run.py","timeout=7200","timeout=7201"),
        ("truncated complete build denominator","tests/common2019_original76_gradfn_v1/profile.py",'==117,"all117','==116,"all117'),
        ("changed immutable original wrapper","tests/current_runtime_legacy/run.py","timeout=7200","timeout=7201")):
        with tempfile.TemporaryDirectory(prefix="original76-source-mutant-") as tmp:
            base=Path(tmp)
            for name in files:
                target=base/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
            path=base/relative;text=path.read_text();assert text.count(old)==1
            path.write_text(text.replace(old,new,1))
            module_path=base/"tests/common2019_original76_gradfn_v1/verify_migration.py"
            spec=importlib.util.spec_from_file_location("original76_mutant",module_path)
            module=importlib.util.module_from_spec(spec);exec(compile(module_path.read_bytes(),str(module_path),"exec"),module.__dict__)
            rejected=False
            try:module.verify()
            except AssertionError:rejected=True
            assert rejected,label
            rejections.append(dict(name=label,rejected=True,native_executed=False))
    report["actual_source_mutation_rejections"]=rejections
    report.update(status="PASS_SOURCE_ONLY_ORIGINAL76_EXPLICIT_GRADFN_PRESERVATION",whole_wrapper_inverse_exact=True,
        complete_original_qualifier_inverse_exact=True,original_case_reader_transport_calls_modified=True,original_numeric_predicates_modified=False,
        complete_build_artifacts=117,expected_cases=76,source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
        native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
        full_pytorch_rewrite_complete=False)
    print(json.dumps(report,sort_keys=True,indent=2))
if __name__=="__main__":main()
