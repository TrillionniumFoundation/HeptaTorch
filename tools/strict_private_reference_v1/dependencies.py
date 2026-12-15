#!/usr/bin/env python3
"""Lock the full fresh reference dependency graph and verify actual private imports."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit,unquote

ROOT=Path(__file__).resolve().parents[2]
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(name):return re.sub(r"[-_.]+","-",name).lower()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def fixed():
    raw=(ROOT/"compatibility/pytorch-oracle-lock.json").read_bytes()
    support=(ROOT/"compatibility/pytorch-reference-requirements.txt").read_bytes()
    oracle=json.loads(raw)["oracle"]
    rows=[r.strip() for r in support.decode().splitlines() if r.strip() and not r.startswith("#")]
    need(len(rows)==1 and "#sha256=" in rows[0],"the complete fixed NumPy dependency source")
    url,digest=rows[0].rsplit("#sha256=",1)
    need(re.fullmatch("[0-9a-f]{64}",digest),"fixed NumPy wheel hash")
    return oracle,dict(url=url,sha256=digest),dict(oracle_lock_sha256=sha(raw),support_requirements_sha256=sha(support))
def plan(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "plan uses isolated Python -I -S -B")
    raw=args.resolution.read_bytes();report=json.loads(raw)
    need(report["version"]=="1" and report["environment"]["python_version"]=="3.12"
         and report["environment"]["sys_platform"]=="linux"
         and report["environment"]["platform_machine"]=="x86_64","actual Linux CPython3.12 dependency resolution")
    oracle,numpy,pins=fixed();rows={}
    for entry in report["install"]:
        info=entry["download_info"];meta=entry["metadata"]
        name=canonical(meta["name"]);url=info["url"];parts=urlsplit(url)
        digest=info["archive_info"]["hashes"]["sha256"]
        need(name not in rows and parts.scheme=="https" and not parts.username and not parts.password
             and not parts.fragment and not parts.query and unquote(parts.path).endswith(".whl")
             and re.fullmatch("[0-9a-f]{64}",digest),"unique complete hashed wheel resolution")
        if name=="torch":
            need(unquote(url)==unquote(oracle["wheel"]["url"]) and digest==oracle["wheel"]["sha256"]
                 and meta["version"]==oracle["version"],"unchanged official Torch wheel and version")
        else:
            need(parts.hostname=="files.pythonhosted.org","actual official PyPI wheel URL")
        if name=="numpy":need(url==numpy["url"] and digest==numpy["sha256"],"unchanged fixed NumPy wheel")
        rows[name]=dict(name=name,version=meta["version"],url=url,sha256=digest,
                       requires_dist=meta.get("requires_dist",[]),requires_python=meta.get("requires_python"),
                       requested=entry.get("requested"),metadata=meta)
    need("torch" in rows and "numpy" in rows and len(rows)>2,"complete dependency graph, not only Torch and NumPy")
    locked=("\n".join(row["url"]+"#sha256="+row["sha256"] for name,row in sorted(rows.items()) if name!="torch")+"\n").encode()
    args.requirements.parent.mkdir(parents=True,exist_ok=True)
    with args.requirements.open("xb") as stream:stream.write(locked)
    result=dict(schema="heptatorch.complete-reference-dependencies.v1",status="RESOLUTION_LOCKED_NOT_YET_INSTALLED",
        resolution_sha256=sha(raw),resolution_pip_version=report["pip_version"],resolution_environment=report["environment"],
        requirements_sha256=sha(locked),requirements_bytes=len(locked),wheel_count=len(rows),
        separately_installed_official_torch=True,dependencies=rows,**pins,
        producer_sha256=sha(Path(__file__).read_bytes()),reference_import_executed=False,native_hia_executed=False)
    write(args.output,result)
    print(json.dumps({k:result[k] for k in ("status","wheel_count","resolution_sha256","requirements_sha256")},sort_keys=True))
def verify(args):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site and not sys.flags.optimize,
         "actual import verification uses isolated Python -I -B with private site")
    prefix=args.prefix.resolve(strict=True)
    need(Path(sys.prefix).resolve()==prefix and Path(sys.executable).absolute().is_relative_to(prefix),
         "the intended reference interpreter runs this verification")
    raw=args.plan.read_bytes();plan=json.loads(raw)
    oracle,numpy,pins=fixed()
    need(plan["schema"]=="heptatorch.complete-reference-dependencies.v1"
         and plan["status"]=="RESOLUTION_LOCKED_NOT_YET_INSTALLED"
         and plan["producer_sha256"]==sha(Path(__file__).read_bytes())
         and all(plan[k]==v for k,v in pins.items()),"unchanged complete resolution and producer")
    need(plan["wheel_count"]==len(plan["dependencies"])>2,"complete selected wheel population")
    actual={}
    for name,row in sorted(plan["dependencies"].items()):
        distribution=metadata.distribution(name)
        location=Path(distribution.locate_file("")).resolve(strict=True)
        need(location.is_relative_to(prefix) and canonical(distribution.metadata["Name"])==name
             and distribution.version==row["version"],"actual dependency name, version and private location")
        need(sorted(distribution.metadata.get_all("Requires-Dist") or [])==sorted(row["requires_dist"])
             and distribution.metadata.get("Requires-Python")==row["requires_python"],
             "actual installed dependency metadata matches the resolved wheel")
        direct=distribution.read_text("direct_url.json")
        need(direct is not None,"every selected wheel was installed from its recorded direct URL")
        direct=json.loads(direct);hashes=direct["archive_info"].get("hashes",{})
        need(unquote(direct["url"])==unquote(row["url"]) and hashes.get("sha256")==row["sha256"],
             "actual direct-wheel provenance matches the immutable resolved hash")
        record=distribution.read_text("RECORD")
        need(record is not None,"installed distribution RECORD retained")
        actual[name]=dict(version=distribution.version,location=str(location),record_sha256=sha(record.encode()),
                          direct_url=direct,requires_dist=row["requires_dist"],requires_python=row["requires_python"])
    import torch
    import numpy
    import typing_extensions
    need(str(torch.__version__)==oracle["version"] and torch.version.git_version==oracle["git_commit"],
         "actual official Torch import and source identity")
    need(torch.tensor([1.0],dtype=torch.float32).numpy().tolist()==[1.0],"actual Torch and NumPy interoperability")
    origins={}
    for name,module in (("torch",torch),("numpy",numpy),("typing_extensions",typing_extensions)):
        path=Path(module.__file__).resolve(strict=True)
        need(path.is_relative_to(prefix),"actual imported reference modules are private")
        origins[name]=dict(path=str(path),sha256=sha(path.read_bytes()))
    result=dict(schema="heptatorch.complete-reference-dependencies.actual-import.v1",
        status="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",plan_sha256=sha(raw),
        prefix=str(prefix),python=sys.executable,python_version=list(sys.version_info[:3]),
        wheels=len(actual),installed=actual,actual_module_origins=origins,
        torch_version=str(torch.__version__),torch_git_commit=torch.version.git_version,
        torch_numpy_interoperability=True,reference_import_executed=True,native_hia_executed=False)
    write(args.output,result)
    print(json.dumps({k:result[k] for k in ("status","wheels","torch_version","torch_git_commit","prefix")},sort_keys=True))
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    q=sub.add_parser("plan")
    q.add_argument("--resolution",type=Path,required=True);q.add_argument("--requirements",type=Path,required=True)
    q.add_argument("--output",type=Path,required=True)
    q=sub.add_parser("verify")
    q.add_argument("--plan",type=Path,required=True);q.add_argument("--prefix",type=Path,required=True)
    q.add_argument("--output",type=Path,required=True)
    args=p.parse_args();(plan if args.command=="plan" else verify)(args)
if __name__=="__main__":main()
