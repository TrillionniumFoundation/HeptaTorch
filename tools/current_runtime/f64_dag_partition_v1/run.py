"""Restore the complete basis and independently rematerialize the pure partition."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import types


def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;args.output.mkdir(parents=True,exist_ok=False)
    inputs={}
    publication=json.loads((packet/'PUBLICATION.json').read_bytes())
    assert {str(p.relative_to(packet)) for p in packet.rglob('*') if p.is_file()}=={r['path'] for r in publication['files']}|{'PUBLICATION.json'}
    for row in publication['files']:
        p=packet/row['path'];before=physical(p);raw=p.read_bytes()
        assert physical(p)==before and pin(raw)=={k:row[k] for k in ('bytes','sha256')}
        assert stat.S_IMODE(before[2])==row['mode'];inputs[str(p)]={'physical':before,**pin(raw)}
    module=types.ModuleType('public_restore');module.__file__=str(packet/'restore.py')
    exec(compile((packet/'restore.py').read_bytes(),module.__file__,'exec'),module.__dict__)
    restored=args.output/'restored';recovery=module.restore(packet,restored)
    command=[sys.executable,'-I','-S','-B',str(packet/'source/materialize.py'),'--basis',str(restored/'basis/candidate'),
             '--toolchain',str(restored/'basis/toolchain'),'--request',str(packet/'source/request.json'),
             '--output',str(args.output/'materialized')]
    started=time.monotonic()
    with (args.output/'materialize.stdout').open('xb') as so,(args.output/'materialize.stderr').open('xb') as se:
        completed=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=120,check=False)
        so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
    terminal={'argv':command,'exit_code':completed.returncode,'stdout_EOF':True,'stderr_EOF':True,
              'elapsed_seconds':time.monotonic()-started,'stdout':pin((args.output/'materialize.stdout').read_bytes()),
              'stderr':pin((args.output/'materialize.stderr').read_bytes())}
    (args.output/'materialize-terminal.json').write_text(json.dumps(terminal,indent=2,sort_keys=True)+'\n')
    assert completed.returncode==0 and terminal['stderr']['bytes']==0
    expected=json.loads((packet/'proof/expected-materialized.json').read_bytes())
    root=args.output/'materialized'
    assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}=={r['path'] for r in expected}|{'inputs.json','report.json'}
    for row in expected:
        p=root/row['path'];assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
        assert stat.S_IMODE(p.stat().st_mode)==row['mode']
    current=json.loads((root/'report.json').read_bytes())
    original=json.loads((restored/'receipts/partition-v4/report.json').read_bytes())
    assert current==original
    assert current['functions']==3788 and not current['modified'] and not current['added'] and len(current['moves'])==21
    bpath=root/'candidate/tools/current_runtime/build.py';B=types.ModuleType('frozen_builder');B.__file__=str(bpath)
    exec(compile(bpath.read_bytes(),str(bpath),'exec'),B.__dict__)
    bodies=B.parse_source((root/'candidate/tools/current_runtime/source/runtime.hepta').read_bytes())['definitions']
    for row in json.loads((packet/'proof/moved-functions.json').read_bytes()):
        raw=(packet/row['path']).read_bytes();assert raw==bodies[row['function']] and pin(raw)=={k:row[k] for k in ('bytes','sha256')}
    receipts=restored/'receipts'
    for version,code in [('v1',1),('v2',1),('v3',1),('v4',0)]:
        base=receipts/('partition-control-'+version);terminal_old=json.loads((base/'terminal.json').read_bytes())
        assert terminal_old['exit_code']==code and not terminal_old['timed_out']
        assert terminal_old['stdout_EOF'] and terminal_old['stderr_EOF']
        for kind in ('stdout','stderr'):assert pin((base/(kind+'.bin')).read_bytes())==terminal_old[kind]
    numerical=json.loads((receipts/'partition-numeric-v1/report.json').read_bytes())
    fill=json.loads((receipts/'partition-fill-comparison-v1/report.json').read_bytes())
    control=json.loads((receipts/'partition-fill21-v1/report.json').read_bytes())
    assert numerical['status']==fill['status']==control['status']=='PASS'
    assert numerical['passed']==44 and numerical['frames']==2918 and fill['passed']==44 and control['passed']==21
    for path,row in inputs.items():
        assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_PUBLIC_SOURCE_MATERIALIZATION_AND_RECORDED_RECEIPTS','archive_files':recovery['files'],
            'production_files_equal':len(expected),'moves':21,'unchanged_runtime_and_core_functions':True,'functions':3788,
            'source_checks_executed':True,'recorded_f64_cases':44,'recorded_fill_reference_cases':44,'recorded_fill_controls':21,
            'recorded_native_cases_reexecuted':False,'raw_numerical_frames_replayed':False,'compiler_executed':False,
            'native_executed':False,'torch_executed':False,'full_native_products_in_this_packet':False,
            'all_public_inputs_unchanged':True,'inputs':inputs,'default_promoted':False,'DAG_implemented':False,
            'source33_qualified':False,'original35_qualified':False,'full_rewrite_complete':False}
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with (args.output/'report.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('status','archive_files','production_files_equal','moves','functions','compiler_executed','native_executed')}))


if __name__=='__main__':main()
