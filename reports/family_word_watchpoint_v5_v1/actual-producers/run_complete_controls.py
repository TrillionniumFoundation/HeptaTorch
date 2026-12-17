"""Run unchanged machine/consumer controls plus a real kernel ordering control."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent


def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def run(argv,label,timeout=180):
    source=Path(argv[0]).resolve().read_bytes()
    start=time.monotonic()
    p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT,env={'PATH':'/usr/bin:/bin'})
    stat=Path(f'/proc/{p.pid}/stat').read_bytes();fields=stat[stat.rfind(b')')+2:].split()
    (ROOT/(label+'.birth.proc-stat')).write_bytes(stat)
    row=dict(argv=argv,pid=p.pid,parent_pid=int(fields[1]),start_ticks=int(fields[19]),
        executable=pin(source),birth_stat=pin(stat),cwd=str(ROOT),timeout_seconds=timeout)
    save(ROOT/(label+'.birth.json'),row)
    try:stdout,stderr=p.communicate(timeout=timeout)
    except BaseException:
        p.kill();stdout,stderr=p.communicate(timeout=30)
        (ROOT/(label+'.stdout')).write_bytes(stdout);(ROOT/(label+'.stderr')).write_bytes(stderr)
        row.update(exit_code=p.returncode,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,forced_cleanup=True)
        save(ROOT/(label+'.terminal.json'),row)
        raise
    (ROOT/(label+'.stdout')).write_bytes(stdout);(ROOT/(label+'.stderr')).write_bytes(stderr)
    row.update(exit_code=p.returncode,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,
        forced_cleanup=False,elapsed_seconds=time.monotonic()-start)
    save(ROOT/(label+'.terminal.json'),row)
    assert Path(argv[0]).resolve().read_bytes()==source
    assert p.returncode==0 and not stderr,(label,row)
    print(json.dumps(dict(label=label,exit_code=p.returncode,stdout_bytes=len(stdout),stderr_bytes=len(stderr))),flush=True)
    return stdout


def main():
    manifest=json.loads((ROOT/'input-manifest.json').read_bytes())
    inputs={r['path']:r for r in manifest['files']}
    for name,row in inputs.items():assert pin((ROOT/name).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    run(['/usr/bin/cc','-std=c11','-O0','-Wall','-Wextra','-Werror',str(ROOT/'host_layout.c'),'-o',str(ROOT/'host-layout')],'compile-host-layout',30)
    raw=run([str(ROOT/'host-layout')],'read-host-layout',30)
    assert json.loads(raw)=={'offsets':{'debug_offset':848,'debug_word_bytes':8,'user_bytes':912}}
    (ROOT/'host-layout.json').write_bytes(raw)
    run([sys.executable,'-I','-S','-B',str(ROOT/'child_first_wait.py'),str(ROOT/'child-first-control')],'child-first-control',30)
    run([sys.executable,'-I','-S','-B',str(ROOT/'run_controls.py')],'original-machine-controls',240)
    run([sys.executable,'-I','-S','-B',str(ROOT/'run_consumer_controls.py')],'original-consumer-controls',180)
    machine=json.loads((ROOT/'controls-report.json').read_bytes())
    consumer=json.loads((ROOT/'consumer-controls-report.json').read_bytes())
    order=json.loads((ROOT/'child-first-control/report.json').read_bytes())
    assert machine['cases']==20 and machine['status']=='PASS_COMPLETE_MACHINE_CONTROLS'
    assert consumer['negative_cases']==16 and consumer['status']=='PASS_INDEPENDENT_TWO_IMAGE_AND_SEMANTIC_CONTROLS'
    assert consumer['complete_consumer']['original_kernel_statuses_independently_replayed'] is True
    assert order['status']=='PASS_REAL_CHILD_STOP_CONSUMABLE_BEFORE_PARENT_FORK_EVENT'
    for name,row in inputs.items():assert pin((ROOT/name).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    result=dict(status='PASS_REGISTERED_WAIT_REAL_MACHINE_AND_UNCHANGED_CONTROLS',
        original_machine_cases=20,original_consumer_negative_cases=16,two_distinct_control_images=True,
        complete_original_sources_unchanged=True,raw_kernel_wait_replay=consumer['complete_consumer'],
        real_child_first_kernel_control=order,input_manifest=pin((ROOT/'input-manifest.json').read_bytes()),
        source_derivation=pin((ROOT/'source-derivation.json').read_bytes()),
        production_hia_executed=False,actual7_qualified=False,actual96_qualified=False,full_pytorch_rewrite_complete=False)
    save(ROOT/'complete-controls-report.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('raw_kernel_wait_replay','real_child_first_kernel_control')}),flush=True)


if __name__=='__main__':main()
