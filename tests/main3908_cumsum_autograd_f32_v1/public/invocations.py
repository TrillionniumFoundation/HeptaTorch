"""Exact original supervisor commands for one full public cumsum attempt."""
from pathlib import Path
import sys
import common as C
import gates

def core():return [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B"]

def source_argv(env,records):
    return core()+[str(C.HERE/"check_source.py"),"--repository",str(env["producer"]),
        "--attempt-root",str(records),"--output",str(Path(records)/"source"),
        "--contract-sha256",env["contract_sha256"]]

def worker_argv(env,records,side,private):
    C.need(side in ("reference","a","b"),"exact worker role")
    prefix=[private["python"],"-I","-B"] if side=="reference" else core()
    return prefix+[str(C.HERE/"worker.py"),"--repository",str(env["producer"]),
        "--attempt-root",str(records),"--side",side,"--contract-sha256",env["contract_sha256"]]

def reader_argv(env,records):
    return core()+[str(C.HERE/"read.py"),"--repository",str(env["producer"]),
        "--records",str(records),"--output",str(Path(records)/"complete-readback"),
        "--contract-sha256",env["contract_sha256"]]

def receipt(env,records,name,argv,timeout):
    directory=Path(records)/"processes"/name
    row=C.decode(env["inputs"].bind(directory/"runner.json"))
    C.check_process(env,directory,row,argv,timeout,env["producer"])
    intent=C.decode(env["inputs"].bind(directory/"intent.json"))
    C.need(intent==dict(argv=argv,cwd=str(env["producer"]),timeout_seconds=timeout,
        environment=gates.CHILD_ENVIRONMENT),"complete original clean command intent")
    return dict(name=name,intent=intent,receipt=row)
