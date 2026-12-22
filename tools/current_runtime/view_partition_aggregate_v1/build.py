#!/usr/bin/env python3
"""Cold-build the F32 multi-output partition graph from the frozen view-family source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def require(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def phase(output, name, command, timeout, stdin=None):
    request = {"argv": [str(item) for item in command], "timeout_seconds": timeout}
    raw = None if stdin is None else (json.dumps(stdin, sort_keys=True) + "\n").encode()
    if raw is not None:
        (output / (name + ".stdin.json")).write_bytes(raw)
        request["stdin_sha256"] = hashlib.sha256(raw).hexdigest()
    save(output / (name + "-request.json"), request)
    started = time.monotonic()
    with (output / (name + ".stdout")).open("wb") as out, (output / (name + ".stderr")).open("wb") as err:
        process = subprocess.Popen(request["argv"], stdin=subprocess.PIPE, stdout=out, stderr=err,
                                   start_new_session=True)
        timed_out = False
        try:
            process.communicate(raw, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
    result = {**request, "exit_code": process.returncode, "timed_out": timed_out,
              "seconds": time.monotonic() - started}
    save(output / (name + "-terminal.json"), result)
    require(process.returncode == 0 and not timed_out, name + " failed; inspect its preserved process records")
    return result


def main():
    home=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('parent-basis','compiler','linker','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--timeout',type=int,default=600)
    args=parser.parse_args();require(args.timeout>0,'timeout must be positive')
    output=args.output.absolute();require(not output.exists(),'output must be new');output.mkdir(parents=True)
    report={'schema':'heptatorch.partition-aggregate-build.v1','status':'RUNNING','phases':[],
            'objects_reused':False,'full_pytorch_rewrite_complete':False}
    save(output/'report.json',report)
    try:
        report['phases'].append(phase(output,'compose',[sys.executable,'-I','-S','-B',home/'apply.py',
            '--parent',args.parent_basis.resolve(strict=True),'--output',output/'candidate'],args.timeout))
        basis=output/'candidate/basis';source=basis/'tools/current_runtime/source'
        report['phases'].append(phase(output,'native',[sys.executable,'-I','-S','-B',basis/'tools/current_runtime/build.py',
            '--manifest',source/'manifest.json','--source-root',source,'--compiler',args.compiler.resolve(strict=True),
            '--linker',args.linker.resolve(strict=True),'--output',output/'native'],args.timeout))
        report['phases'].append(phase(output,'relocations',[sys.executable,'-I','-S','-B',
            home.parent/'gelu_f64_joint_v1/inspect_relocations.py'],args.timeout,
            {'root':str(output/'relocations'),'builds':{'partition_group':str(output/'native')}}))
        native=json.loads((output/'native/build.json').read_bytes())
        census=json.loads((output/'relocations/report.json').read_bytes())['builds']['partition_group']
        expected=json.loads((home/'expected-products.json').read_bytes())
        require(native['status']=='PASS_NATIVE_BUILD_ONLY' and native['functions']==3880
                and len(native['units'])==31 and len(native['processes'])==32
                and not native['objects_reused'] and native['all_inputs_unchanged'], 'incomplete cold build')
        require(len(native['limits'])==14 and census['undefined_symbol_relocations']<=32768,'original limits exceeded')
        for key in ('source_sha256','manifest_sha256','compiler_sha256','linker_sha256','native_bytes','native_sha256','limits','stack'):
            require(native[key]==expected[key],'frozen product differs: '+key)
        products={u['name']:{key:u[key] for key in ('source_sha256','object_bytes','object_sha256')} for u in native['units']}
        require(products==expected['objects'] and census['undefined_symbol_relocations']==expected['actual_elf_external_calls'],
                'frozen objects or relocations differ')
        report.update(status='PASS_PARTITION_AGGREGATE_COLD_BUILD',native_sha256=native['native_sha256'],
            source_sha256=native['source_sha256'],source_functions=3880,compilation_units=31,
            actual_elf_external_calls=census['undefined_symbol_relocations'],limits=native['limits'],
            expected_products_sha256=hashlib.sha256((home/'expected-products.json').read_bytes()).hexdigest(),
            all_frozen_products_matched=True,native_numerical_validation_executed=False)
    except Exception as error:
        report.update(status='FAIL',error=repr(error));save(output/'report.json',report);raise
    save(output/'report.json',report)
    print(json.dumps({key:report[key] for key in ('status','native_sha256','actual_elf_external_calls')}))

if __name__=='__main__':main()
