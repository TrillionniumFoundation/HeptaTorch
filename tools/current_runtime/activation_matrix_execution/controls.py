#!/usr/bin/env python3
"""Actual pure execution-spec and terminal-census corruption controls."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-supervisor-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    path=HERE/"run.py"
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.expected_supervisor_sha256:
        raise ValueError("complete supervisor source pin")
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize):raise ValueError("stdlib-only source controls")
    modspec=importlib.util.spec_from_file_location("activation_supervisor_controls",path)
    m=importlib.util.module_from_spec(modspec)
    sys.modules[modspec.name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    output=args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    future=output/"never-executed-worker"
    role=lambda p:dict(path=p,sha256="a"*64)
    primary=role("tools/current_runtime/example/qualify.py")
    pair=[dict(directory=str(output/("native-"+str(i))),sha256=str(i)*64) for i in (1,2)]
    argv=["/usr/bin/python3","-I","-B",str(m.ROOT/primary["path"]),
        "--build",pair[0]["directory"],"--second-build",pair[1]["directory"],
        "--expected-first-build-sha256",pair[0]["sha256"],
        "--expected-second-build-sha256",pair[1]["sha256"],
        "--expected-qualifier-sha256",primary["sha256"],
        "--output",str(future/"qualification"),"--oracle-lock",str(output/"oracle.lock")]
    base=dict(schema=m.SPEC_SCHEMA,label="pure-source-control",kind="main",argv=argv,
        environment=dict(m.CLEAN,TORCHINDUCTOR_CACHE_DIR=str(future/"qualification/torchinductor-cache")),
        timeout_seconds=60,qualifier=primary,qualifier_sha_argument="--expected-qualifier-sha256",
        source_callback=role("tools/current_runtime/example/project.py"),
        preload_sources=[role("tools/current_runtime/example/cases.py")],additional_sources=[],
        builds=pair,source_sha256="b"*64,native_sha256="c"*64,functions=1015,
        expected_report_fields=dict(schema="example.v1",status="PASS_EXAMPLE"))
    m.validate_spec(base,future)
    mutations=[]
    def add(name,fn):
        damaged=copy.deepcopy(base);fn(damaged);mutations.append((name,damaged))
    add("missing-schema",lambda x:x.pop("schema"))
    add("extra-field",lambda x:x.update(unbound=True))
    add("unknown-kind",lambda x:x.update(kind="unqualified"))
    add("negative-function-count",lambda x:x.update(functions=-1))
    add("boolean-function-count",lambda x:x.update(functions=True))
    add("wrong-source-digest",lambda x:x.update(source_sha256="wrong"))
    add("uppercase-native-digest",lambda x:x.update(native_sha256="C"*64))
    add("empty-label",lambda x:x.update(label=""))
    add("zero-timeout",lambda x:x.update(timeout_seconds=0))
    add("boolean-timeout",lambda x:x.update(timeout_seconds=True))
    add("unbounded-timeout",lambda x:x.update(timeout_seconds=172801))
    add("nonisolated-child",lambda x:x["argv"].__setitem__(1,"-s"))
    add("bytecode-enabled-child",lambda x:x["argv"].__setitem__(2,"-S"))
    add("different-child-script",lambda x:x["argv"].__setitem__(3,"/tmp/other-script.py"))
    add("wrong-self-source-pin",lambda x:x["argv"].__setitem__(x["argv"].index("--expected-qualifier-sha256")+1,"d"*64))
    add("repeated-output-flag",lambda x:x["argv"].extend(["--output",str(future/"qualification")]))
    add("different-evidence-directory",lambda x:x["argv"].__setitem__(x["argv"].index("--output")+1,str(output/"other")))
    add("relative-oracle-lock",lambda x:x["argv"].__setitem__(x["argv"].index("--oracle-lock")+1,"oracle.lock"))
    add("single-build",lambda x:x["builds"].pop())
    add("duplicate-cold-build",lambda x:x["builds"][1].update(directory=x["builds"][0]["directory"]))
    add("wrong-first-build-receipt",lambda x:x["builds"][0].update(sha256="d"*64))
    add("relative-build-directory",lambda x:x["builds"][0].update(directory="native"))
    add("source-parent-traversal",lambda x:x["source_callback"].update(path="../project.py"))
    add("absolute-source-role",lambda x:x["source_callback"].update(path="/tmp/project.py"))
    add("duplicate-explicit-source-role",lambda x:x["preload_sources"].append(copy.deepcopy(x["qualifier"])))
    add("non-python-preload",lambda x:x["preload_sources"][0].update(path="tools/cases.json"))
    add("wrong-thread-count",lambda x:x["environment"].update(OMP_NUM_THREADS="8"))
    add("extra-environment",lambda x:x["environment"].update(PYTHONPATH="/tmp"))
    add("missing-expected-status",lambda x:x["expected_report_fields"].pop("status"))
    add("nonpass-expected-status",lambda x:x["expected_report_fields"].update(status="RUNNING"))
    rejected=[]
    for name,damaged in mutations:
        try:m.validate_spec(damaged,future)
        except (ValueError,KeyError,TypeError):
            rejected.append(dict(name=name,rejected=True))
        else:raise AssertionError("damaged production spec accepted: "+name)
    m.need(len(rejected)==30,"all30 distinct production admission rejections")
    tree=output/"census"
    tree.mkdir();(tree/"report.json").write_text("{}\n")
    (tree/"nested").mkdir();entity=tree/"nested/bytes.bin";entity.write_bytes(b"actual complete evidence")
    original=m.census(tree)
    physical=[]
    entity.write_bytes(b"changed complete evidence")
    m.need(m.census(tree)!=original,"changed byte content detected");physical.append("changed-bytes")
    entity.write_bytes(b"actual complete evidence")
    before=entity.stat().st_mode&0o777;entity.chmod(before^0o100)
    m.need(m.census(tree)!=original,"changed physical mode detected");physical.append("changed-mode")
    entity.chmod(before)
    extra=tree/"extra";extra.write_bytes(b"x")
    m.need(m.census(tree)!=original,"added entity detected");physical.append("added-file")
    extra.unlink();entity.unlink()
    m.need(m.census(tree)!=original,"missing entity detected");physical.append("missing-file")
    entity.write_bytes(b"actual complete evidence");entity.chmod(before)
    m.need(m.census(tree)==original,"all original complete census bytes restored")
    link=tree/"unbound-link";link.symlink_to(entity)
    try:m.census(tree)
    except ValueError:physical.append("symlink-rejected")
    else:raise AssertionError("symlink evidence accepted")
    link.unlink()
    inputs=m.Inputs()
    proof=m.frozen_process_proof(inputs)
    result=dict(schema="heptatorch.activation-matrix.supervisor-controls.v1",
        status="PASS_SOURCE_AND_PHYSICAL_CONTROLS_ONLY",supervisor_sha256=hashlib.sha256(raw).hexdigest(),
        rejected=rejected,spec_rejections=len(rejected),physical_controls=physical,
        physical_controls_count=len(physical),frozen_process_proof=proof,
        child_processes_started=0,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False)
    (output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","spec_rejections","physical_controls_count")}),flush=True)


if __name__=="__main__":main()
