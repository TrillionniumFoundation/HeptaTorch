"""Actual machine watchpoint controls; these are not HeptaTorch numerical tests."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent

def run(command, stem, timeout=45, expected_exit=0):
    start=time.monotonic()
    p=subprocess.run(command,capture_output=True,timeout=timeout)
    (ROOT/(stem+'.stdout')).write_bytes(p.stdout)
    (ROOT/(stem+'.stderr')).write_bytes(p.stderr)
    (ROOT/(stem+'.terminal.json')).write_text(json.dumps(dict(argv=command,exit_code=p.returncode,
        stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),elapsed_seconds=time.monotonic()-start,
        stdout_sha256=hashlib.sha256(p.stdout).hexdigest(),stderr_sha256=hashlib.sha256(p.stderr).hexdigest(),
        stdout_EOF=True,stderr_EOF=True),sort_keys=True,indent=2)+'\n')
    if p.returncode!=expected_exit:
        raise ValueError(stem+' failed: '+p.stderr.decode(errors='replace'))
    return p.stdout

def main():
    binary=ROOT/'probe'
    run(['/usr/bin/cc','-std=gnu11','-O0','-g0','-fno-pie','-no-pie','-Wall','-Wextra','-Werror',
         str(ROOT/'probe.c'),'-o',str(binary)],'compile-probe')
    nm=run(['/usr/bin/nm','-S',str(binary)],'probe-symbols').decode()
    symbol=[r.split()for r in nm.splitlines()if r.endswith(' hia_probe_entry')]
    assert len(symbol)==1
    entry=int(symbol[0][0],16);raw=binary.read_bytes()
    phoff=struct.unpack_from('<Q',raw,32)[0];phsize,phcount=struct.unpack_from('<HH',raw,54)
    offset=None
    for i in range(phcount):
        kind,flags,off,addr,pa,filesz,memsz,align=struct.unpack_from('<IIQQQQQQ',raw,phoff+i*phsize)
        if kind==1 and flags&1 and addr<=entry<addr+filesz:offset=off+entry-addr
    assert offset is not None
    host=json.loads((ROOT/'host-layout.json').read_bytes())
    assert host['offsets']=={'debug_offset':848,'debug_word_bytes':8,'user_bytes':912}
    profile=dict(schema='heptatorch.watchpoint-control-profile.v1',native_sha256=hashlib.sha256(raw).hexdigest(),
        native_bytes=len(raw),entry_address=entry,entry_prefix_hex=raw[offset:offset+64].hex(),
        debug_register_offset=848,debug_word_bytes=8,family_offset=4088,
        argument_convention='rdi points to eight QWORD buffer pairs; state is pair two',
        artificial_control_binary=True,production_hia_execution=False)
    profile_path=ROOT/'probe-profile.json';profile_path.write_text(json.dumps(profile,sort_keys=True,indent=2)+'\n')
    cases=[(0,0),(0,217),(0,220),*[(i,0)for i in range(1,10)],(10,0),(11,0),
           (98,0),(99,0),(20,0),(21,0),(22,0),(23,0)]
    rows=[]
    for mode,family in cases:
        label=f'mode{mode}-family{family}'
        out=ROOT/label
        native=[str(binary),str(mode),str(family)]
        if mode==98:
            native=[sys.executable,'-I','-S','-c',
                    'import subprocess,sys;sys.exit(subprocess.run(sys.argv[1:]).returncode)',str(binary),'0',str(family)]
        if mode==23:
            native=[sys.executable,'-I','-S','-c',
                    'import os,subprocess,sys,signal;p=subprocess.Popen(sys.argv[1:]);'
                    'a=os.waitpid(p.pid,os.WUNTRACED);assert os.WIFSTOPPED(a[1]);os.kill(p.pid,signal.SIGCONT);'
                    'b=os.waitpid(p.pid,os.WUNTRACED);assert os.WIFSTOPPED(b[1]);os.kill(p.pid,signal.SIGCONT);'
                    'sys.exit(p.wait())',str(binary),'23',str(family)]
        command=[sys.executable,'-I','-S','-B',str(ROOT/'watchpoint.py'),'--profile',str(profile_path),
                 '--output',str(out),'--',*native]
        expected_exit=7 if mode==21 else -15 if mode==22 else 0
        run(command,label,expected_exit=expected_exit)
        report=json.loads((out/'report.json').read_bytes())
        expect_valid=mode in (0,10,98,20,23)
        expected_events=18 if mode in (0,98,99,20,21,22,23) else 0 if mode==10 else 2 if mode==11 else 4
        root_exit=-15 if mode==22 else expected_exit
        assert report['root_exit_code']==root_exit and report['complete_frames']==2
        assert report['source_domain_family_preserved']==expect_valid,(mode,'domain')
        assert report['complete_hardware_write_events']==expected_events,(mode,'events')
        assert len({f['args'][4]for f in report['frames']})==2,'both independently allocated state buffers'
        if mode in range(1,10):
            assert all(f['initial_family']==f['final_family']==0 and len(f['violations'])==1 for f in report['frames'])
        rows.append(dict(mode=mode,initial_family=family,expected_valid=expect_valid,
                         observed_domain=report['source_domain_family_preserved'],frames=2,
                         original_root_exit=root_exit,exact_hardware_events=expected_events,
                         report_sha256=hashlib.sha256((out/'report.json').read_bytes()).hexdigest()))
        print(json.dumps(rows[-1]),flush=True)
    result=dict(status='PASS_COMPLETE_MACHINE_CONTROLS',cases=len(rows),rows=rows,
        controls_only=True,production_hia_executed=False,full_qualification=False,
        monitor_sha256=hashlib.sha256((ROOT/'watchpoint.py').read_bytes()).hexdigest(),profile=profile)
    (ROOT/'controls-report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],cases=len(rows))),flush=True)

if __name__=='__main__':main()
