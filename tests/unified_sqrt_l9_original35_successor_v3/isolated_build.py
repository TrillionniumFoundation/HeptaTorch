"""Execute the complete current build admission in a real isolated Python process."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--build-directory',type=Path,required=True)
    parser.add_argument('--expected-build-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert 'torch' not in sys.modules
    attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp'}:
            attempts.append(event)
            raise RuntimeError('complete isolated build admission cannot launch another process')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            raise RuntimeError('complete isolated build admission cannot import Torch')
    sys.addaudithook(audit)
    here=Path(__file__).resolve().parent
    sys.path.insert(0,str(here))
    import binding
    inputs=binding.Inputs()
    inputs.bind(Path(__file__))
    inputs.bind(Path(sys.executable).resolve(strict=True))
    built,bodies=binding.bind_build(args.build_directory,args.expected_build_sha256,inputs)
    assert len(bodies)==2662 and not attempts and 'torch' not in sys.modules and not inputs.recheck()
    result=dict(schema='heptatorch.unified2662.original35.actual-isolated-build-admission.v1',
        status='PASS_ACTUAL_ISOLATED_COMPLETE20_BUILD_AND_ORIGINAL_GATE_INVERSE',
        built=built,inputs=inputs.records,expected_build_sha256=args.expected_build_sha256,
        actual_flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,
            dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize),
        source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,
        native_executed=False,Torch_executed=False,process_launch_attempts=attempts,
        source_function_count=len(bodies),all_inputs_unchanged=True)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with args.output.open('xb') as stream:stream.write(raw)
    print(json.dumps(dict(status=result['status'],report_bytes=len(raw),report_sha256=hashlib.sha256(raw).hexdigest())),flush=True)

if __name__=='__main__':main()
