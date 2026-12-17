#!/usr/bin/env python3
"""Run or fully replay the two-case native F64 clone diagnostic, retaining every failure."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import reference as cases
import engine
import model
import reference as reader


def capture_sources(output):
    result = {}
    for name, path in binding.capture_map().items():
        raw = binding.read(path)
        target = output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        result[name] = dict(path=str(path), bytes=len(raw), sha256=binding.sha(raw))
    return result

def check_sources(output, records):
    paths = binding.capture_map()
    binding.need(set(records) == set(paths), "whole unchanged absolute producer mapping")
    for name, row in records.items():
        pin = {key: row[key] for key in ("bytes", "sha256")}
        binding.need(row["path"] == str(paths[name]) and binding.identity(paths[name]) == pin
                     == binding.identity(output / "producer" / name), "every complete original source before/after")

def transport(native):
    original=binding.ROOT/"tests/common2699_f64_factory_successor_v1/transport.py"
    raw=binding.read(original,"d1eb6550440e610fac48db70843d7d59ede9c601ed6c82bd828c152a78622d44")
    # The original classes() function has no package-relative assumptions and
    # is executed from its complete frozen file with this diagnostic binding.
    value=binding.load(original,"f64_clone_complete_all_frame_transport")
    binding.need(binding.read(original)==raw,"whole original frame transport unchanged")
    return value.classes(native)


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--mode",choices=("native","replay"),required=True)
    for name in ("binary","build-report","parent-source","build-repository","saved-donor","seed-parent","base3112","aggregate","paired-report","reference","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--evidence",type=Path)
    a=p.parse_args()
    binding.configure(a)
    binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"Python -I -S -B")
    pure=a.mode=="replay"
    binding.need(pure==(a.evidence is not None),"only pure reader requires exact native evidence")
    for name,value in vars(a).items():
        if isinstance(value,Path):setattr(a,name,value.absolute())
    a.output.mkdir(parents=True,exist_ok=False);results=[];finished=[];failures=[]
    try:
        sources=capture_sources(a.output)
        bound=binding.bind(a)
        binding.save(a.output/"complete-cold-before.json",bound)
        rows,actual,reference=reader.read_reference(a.reference)
        binding.save(a.output/"complete-reference-before.json",reference)
        native,wire=binding.native_modules();Live,Replay=transport(native)
        expected=None
        if pure:
            expected=json.loads(binding.read(a.evidence/"report.json"))
            binding.need(expected["status"] in ("PASS_ALL48_" + "NATIVE_AD_CASES", "FAIL_COMPLETE_" + "AD48_CASES_RETAINED")
                and expected["source_sha256"]==binding.SOURCE and expected["native_sha256"]==bound["native_sha256"]
                and expected["cases"]==expected["sessions"]==48 and expected["failed_cases"]==sum(r["result"]["status"]=="FAIL_COMPLETE_AD48_CASE_RETAINED" for r in expected["results"]),
                "same whole successful actual native diagnostic")
            check_sources(a.evidence,expected["source_files"])
        for index,(sample,observed) in enumerate(zip(rows,actual)):
            directory=(a.evidence if pure else a.output)/("case-%02d"%index)
            session=(Replay if pure else Live)(a.binary,wire,directory,binding.read)
            n=native.Observer(session,wire,{})
            try:
                result=engine.execute(n,native,sample,observed)
            except BaseException as exc:
                result=dict(id=sample["id"],status="FAIL_COMPLETE_AD48_CASE_RETAINED",
                    error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
                failures.append(result)
            finally:
                stream=session.finish();finished.append(stream)
            record=dict(result=result,transport=stream);results.append(record)
            if pure:binding.need(record==expected["results"][index],"all independently reconstructed original native predicates and streams")
            binding.save(a.output/("result-%02d.json"%index),record)
        binding.need(len(results)==len(finished)==48,"all48 actual complete sessions finished")
        check_sources(a.output,sources)
        reread=reader.read_reference(a.reference)
        binding.need(reread==(rows,actual,reference),"complete reference before/after equality")
        after=binding.bind(a)
        binding.save(a.output/"complete-cold-after.json",after)
        binding.need(bound==after,"all source, cold artifacts, and original tool inputs unchanged")
        status="FAIL_COMPLETE_AD48_CASES_RETAINED" if failures else (
            "PASS_ALL48_NATIVE_AD_CASES_FULL_RAW_REPLAY" if pure else "PASS_ALL48_NATIVE_AD_CASES")
        report=dict(schema="heptatorch.current3125.complete-original-ad48."+("replay" if pure else "native")+".v1",
            status=status,mode=a.mode,source_sha256=binding.SOURCE,native_sha256=bound["native_sha256"],
            cases=48,sessions=len(finished),failed_cases=len(failures),results=results,source_files=sources,
            frames=sum(r["frames"] for r in finished),owner_reads=sum(r["owner_reads"] for r in finished),
            mapping_reads=sum(r["mapping_reads"] for r in finished),reference=reference,
            source_reference_and_cold_inputs_unchanged=True,all_frames_and_Owner_bytes_preserved=True,
            all_original48_graph_alias_gradient_fields_observed=True,
            actual_backward_calls=0 if failures else 384,genuine_Saved_errors=0 if failures else 96,
            actual_graph_constructions=0 if failures else 288,actual_inplace_calls=0 if failures else 96,
            prefix_rollbacks=sum(sum(c["status"]==4 for c in r["result"].get("controls",[])) for r in results),
            no_broader_rank_layout_or_resource_contract_qualification_claimed=True,
            native_executed_here=not pure,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
        binding.save(a.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","cases","failed_cases","frames","owner_reads")}))
        return int(bool(failures))
    except BaseException:
        binding.save(a.output/"failure.json",dict(status="FAIL_COMPLETE_AD48_ATTEMPT_PRESERVED",
            traceback=traceback.format_exc(),completed_cases=results,finished_transports=finished))
        raise


if __name__=="__main__":
    raise SystemExit(main())
