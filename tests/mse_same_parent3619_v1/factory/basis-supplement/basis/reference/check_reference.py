#!/usr/bin/env python3
"""Verify complete source inverses and unchanged reference policy without importing Torch."""
from pathlib import Path
import argparse,hashlib,json,sys
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def inverse(original,derived,record):
    need(pin(original)==record["original"] and pin(derived)==record["derived"],"whole inverse endpoints")
    text=derived.decode()
    for c in reversed(record["changes"]):
        need(text.count(c["after"])==c["count"],"exact inverse substitution count")
        text=text.replace(c["after"],c["before"])
    need(text.encode()==original,"complete original byte inverse")
def check(files):
    need(pin(files["basis-l1-source-index.json"])==dict(bytes=1558,sha256="4582dcde9864f490deeb32fb9c14fc528db80262b624787394cdb9504e0887ae"),"frozen complete L1 index")
    old=json.loads(files["basis-l1-source-index.json"])
    for name,want in old["files"].items():need(pin(files["basis-l1-"+name])==want,"entire original reference "+name)
    for name in ("collect","run"):
        inverse(files["basis-l1-basis-"+name+".py"],files["basis-l1-"+name+".py"],json.loads(files["basis-l1-"+name+"-inverse.json"]))
    proof=json.loads(files["derivation.json"])
    need(proof["original_source_index"]==pin(files["basis-l1-source-index.json"]) and proof["original_files"]==12,"whole original population")
    need({r["name"] for r in proof["derived_files"]}=={"driver.py","collect.py","run.py","cases.json"} and len(proof["derived_files"])==4,"all new complete inverses")
    for r in proof["derived_files"]:
        need(r["basis_file"]=="basis-l1-"+r["name"] and r["complete_original_file_inverse"],"declared whole-file inverse")
        inverse(files[r["basis_file"]],files[r["name"]],r)
    need(files["observer.py"]==files["basis-l1-observer.py"] and pin(files["observer.py"])==proof["observer_unchanged"],"whole twelve-field observer")
    before=json.loads(files["basis-l1-cases.json"]);after=json.loads(files["cases.json"])
    need(before.pop("schema")=="heptatorch.l1-loss3599.public192-cases.v1" and after.pop("schema")=="heptatorch.mse-loss3608.public192-cases.v1" and before==after,"all complete original case bytes except scope schema")
    cases=after["cases"]
    need(len(cases)==after["expected_case_count"]==192 and sum(len(r["cycles"]) for r in cases)==after["expected_cycle_count"]==288 and sum(r["expected_snapshot_count"] for r in cases)==after["expected_snapshot_count"]==1680,"entire declared matrix")
    need(len({r["name"] for r in cases})==192 and {r["reduction"] for r in cases}=={0,1,2} and len(after["public_tensor_fields"])==12,"full public cases and fields")
    need(after["comparison_policy"]==dict(exact_metadata=True,exact_nan_bits=True,exact_infinity_bits=True,exact_zero_bits=True,finite_absolute_tolerance=1e-6,finite_relative_tolerance=1e-5),"original exact exceptional and finite comparison policy")
    need(files["driver.py"].count(b"torch.nn.functional.mse_loss(")==1 and b"torch.nn.functional.l1_loss(" not in files["driver.py"],"actual MSE invocation")
    index=json.loads(files["source-index.json"])
    need(set(files)==set(index["files"])|{"source-index.json"} and len(files)==20,"complete flat frozen package")
    for name,want in index["files"].items():need(pin(files[name])==want,"all source index bytes "+name)
    return dict(files=20,full_file_inverses=6,cases=192,cycles=288,snapshots=1680,public_tensor_fields=12,
        original_eleven_predicates_unchanged=True,original_custody_and_lock_unchanged=True,
        original_comparison_policy_unchanged=True,original_worker_timeout_seconds=1200)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source checker")
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path);a=ap.parse_args()
    files={p.name:p.read_bytes() for p in HERE.iterdir()};result=check(files);rejected=[]
    for name,filename,before,after in (
        ("changed_actual_loss","driver.py",b"torch.nn.functional.mse_loss(",b"torch.nn.functional.l1_loss("),
        ("weakened_nan_policy","cases.json",b'"exact_nan_bits": true',b'"exact_nan_bits": false'),
        ("changed_reference_timeout","run.py",b'"timeout_seconds":1200',b'"timeout_seconds":2400')):
        bad=dict(files);need(before in bad[filename],"negative control reaches real source")
        bad[filename]=bad[filename].replace(before,after)
        idx=json.loads(bad["source-index.json"]);idx["files"][filename]=pin(bad[filename])
        bad["source-index.json"]=(json.dumps(idx,sort_keys=True,indent=2)+"\n").encode()
        try:check(bad)
        except ValueError:rejected.append(name)
        else:raise ValueError("accepted mutated reference source "+name)
    need(len(rejected)==3,"all original reference protections are active")
    result.update(schema="heptatorch.mse-loss3608.fixed-reference-source-admission.v1",status="PASS_COMPLETE_MSE_REFERENCE_SOURCE_ONLY",
        source_index=pin(files["source-index.json"]),negative_controls_rejected=rejected,Torch_executed=False,native_executed=False,
        numerical_qualification=False,full_PyTorch_rewrite_complete=False)
    raw=json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n"
    if a.output:
        with a.output.open("x") as f:f.write(raw)
    print(raw,end="")
if __name__=="__main__":main()
