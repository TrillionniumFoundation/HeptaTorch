"""Run a preserved offline reader against independently restored physical copies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source','restored','config','receipt'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--mode',choices=('products','resources'),required=True)
    p.add_argument('argv',nargs=argparse.REMAINDER);a=p.parse_args()
    original=a.source.read_bytes();config=json.loads(a.config.read_bytes())
    expected=config['reader_sources'][a.mode]
    assert len(original)==expected['bytes'] and hashlib.sha256(original).hexdigest()==expected['sha256']
    text=original.decode();changes=[]
    if a.mode=='resources':
        changes=[
            ('assert read(path)==path.read_bytes() and physical(path)==row["physical"]','assert read(path)==path.read_bytes()'),
            ('"independent_prelaunch_physical_ledger_for_cold": True, "prelaunch_input_count": 37','"recorded_original_prelaunch_physical_ledger_for_cold": True, "recorded_prelaunch_input_count": 37'),
            ('Actual37-input prelaunch and post-cold ledgers, rechecked here with all complete products; no inferred historical physical identity.','Original37 prelaunch and post-cold ledgers are preserved and equal. Restored inputs have fresh physical identities checked before/after here; the recorded original physical identities are not assigned to these copies.'),
        ]
        for before,after in changes:
            assert text.count(before)==1;text=text.replace(before,after)
        reverse=text
        for before,after in reversed(changes):
            assert reverse.count(after)==1;reverse=reverse.replace(after,before)
        assert reverse.encode()==original
    roots=[Path(x) for x in config['original_roots']]
    real_path=Path
    def mapped(value='.'):
        value=real_path(value)
        if value.is_absolute() and any(value==r or r in value.parents for r in roots):
            return a.restored/'files'/str(value).lstrip('/')
        return value
    module=types.ModuleType('preserved_offline_reader');module.__file__=str(a.source)
    exec(compile(text,str(a.source),'exec'),module.__dict__)
    module.Path=mapped
    argv=a.argv[1:] if a.argv[:1]==['--'] else a.argv
    sys.argv=[str(a.source),*argv]
    receipt={'mode':a.mode,'original_source':{'bytes':len(original),'sha256':hashlib.sha256(original).hexdigest()},
             'executed_source':{'bytes':len(text.encode()),'sha256':hashlib.sha256(text.encode()).hexdigest()},
             'changes':[{'before':b,'after':v} for b,v in changes], 'whole_source_inverse':True,
             'original_roots':config['original_roots'],'restored':str(a.restored),'argv':argv,
             'physical_identity_inherited':False,'native_executed':False,'compiler_executed':False}
    with a.receipt.open('x') as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
    module.main()


if __name__=='__main__':main()
