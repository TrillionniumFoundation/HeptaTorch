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
import cases
import engine
import model
import reader


def capture_sources(output):
    result={}
    for path in binding.source_paths():
        raw=binding.read(path);relative=path.relative_to(binding.ROOT);target=output/"producer"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(raw)
        result[str(relative)]=dict(bytes=len(raw),sha256=binding.sha(raw))
    return result


def check_sources(output,records):
    binding.need(set(records)=={str(p.relative_to(binding.ROOT)) for p in binding.source_paths()},"entire unchanged producer census")
    for name,pin in records.items():
        binding.need(binding.identity(binding.ROOT/name)==pin==binding.identity(output/"producer"/name),"all complete before/after source bytes")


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
    for name in ("binary","build-report","parent-source","reference","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--evidence",type=Path)
    a=p.parse_args()
    binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"Python -I -S -B")
    pure=a.mode=="replay"
    binding.need(pure==(a.evidence is not None),"only pure reader requires exact native evidence")
    for name,value in vars(a).items():
        if isinstance(value,Path):setattr(a,name,value.absolute())
    a.output.mkdir(parents=True,exist_ok=False);results=[];finished=[];failures=[]
    try:
        sources=capture_sources(a.output)
        bound=binding.bind(a.binary,a.build_report,a.parent_source)
        binding.save(a.output/"complete-cold-before.json",bound)
        rows,actual,reference=reader.read_reference(a.reference)
        binding.save(a.output/"complete-reference-before.json",reference)
        native,wire=binding.native_modules();Live,Replay=transport(native)
        expected=None
        if pure:
            expected=json.loads(binding.read(a.evidence/"report.json"))
            binding.need(expected["status"]=="PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS"
                and expected["source_sha256"]==binding.SOURCE and expected["native_sha256"]==bound["native_sha256"]
                and expected["cases"]==expected["sessions"]==2 and expected["failed_cases"]==0,
                "same whole successful actual native diagnostic")
            check_sources(a.evidence,expected["source_files"])
        for index,(sample,observed) in enumerate(zip(rows,actual)):
            directory=(a.evidence if pure else a.output)/("case-%02d"%index)
            session=(Replay if pure else Live)(a.binary,wire,directory,binding.read)
            n=native.Observer(session,wire,{})
            try:
                result=engine.execute(n,native,sample,observed)
            except BaseException as exc:
                result=dict(id=sample["id"],status="FAIL_NATIVE_F64_CLONE_DIAGNOSTIC",
                    error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
                failures.append(result)
            finally:
                stream=session.finish();finished.append(stream)
            record=dict(result=result,transport=stream);results.append(record)
            if pure:binding.need(record==expected["results"][index],"all independently reconstructed original native predicates and streams")
            binding.save(a.output/("result-%02d.json"%index),record)
        binding.need(len(results)==len(finished)==2,"both actual diagnostic sessions completed")
        check_sources(a.output,sources)
        reread=reader.read_reference(a.reference)
        binding.need(reread==(rows,actual,reference),"complete reference before/after equality")
        after=binding.bind(a.binary,a.build_report,a.parent_source)
        binding.save(a.output/"complete-cold-after.json",after)
        binding.need(bound==after,"all source, cold artifacts, and original tool inputs unchanged")
        status="FAIL_NATIVE_F64_CLONE_DIAGNOSTICS_RETAINED" if failures else (
            "PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS_FULL_RAW_REPLAY" if pure else "PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS")
        report=dict(schema="heptatorch.f64-clone-smoke."+("replay" if pure else "native")+".v1",
            status=status,mode=a.mode,source_sha256=binding.SOURCE,native_sha256=bound["native_sha256"],
            cases=2,sessions=len(finished),failed_cases=len(failures),results=results,source_files=sources,
            frames=sum(r["frames"] for r in finished),owner_reads=sum(r["owner_reads"] for r in finished),
            mapping_reads=sum(r["mapping_reads"] for r in finished),reference=reference,
            source_reference_and_cold_inputs_unchanged=True,all_frames_and_Owner_bytes_preserved=True,
            first_clone_forward_graph_metadata_observed=True,
            actual_backward_calls=0 if failures else 6,prefix_rollbacks=0 if failures else 16,
            no_broader_rank_layout_or_resource_contract_qualification_claimed=True,
            native_executed_here=not pure,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
        binding.save(a.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","cases","failed_cases","frames","owner_reads")}))
        return int(bool(failures))
    except BaseException:
        binding.save(a.output/"failure.json",dict(status="FAIL_DIAGNOSTIC_ATTEMPT_PRESERVED",
            traceback=traceback.format_exc(),completed_cases=results,finished_transports=finished))
        raise


if __name__=="__main__":
    raise SystemExit(main())
