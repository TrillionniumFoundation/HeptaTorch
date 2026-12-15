#!/usr/bin/env python3
"""Read exact sixdtype60006 cold and all original native/pure records, without launching any product."""
import argparse, importlib.util, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location("slice_pre_capture_"+name,HERE/(name+".py"))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","production-root","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--reference-source-lock-sha256",required=True)
    a=p.parse_args();s=load("support");cases=load("cases");admission=load("native_admission")
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "pure read-only admission under Python -I -S -B")
    root=a.repository.resolve(strict=True);inp=s.Inputs()
    raw=inp.read(HERE/"reference-source-lock.json")
    s.need(s.sha(raw)==a.reference_source_lock_sha256,"complete exact reference source lock")
    lock=json.loads(raw)
    s.need(HERE==root/lock["package_path"],"declared independent source namespace")
    for group,base in (("local",HERE),("repository",root)):
        for relative,pin in lock[group].items():inp.read(base/relative,pin)
    rows,frames,report=admission.admit(a.production_root,inp,s,cases)
    s.need(len(rows)==len(frames)==356,"complete original356 records")
    inp.recheck()
    report.update(inputs=inp.rows,official_reference_captured=False,official_reference_compared=False)
    s.save(a.output,report)
    print(json.dumps({k:report[k] for k in ("status","files","counts","native_process_launched","Torch_executed")},sort_keys=True))
if __name__=="__main__":main()
