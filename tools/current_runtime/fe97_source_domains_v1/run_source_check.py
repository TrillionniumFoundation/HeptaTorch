"""Run the frozen FE97 review or the physical source/support admission."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import time
import source_domains as S

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--capture-gzip",type=Path,required=True)
    p.add_argument("--canonical",type=Path,required=True)
    p.add_argument("--source",type=Path)
    p.add_argument("--support",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if (a.source is None)!=(a.support is None):
        p.error("--source and --support must be supplied together")
    inputs={}
    def read(path):
        path=Path(path);b=path.read_bytes()
        if str(path) in inputs:
            S.need(inputs[str(path)]==b,"the same complete input on repeated read")
        inputs[str(path)]=b
        return b
    gz=read(a.capture_gzip);S.checked(gz,S.CAPTURE_GZIP,"whole frozen archive")
    raw=gzip.decompress(gz);S.checked(raw,S.CAPTURE_RAW,"CRC-checked complete decompression")
    canonical=read(a.canonical)
    owner=json.loads(read(S.HERE/"owner-contract.json"))
    tombstone=json.loads(read(S.HERE/"tombstone-contract.json"))
    names=S.selected_names(owner,tombstone)
    started=time.monotonic()
    if a.source is None:
        report=S.prove_capture(raw,canonical,owner,tombstone,names,bind=read)
    else:
        report=S.prove_bodies(read(a.source),canonical,read(a.support),owner,tombstone,names,
                              bind=read,capture_gzip=gz)
    for name,raw in inputs.items():
        S.need(Path(name).read_bytes()==raw,"whole final input reread: "+name)
    report["actual_process"]={"elapsed_seconds":time.monotonic()-started,
                              "input_count":len(inputs),"inputs":{name:S.identity(raw) for name,raw in sorted(inputs.items())},
                              "whole_final_reread":True}
    result=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("xb") as f:f.write(result)
    print(json.dumps({"status":report["status"],"bytes":len(result),"sha256":hashlib.sha256(result).hexdigest(),
                      "corruption_controls":report["corruption_controls"]["count"],
                      "selected_functions":report["selected_functions"],
                      "physical_actual_source_and_complete_support_bound":
                          report.get("physical_actual_source_and_complete_support_bound",False)},sort_keys=True))
if __name__=="__main__":main()
