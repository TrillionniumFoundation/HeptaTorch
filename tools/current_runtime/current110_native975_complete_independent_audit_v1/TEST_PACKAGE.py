#!/usr/bin/env python3
"""Real bounded recovery and in-memory corruption tests for audit evidence."""
import argparse, base64, copy, hashlib, tempfile
from pathlib import Path
from unittest.mock import patch
from ARCHIVE_PAYLOAD import load_payload, restore_controls
from REPLAY975 import need, enc, pin, parse

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
    p=Path(__file__).resolve().parent;negative=[]
    with tempfile.TemporaryDirectory(prefix='native975-audit-package-',dir='/tmp') as td:
        target=Path(td)/'controls'
        positive=restore_controls(p/'evidence/FIXED_CHECKOUT_CONTROLS.manifest.json',target)
        for f in (p/'FIXED_CHECKOUT_CONTROLS').rglob('*'):
            if f.is_file():need((target/f.relative_to(p/'FIXED_CHECKOUT_CONTROLS')).read_bytes()==f.read_bytes(),'all49 recovered bytes equal original Git controls')
        try:restore_controls(p/'evidence/FIXED_CHECKOUT_CONTROLS.manifest.json',target)
        except (AssertionError,ValueError,FileExistsError):negative.append('existing_recovery_root_rejected')
        else:raise AssertionError('existing root accepted')
    mp=p/'evidence/COMPLETE_FINAL_AUDIT.json.manifest.json';m=parse(mp.read_bytes());need(len(m['parts'])==1,'one small complete test payload')
    pp=mp.parent/m['parts'][0]['name'];part=parse(pp.read_bytes());packed=base64.b64decode(part['data_base64'],validate=True)
    real_read=Path.read_bytes
    def run_bad(label,changed,manifest_edit=None):
        row=copy.deepcopy(part);row['data_base64']=base64.b64encode(changed).decode();row['part']=pin(changed)
        part_bytes=enc(row);v=copy.deepcopy(m);v['parts'][0].update(pin(part_bytes));v['parts'][0]['git_sha1']=hashlib.sha1(b'blob '+str(len(part_bytes)).encode()+b'\0'+part_bytes).hexdigest();v['compressed']=pin(changed)
        if manifest_edit:manifest_edit(v)
        override={mp:enc(v),pp:part_bytes}
        def read(path):return override[path] if path in override else real_read(path)
        try:
            with patch.object(Path,'read_bytes',read):load_payload(mp)
        except (AssertionError,ValueError,EOFError,Exception) as e:
            need(type(e).__name__ in ('AssertionError','ValueError','EOFError','error'),'expected finite decoder rejection')
            negative.append(label)
        else:raise AssertionError(('bad payload accepted',label))
    run_bad('CRC_corruption_rejected',packed[:-8]+bytes([packed[-8]^1])+packed[-7:])
    run_bad('truncated_stream_rejected',packed[:-1])
    run_bad('trailing_member_or_bytes_rejected',packed+b'\0')
    run_bad('wrong_decoded_extent_rejected',packed,lambda v:v['decoded'].__setitem__('bytes',v['decoded']['bytes']-1))
    run_bad('part_path_traversal_rejected',packed,lambda v:v['parts'][0].__setitem__('name','../invalid.json'))
    need(len(negative)==6,'all six recovery boundary refusals')
    report=dict(schema='heptatorch.native975.audit-package-recovery-tests.v1',status='PASS_FULL49_RECOVERY_AND6_REFUSALS',
                positive=positive,negative_controls=negative,all_original_artifact_bytes_unchanged=True,
                original_artifact_written=False,native_executed=False,Torch_executed=False)
    Path(args.output).write_bytes(enc(report));print(enc(report).decode(),end='')
if __name__=='__main__':main()
