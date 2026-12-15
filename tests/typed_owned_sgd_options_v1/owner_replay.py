#!/usr/bin/env python3
"""Read every SGD options Owner through the pinned lossless CAS."""
import argparse,gzip,hashlib,importlib.util,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CAS_SHA="7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
def need(ok,message):
    if not ok:raise AssertionError(message)
def identity(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write("\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--records",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--repository",type=Path,default=ROOT);p.add_argument("--negative-control",type=Path)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root=args.records.absolute();report_path=root/"report.json";report=json.loads(report_path.read_text())
    need(report["status"]=="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS" and report["all_selected_cases_executed"]
        and report["all_inputs_unchanged"] and report["all_selected_cases_reclaimed"],"complete native selected population")
    helper_path=args.repository/"tests/rankn_views/owner_cas.py";helper_pin=identity(helper_path)
    need(helper_pin["sha256"]==CAS_SHA,"fixed complete lossless CAS reader")
    spec=importlib.util.spec_from_file_location("captured_replay_cas",helper_path)
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    reader=helper.Reader(root/"owner-cas");pins={str(report_path):identity(report_path),str(helper_path):helper_pin}
    observations=logical_bytes=0;seen=set();first=None
    for case in report["cases"]:
        name=case["id"];need(name in report["selected_case_ids"] and name not in seen,"exact selected case census");seen.add(name)
        path=root/name/"owners.json";pins[str(path)]=identity(path);rows=json.loads(path.read_text())
        need(len(rows)==case["owner_observations"] and rows,"all recorded case snapshots")
        previous=0
        for row in rows:
            digest,length,frame=row["sha256"],row["length"],row["frame"]
            need(re.fullmatch("[0-9a-f]{64}",digest) is not None,"literal recorded SHA")
            need(previous<=frame<=case["frames"] and length>0,"ordered complete Owner snapshot")
            raw=reader.get(digest,length)
            need(len(raw)==length and hashlib.sha256(raw).hexdigest()==digest,"complete physical Owner bytes")
            previous=frame;observations+=1;logical_bytes+=length
            if first is None:first=(digest,length)
    need(seen==set(report["selected_case_ids"]) and len(seen)==report["cases_executed"],"all completed selected cases")
    owners=list((root/"owner-cas/owners").glob("*.json"));blocks=list((root/"owner-cas/blocks").glob("*.gz"))
    need({p.stem for p in owners}==reader.used_owners and {p.stem for p in blocks}==reader.used_blocks,
        "exact complete manifest and lossless block inventory")
    storage=report["owner_storage"]
    need(observations==storage["actual_observations"] and logical_bytes==storage["cumulative_raw_bytes"]
        and len(owners)==storage["unique_owners"] and len(blocks)==storage["unique_blocks"]
        and sum(p.stat().st_size for p in blocks)==storage["stored_compressed_block_bytes"],"all evidence denominators equal")

    negative=None
    if args.negative_control is not None:
        target=args.negative_control.absolute();target.mkdir(parents=True,exist_ok=False)
        (target/"owners").mkdir();(target/"blocks").mkdir()
        digest,length=first;source=root/"owner-cas/owners"/(digest+".json");data=source.read_bytes()
        (target/"owners"/source.name).write_bytes(data);manifest=json.loads(data)
        block_ids=manifest["blocks"]
        need(block_ids and all(isinstance(x,str) for x in block_ids),"actual complete manifest block list")
        for key in set(block_ids):
            path=root/"owner-cas/blocks"/(key+".gz");(target/"blocks"/path.name).write_bytes(path.read_bytes())
        damaged=target/"blocks"/(block_ids[0]+".gz");original_source=root/"owner-cas/blocks"/damaged.name
        original_pin=identity(original_source);decoded=bytearray(gzip.decompress(damaged.read_bytes()));need(decoded,"nonempty control block")
        decoded[0]^=1;damaged.write_bytes(gzip.compress(bytes(decoded),mtime=0))
        error=None
        try:helper.Reader(target).get(digest,length)
        except (AssertionError,ValueError,OSError) as caught:error=dict(type=type(caught).__name__,message=str(caught))
        need(error is not None,"a changed temporary block must be refused")
        need(identity(original_source)==original_pin,"original CAS block unchanged")
        negative=dict(private_copy=str(target),original_block=original_pin,corrupted_block=identity(damaged),
            original_untouched=True,corruption_refused=True,error=error)
        save(target/"control.json",negative)
    need(all(identity(Path(path))==pin for path,pin in pins.items()),"all replay inputs unchanged")
    result=dict(schema="heptatorch.typed-owned-sgd-options.owner-replay.v1",status="PASS_COMPLETE_RECORDED_OWNER_READBACK",
        cases=len(seen),owner_observations=observations,cumulative_raw_bytes=logical_bytes,
        unique_owners=len(owners),unique_blocks=len(blocks),all_selected_case_snapshots_read=True,
        exact_manifest_and_block_census=True,native_report=pins[str(report_path)],cas_reader=helper_pin,
        producer=identity(Path(__file__)),negative_control=negative,
        actual_native_executed=False,actual_torch_executed=False,numerical_qualification_claimed=False)
    args.output.parent.mkdir(parents=True,exist_ok=True);save(args.output,result);print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
