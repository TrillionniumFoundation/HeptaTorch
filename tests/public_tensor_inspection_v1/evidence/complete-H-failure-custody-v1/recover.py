#!/usr/bin/env python3
"""Verify and restore every original public-output byte from failed inspection172."""
import argparse, hashlib, io, json, stat, tarfile, zlib
from pathlib import Path

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--archive',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();raw=a.archive.read_bytes()
    assert pin(raw)==dict(bytes=845623,sha256='191502d4510901fffc5cb29e95be21af666a4ccbf31850dbb6426feab94cf49d')
    z=zlib.decompressobj(31);data=z.decompress(raw)+z.flush()
    assert z.eof and not z.unused_data and not z.unconsumed_tail
    assert pin(data)==dict(bytes=9093120,sha256='f4c156be00db40c8f4051ba390ae3a38d2f948fc9a1d671c74de16a521642812')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    files={}
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:')as tar:
        members=tar.getmembers()
        assert len(members)==1212 and len({m.name for m in members})==1212
        assert all(m.isfile()and not m.name.startswith('/')and '..'not in m.name.split('/')for m in members)
        manifest_raw=tar.extractfile('archive-manifest.json').read();manifest=json.loads(manifest_raw)
        records=manifest['files'];assert len(records)==1211
        assert {m.name for m in members}=={'archive-manifest.json'}|{'files/'+n for n in records}
        for m in members:
            b=tar.extractfile(m).read()
            if m.name=='archive-manifest.json':p=out/'archive-manifest.json'
            else:
                name=m.name[6:];w=records[name]
                assert pin(b)=={k:w[k]for k in ('bytes','sha256')}and m.mode==w['mode']
                p=out/'original'/name;files[name]=pin(b)
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb')as f:f.write(b)
            p.chmod(m.mode)
            assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==m.mode
    assert files['native/report.json']==dict(bytes=1766886,sha256='742d982e284d9d98fa918b78cf6a571e955636a7943e1b21e58eca59fe8b5687')
    assert files['report.json']==dict(bytes=30025,sha256='549c2f592ccb15644cd4bd7d7b0eaca2744f9253cd6c3c32135f28657a8d2c48')
    report=json.loads((out/'original/native/report.json').read_bytes());cases=report['cases']
    assert len(cases)==172 and [r['index']for r in cases]==list(range(172))
    failed=[r for r in cases if r['status']!='PASS'];assert len(failed)==33
    assert all("'actual': 9, 'expected': 0"in r['error']and 'self.release(source)'in r['error']for r in failed)
    assert all(r['status']=='PASS'for r in cases[156:])
    assert sum(r['observation']['snapshot_count']for r in cases[156:])==56
    assert all(r['process']['exit_code']==0 and r['process']['stdout_EOF']and r['process']['stderr_EOF']and not r['process']['forced_cleanup']for r in cases)
    result=dict(status='PASS_COMPLETE_ORIGINAL_FAILURE_RECOVERY',archive=pin(raw),uncompressed_tar=pin(data),
        archive_members=1212,complete_original_files=1211,original_run_status=report['status'],
        cases=172,passed=139,failed=33,failed_indices=[r['index']for r in failed],
        all_failed_at_existing_public_base_release_with_status9=True,original_leaf_cases_passed=16,
        original_leaf_snapshots=56,original_frames=sum(r['frames']for r in cases),
        entire_original_reports_and_public_streams_restored=True,native_executed=False,Torch_executed=False,
        Owner_capture_executed=False,original_failure_preserved=True,original14_qualified=False,original35_qualified=False)
    with (out/'readback.json').open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
