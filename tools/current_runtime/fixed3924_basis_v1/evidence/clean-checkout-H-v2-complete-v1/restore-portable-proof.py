"""Restore the sealed H decoder proof and check all 3,544 original identity joins."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, io, json, lzma, os, stat, sys, tarfile

SPECS = {
    'portable-recovery-H': dict(bytes=195308, sha256='20efd3820dbf3dde74e8d64e972acf8666f2bdea5c435dd60716ee8797372eb7'),
    'independent': dict(bytes=239516, sha256='2b75ef5d9a72b849ac6d7297e4d56ed41d77c2a50a7ef41ca76cddd9edc6e67c'),
}
ORIGINAL_MANIFEST = dict(bytes=1398728, sha256='b24325bacde8bca4ba8c3248c70f73a19266de6f6967e133c971b470c6b3922d')
PROOF_MANIFEST = dict(bytes=3912, sha256='dfde486878c2e97a91baf5e960edda8dec979387acba25351884335825aee93a')
DECODER = dict(bytes=9175, sha256='dd0dcc78c037ecaef0d4b81e242bc832f16e987c7e37ca9546e309a7c43a3a4a')
H_ROOT = '/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2-publication-recovery-v1'

def need(v, m):
    if not v: raise ValueError(m)

def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s): return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(p):
    before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),'regular complete input')
    b=p.read_bytes();need(physical(before)==physical(p.lstat()),'unchanged complete input');return b

def relative(name):
    need(type(name)is str and name and '\\'not in name,'ordinary relative name')
    p=PurePosixPath(name)
    need(not p.is_absolute() and '..'not in p.parts and '.'not in p.parts and p.as_posix()==name,'closed relative path')
    return p

def save(p,b,mode=0o644):
    need(type(mode)is int and 0<=mode<=0o777,'ordinary file mode')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode,'complete restored bytes and mode')
    return dict(**pin(b),mode=mode,new_physical=physical(p.stat()))

def archive(packet,output,kind):
    root=packet/kind;spec=SPECS[kind];index=json.loads(read(root/'transport-index.json'))
    need(index['schema']=='heptatorch.fixed3924.complete-H-transport.v1' and index['kind']==kind
         and index['archive']==spec and index['chunk_bytes']==49152,'fixed complete transport contract')
    need(len(index['parts'])==(spec['bytes']+49151)//49152,'complete part population')
    pieces=[]
    for i,row in enumerate(index['parts']):
        name='parts/part-%04d.json'%i;need(row['path']==name,'canonical part order')
        raw=read(root/name);need(pin(raw)==row['encoded'],'complete encoded part')
        q=json.loads(raw);piece=base64.b64decode(q['data_base64'],validate=True)
        need(q['schema']=='heptatorch.fixed3924.complete-H-part.v1' and q['kind']==kind
             and q['index']==i and q['offset']==i*49152 and q['raw']==pin(piece)
             and len(piece)==min(49152,spec['bytes']-i*49152),'complete decoded part')
        pieces.append(piece)
    compressed=b''.join(pieces);need(pin(compressed)==spec,'entire fixed XZ archive')
    save(output/(kind+'.tar.xz'),compressed)
    decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed)
    need(decoder.eof and decoder.unused_data==b'','strict XZ CRC and single EOF')
    return tarfile.open(fileobj=io.BytesIO(raw),mode='r:')

def closed_members(tar,names):
    members=tar.getmembers()
    need(len(members)==len(names) and len({m.name for m in members})==len(members)
         and {m.name for m in members}==set(names) and all(m.isfile() for m in members),'closed ordinary archive members')
    for m in members:relative(m.name)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
    packet=args.packet.resolve(strict=True);output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    with archive(packet,output,'independent')as meta:
        mraw=meta.extractfile('metadata-manifest.json').read()
        need(pin(mraw)==dict(bytes=3722,sha256='211cf7a98d04055658c7d040e3e99ba3fe8dd6262ee8cfbad9d92ce11d1c22e6'),'fixed complete independent manifest')
        manifest=json.loads(mraw);rows=manifest['files']
        closed_members(meta,['metadata-manifest.json']+[r['path']for r in rows])
        for row in rows:
            member=meta.getmember(row['path']);b=meta.extractfile(member).read()
            need(pin(b)=={k:row[k]for k in('bytes','sha256')} and member.mode==row['mode'],'all independent metadata bytes and modes')
        original_raw=meta.extractfile('original-manifest.json').read()
        need(pin(original_raw)==ORIGINAL_MANIFEST,'entire original manifest')
    original=json.loads(original_raw)
    need(original['logical_files']==len(original['files'])==3544 and original['logical_bytes']==390521208,'original census')
    originals={r['path']:r for r in original['files']};need(len(originals)==3544,'unique original names')
    with archive(packet,output,'portable-recovery-H')as proof:
        mraw=proof.extractfile('manifest.json').read();need(pin(mraw)==PROOF_MANIFEST,'entire fixed H proof manifest')
        manifest=json.loads(mraw);rows=manifest['files']
        need(manifest['schema']=='heptatorch.fixed3924.H-portable-recovery-products.v1'
             and manifest['logical_files']==len(rows)==8 and manifest['logical_bytes']==2070274
             and manifest['all_3544_restored_payloads_reconstructible_from_original_XZ'] is True
             and manifest['old_Primary_portable_ledger_lost_after_reset'] is True
             and manifest['native_or_Torch_executed'] is False,'complete finite H proof scope')
        closed_members(proof,['manifest.json']+[r['path']for r in rows])
        payload={};restored=[]
        save(output/'proof/manifest.json',mraw)
        for row in rows:
            member=proof.getmember(row['path']);b=proof.extractfile(member).read()
            need(pin(b)=={k:row[k]for k in('bytes','sha256')} and member.mode==row['mode'],'all proof bytes and modes')
            payload[row['path']]=b
            restored.append(dict(path=row['path'],recorded_H_physical=row['physical'],**save(output/'proof'/relative(row['path']),b,row['mode'])))
    need(pin(payload['source/decoder.executed.py'])==DECODER,'the unchanged public decoder actually executed')
    ledger=json.loads(payload['portable-restoration/restoration-ledger.json'])
    need(ledger['logical_files']==len(ledger['files'])==3544 and ledger['logical_bytes']==390521208
         and ledger['qualification_transferred'] is False,'complete newly restored population')
    seen=set()
    for row in ledger['files']:
        name=row['path'];need(name in originals and name not in seen,'one join per original');seen.add(name)
        old=originals[name]
        need(all(row[k]==old[k]for k in('path','bytes','sha256','mode'))
             and row['recorded_original_physical']==old['physical'],'complete original bytes, modes and identity join')
        new=row['new_physical']
        need(len(new)==7 and all(type(n)is int for n in new) and stat.S_ISREG(new[2])
             and stat.S_IMODE(new[2])==row['mode'] and new[3]==1 and new[4]==row['bytes']
             and new[:2]!=old['physical'][:2],'distinct actual restored regular file identity')
    need(seen==set(originals) and sum(r['bytes']for r in ledger['files'])==390521208,'full original identity population')
    terminal=json.loads(payload['control/terminal.json']);report=json.loads(payload['portable-restoration/report.json'])
    need(terminal['exit_code']==0 and terminal['stdout_EOF'] is terminal['stderr_EOF'] is True
         and terminal['stdout']==pin(payload['control/stdout']) and terminal['stderr']==pin(payload['control/stderr'])
         and payload['control/stderr']==b'' and json.loads(payload['control/stdout'])==report,'actual decoder complete terminal and streams')
    need(report['status']=='PASS_COMPLETE_PORTABLE_ORIGINAL_AND_INDEPENDENT_RESTORATION'
         and report['original_files']==3544 and report['independent_metadata_files']==8
         and report['recorded_actual_public_cases']==363 and report['recorded_actual_native_tools']==64
         and report['native_or_Torch_or_network_executed'] is False
         and report['restored_physical_qualification_transferred'] is False,'unchanged finite actual report')
    request=json.loads(payload['control/request.json'])
    need(request['argv']==['/usr/bin/python3','-I','-S','-B',H_ROOT+'/source/decoder.executed.py',
                          '--packet',H_ROOT+'/packet','--output',H_ROOT+'/restored']
         and request['decoder']==DECODER and request['timeout_seconds']==1200
         and request['executes_only_Python_decoder'] is True
         and request['original_H_native_363_not_replayed'] is True,'exact actual pure decoder request')
    answer=dict(schema='heptatorch.fixed3924.H-portable-proof-pure-readback.v1',
        status='PASS_COMPLETE_NEW_H_PORTABLE_PROOF_AND_ALL_3544_IDENTITY_JOINS',
        original_files=3544,original_logical_bytes=390521208,proof_files=8,
        proof_archive=SPECS['portable-recovery-H'],proof_manifest=PROOF_MANIFEST,
        complete_original_identity_joins=True,complete_proof_bytes_and_modes=True,
        old_Primary_portable_proof_raw_custody='INCOMPLETE_AFTER_RESET',
        native_or_Torch_or_network_executed=False,restored_physical_qualification_transferred=False,
        default_runtime_promoted=False,full_pytorch_rewrite_complete=False,restored_metadata_files=restored)
    save(output/'report.json',enc(answer));print(json.dumps({k:v for k,v in answer.items()if k!='restored_metadata_files'},sort_keys=True))
    return 0

if __name__=='__main__':raise SystemExit(main())
