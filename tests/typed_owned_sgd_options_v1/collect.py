#!/usr/bin/env python3
"""Supervise genuine Torch reference collection without a fallback."""
import argparse,hashlib,importlib.util,json,re,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SUPPORT_SHA="1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
DEFAULT_PRODUCER="tests/typed_owned_sgd_options_v1/reference.py"
DEFAULT_PRODUCER_SHA="bc8baff1e7469685e4ec4ebb9a80813e38a76c5f06eb1789ef2dc9af8277e765"
def need(ok,message):
    if not ok:raise AssertionError(message)
def identity(path):
    p=Path(path).absolute();h=hashlib.sha256();size=0
    with p.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1048576),b""):h.update(chunk);size+=len(chunk)
    return dict(path=str(p),bytes=size,sha256=h.hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--torch-python",type=Path,required=True);p.add_argument("--wheel",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--producer",type=Path);p.add_argument("--producer-sha256")
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    if (args.producer is None)!=(args.producer_sha256 is None):p.error("--producer and --producer-sha256 must be supplied together")
    producer=(ROOT/DEFAULT_PRODUCER if args.producer is None else args.producer).absolute()
    expected=DEFAULT_PRODUCER_SHA if args.producer_sha256 is None else args.producer_sha256
    need(re.fullmatch("[0-9a-f]{64}",expected) is not None,"literal expected producer SHA256")
    output=args.output.absolute();python=args.torch_python.expanduser().absolute();wheel=args.wheel.absolute()
    need(not output.exists() and python.is_file() and wheel.is_file(),"fresh output and actual interpreter/wheel paths")
    support_path=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    pins={str(path):identity(path) for path in (Path(__file__).absolute(),producer,support_path)}
    need(pins[str(producer)]["sha256"]==expected and pins[str(support_path)]["sha256"]==SUPPORT_SHA,
        "exact actual producer and supervisor source")
    spec=importlib.util.spec_from_file_location("options_collection_support",support_path)
    support=importlib.util.module_from_spec(spec);spec.loader.exec_module(support)
    receipt=dict(schema="heptatorch.supervised-actual-reference.collection.v1",status="RUNNING",
        torch_python_invocation=str(python),venv_symlink_resolved=False,producer=pins[str(producer)],
        source_pins=pins,no_native_or_analytic_fallback=True,actual_torch_completion_verified=False)
    started=time.monotonic()
    try:
        child=support.supervise(python,producer,["--wheel",str(wheel)],output)
        recorded=json.loads((output/"capture-process.json").read_text())
        need(recorded==child and child["started"] and child["exit_code"]==0 and child["stdout_EOF"]
            and child["stderr_EOF"] and not child["timed_out"],"complete real supervised child")
        need(child["producer"]=={k:pins[str(producer)][k] for k in ("bytes","sha256")},"same frozen actual producer")
        report=json.loads((output/"report.json").read_text())
        need(report["actual_torch_executed"] and not report["native_executed"] and not report["arithmetic_model_executed"]
            and report["status"].startswith("PASS_ACTUAL_TORCH"),"complete genuine actual reference")
        need(report["exact_official_wheel_and_installed_members_verified"] and report["immutable_members_before_after_equal"]
            and report["immutable_installed_members"]==12567,"full official installed-member custody")
        for name in ("stdout","stderr"):
            value=identity(output/("capture."+name))
            need(child[name]=={k:value[k] for k in ("bytes","sha256")},"whole captured child output")
        need(all(identity(path)==value for path,value in pins.items()),"all collection sources unchanged")
        receipt.update(status="PASS_SUPERVISED_ACTUAL_REFERENCE",actual_torch_completion_verified=True,
            child_process=identity(output/"capture-process.json"),reference_report=identity(output/"report.json"),
            observations=identity(output/"observations.jsonl.gz"),cases=report["cases"],
            population_sha256=report["population_sha256"])
    except BaseException as error:
        receipt.update(status="FAIL_SUPERVISED_ACTUAL_REFERENCE",error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        receipt["elapsed_seconds"]=time.monotonic()-started
        if output.exists():
            with (output/"collection.json").open("x") as stream:json.dump(receipt,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps({k:receipt[k] for k in ("status","cases","population_sha256")},sort_keys=True))
if __name__=="__main__":main()
