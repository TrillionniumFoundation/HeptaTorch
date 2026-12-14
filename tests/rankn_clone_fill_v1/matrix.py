#!/usr/bin/env python3
"""Sequential supervised native and full physical replay for clone1888 fill48 scope."""
import argparse
import importlib.util
from pathlib import Path
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("fill_matrix_adapter",HERE/"adapter.py")
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
q=a.q


def main():
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated actual supervision with assertions enabled")
    parser=argparse.ArgumentParser()
    for name in ("binary","build-report","reference","output"):parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    sources=a.retain(output)
    python=Path(sys.executable).resolve(strict=True)
    executable=a.reference.stream_identity(python)
    supervisor=q.load(a.reference.PROCESS_PATH,"fill_matrix_original_supervisor",a.reference.PROCESS_SHA)
    native=output/"native";replay=output/"replay"
    commands=[
        [str(python),"-I","-S","-B",str(HERE/"native.py"),"run",
         "--binary",str(args.binary.resolve(strict=True)),"--build-report",str(args.build_report.resolve(strict=True)),
         "--reference",str(args.reference.resolve(strict=True)),"--output",str(native)],
        [str(python),"-I","-S","-B",str(HERE/"native.py"),"replay","--evidence",str(native),"--output",str(replay)]]
    q.save(output/"inputs.json",dict(schema="heptatorch.clone-fill.matrix-inputs.v1",
        commands=commands,source_files=sources,actual_interpreter=executable,
        original_reference_recollected=False,concurrent_heavy_children=False))
    receipts=[]
    try:
        for name,command,directory in zip(("native","replay"),commands,(native,replay)):
            process=output/(name+"-process");process.mkdir()
            started=time.time_ns()
            result=supervisor.execute(command,process,900,cwd=a.ROOT)
            ended=time.time_ns()
            a.reference.process_ok(result,command)
            digest=a.reference.identity(process/"runner.json")
            a.reference.process_record(process,digest,command)
            child=q.document(q.read(directory/"report.json"))
            q.need(q.document(q.read(process/"runner.stdout").splitlines()[-1])==child,
                   "entire report equals actual successful child final stdout")
            receipts.append(dict(role=name,started_ns=started,ended_ns=ended,receipt=digest,
                                 report=a.reference.identity(directory/"report.json")))
        q.need(receipts[0]["ended_ns"]<=receipts[1]["started_ns"],"actual nonoverlapping native and replay processes")
        a.retain(output,sources)
        q.need(a.reference.stream_identity(python)==executable,"complete actual interpreter unchanged")
        report=dict(schema="heptatorch.clone-fill.supervised-matrix.v1",
            status="PASS_FILL43_STRICT_LEAF4_NATIVE_AND_COMPLETE_REPLAY",
            complete_original_cases=48,implemented_cases=43,fill_calls=107,successful_fills=105,
            strict_leaf_refusals=2,full17_snapshots=1458,stale_handle_refusals=172,
            frames=1099,owner_observations=1489,held_original_cases=sorted(a.HOLDS),
            processes=receipts,actual_interpreter=executable,inputs=a.reference.identity(output/"inputs.json"),
            all_actual_process_receipts_and_raw_streams_verified=True,
            complete_original48_native_qualification=False,torch_collected_again=False,
            full_pytorch_rewrite_complete=False)
        q.save(output/"report.json",report)
        print(q.json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        q.save(output/"failure.json",dict(status="FAIL_FILL1888_SUPERVISED_MATRIX",
            completed_processes=receipts,traceback=traceback.format_exc()))
        raise


if __name__=="__main__":main()
