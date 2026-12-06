#!/usr/bin/env python3
"""Exercise rejection of changed native dependencies and duplicate projections."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def check(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    spec=importlib.util.spec_from_file_location("half_round_project_controls",HERE/"project.py")
    project=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    candidate=project.apply_extension(parent)
    bodies=project.bodies(parent)
    rejected=[]
    for name in project.DEPENDENCIES:
        original=bodies[name]
        altered=original.replace(b"entry(",b"entry(changed_",1)
        assert altered!=original
        try:
            project.apply_extension(parent.replace(original,altered,1))
        except ValueError as error:
            rejected.append({"case":"changed-dependency-"+name,"error":str(error)})
        else:
            raise AssertionError("changed dependency accepted: "+name)
    try:
        project.apply_extension(candidate)
    except ValueError as error:
        rejected.append({"case":"duplicate-extension","error":str(error)})
    else:
        raise AssertionError("duplicate extension accepted")
    return {"schema":"heptatorch.half-rounding-source-controls.v1","status":"PASS",
            "parent_source_sha256":project.sha(parent),"candidate_source_sha256":project.sha(candidate),
            "rejection_count":len(rejected),"rejections":rejected,
            "native_execution_performed_here":False}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    result=check(a.parent_source.read_bytes())
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"status":result["status"],"rejection_count":result["rejection_count"]}))
