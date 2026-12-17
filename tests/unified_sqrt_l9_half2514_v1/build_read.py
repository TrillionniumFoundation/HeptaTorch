"""Execute fresh full20 source/build admission without native or Torch execution."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));import entry
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need=entry.base.need;need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual complete isolated reader')
    attempts=[]
    def audit(event,args):
        if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'):
            attempts.append(event);raise RuntimeError('no process in fresh full20 source-only admission')
        if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('no Torch in source-only admission')
    sys.addaudithook(audit);image=entry.image
    entry.verify_successor.verify();path=image.CURRENT_ADMISSION/'binding.py'
    entry.base.read(path,image.CURRENT_BINDING_SHA)
    spec=importlib.util.spec_from_file_location('half2514_actual_complete20_build_binding',path)
    binding=importlib.util.module_from_spec(spec);spec.loader.exec_module(binding)
    inputs=binding.Inputs();inputs.bind(path,image.CURRENT_BINDING_SHA)
    built,bodies=binding.bind_build(image.CURRENT_ROOT/'paired-v1/native-first',image.EXPECTED_BUILD_SHA,inputs)
    proof=dict(built=built,inputs=inputs.records)
    image.validate(proof,image.CURRENT_ROOT/'paired-v1/report.json',inputs.bind)
    need(not inputs.recheck() and not attempts and 'torch' not in sys.modules and len(bodies)==2662,'all whole current inputs unchanged and no runtime execution')
    with a.output.open('xb') as f:f.write(image.json_bytes(proof))
    print(json.dumps(dict(status='PASS_FRESH_COMPLETE20_ORIGINAL_GROUPS_BUILD_ONLY',source_sha256=image.SOURCE,native_sha256=image.IMAGE,inputs=len(inputs.records))),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
