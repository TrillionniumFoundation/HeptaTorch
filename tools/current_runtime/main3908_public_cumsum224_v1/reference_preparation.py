"""Consume the complete existing Caller13 private preparation without reinstalling it."""
from pathlib import Path
import sys
import common as C

PARENT="tests/main3908_exp_callers13_v1"
def read(env,path):
    path=Path(path).absolute();G=env["G"];inputs=env["inputs"]
    C.need(path.name=="reference-preparation.json" and path.resolve(strict=True)==path,
           "explicit whole original private preparation report")
    raw=inputs.bind(path);value=C.decode(raw)
    C.need(value["schema"]=="heptatorch.main3908.remaining13.private-reference-preparation.v1"
           and value["status"]=="PASS_ORIGINAL_REFERENCE_ENVIRONMENT_PREPARATION_ONLY"
           and value["private_run_flags"]==["-B"] and value["source_and_preparation_flags"]==["-I","-S","-B"]
           and value["original_numerical_oracles_not_executed_here"] is True
           and value["native_or_numeric_qualified"] is False,"original preparation identity and limited scope")
    python=Path(value["python"]);prefix=Path(value["private_environment"])
    C.need(python==prefix/"bin/python" and python.resolve(strict=True)==python
           and not python.is_symlink() and value["private_environment_in_application_archive"] is False,
           "same separately installed copied private interpreter")
    _,actual=G.read(python)
    C.need(actual==value["physical_python"],"entire prior interpreter bytes and seven physical fields")
    inputs.bind(python,actual["identity"])
    lock=C.decode(inputs.bind(env["producer"]/"compatibility/pytorch-oracle-lock.json",
                             env["config"]["original_inputs"]["compatibility/pytorch-oracle-lock.json"]))
    expected=lock["oracle"];repo=env["producer"]
    original=C.module(env,repo/PARENT/"run.py","complete_half_original_reference_process_reader")
    requirements=repo/"compatibility/pytorch-reference-requirements.txt"
    install=repo/expected["install_report"];support=repo/"build/pytorch-reference-support-install.json"
    wheel=expected["wheel"]["url"]+"#sha256="+expected["wheel"]["sha256"]
    rows=[
      ("private-venv",[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B","-m","venv","--copies",str(prefix)],1800),
      ("fixed-Torch-wheel",[str(python),"-m","pip","install","--disable-pip-version-check","--force-reinstall",
       "--index-url","https://download.pytorch.org/whl/cpu","--report",str(install),"-r",str(requirements),wheel],1800),
      ("original-import-preflight",[str(python),"-B","-W","error","-c","import numpy; import torch"],60),
      ("fixed-reference-support",[str(python),"-m","pip","install","--disable-pip-version-check","--force-reinstall",
       "--report",str(support),"-r",str(requirements)],1800),
      ("independent-original-wheel",[str(python),"-B",str(repo/"tests/prepare_independent_reference_wheel.py"),
       "--repository",str(repo)],1800),
      ("complete-private-installed-custody",[str(python),"-B",str(repo/"tests/pinned_reference_custody.py"),
       "--prepare-installed","--repository",str(repo)],1800)]
    records=[]
    for name,argv,timeout in rows:
        directory=path.parent/"preparation/processes"/name
        row=C.decode(inputs.bind(directory/"runner.json"));intent=C.decode(inputs.bind(directory/"intent.json"))
        C.need(intent==dict(argv=argv,cwd=str(repo),timeout_seconds=timeout,
               environment={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}),
               "entire existing preparation command and original clean environment")
        original.check_process(C,G,directory,row,argv,timeout)
        for channel in ("stdout","stderr"):
            inputs.bind(directory/("runner."+channel),dict(bytes=row[channel+"_bytes"],sha256=row[channel+"_sha256"]))
        if name=="original-import-preflight":
            C.need(row["stdout_bytes"]==row["stderr_bytes"]==0,"unchanged original strict private import preflight")
        records.append(dict(name=name,request=intent,receipt=row))
    for name,p in (("pip-install",install),("numpy-pip-install",support)):
        observed=inputs.bind(p,value["complete_installation_reports"][name])
        C.need(observed==inputs.bind(path.parent/"preparation/complete-original-installation-reports"/(name+".json")),
               "complete original installer reports, not substituted current summaries")
    archive=inputs.bind(repo/"build/pytorch-reference-wheel.whl",value["official_wheel"])
    C.need(len(archive)==209530490 and C.identity(archive)["sha256"]==
           "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
           "same entire independent fixed wheel; no archive extraction by this reader")
    return dict(schema="heptatorch.complete-half.borrowed-original-private-preparation.v1",
        status="PASS_COMPLETE_PREPARATION_REUSE_ONLY",python=str(python),prior_report=C.identity(raw),
        complete_original_report=value,complete_original_processes=records,
        new_installation_executed=False,new_collector_flags=["-I","-B"],
        original_preparation_private_run_flags=["-B"],numerical_qualified=False)
