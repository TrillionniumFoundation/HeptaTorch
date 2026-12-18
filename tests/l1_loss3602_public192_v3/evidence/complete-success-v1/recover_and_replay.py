#!/usr/bin/env python3
"""Restore complete recorded files and run the unchanged L1 data-only comparer."""
from pathlib import Path
import argparse,base64,hashlib,io,json,os,stat,subprocess,sys,tarfile,zlib

def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def restore(archive,dest,want_archive,want_index,want_files,want_objects,want_tar=None):
    packed=archive.read_bytes();need(pin(packed)==want_archive,'whole compressed archive')
    d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole gzip CRC and EOF')
    if want_tar is not None:need(pin(raw)==want_tar,'whole TAR')
    dest.mkdir(exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
        ib=tf.extractfile('index.json').read();need(pin(ib)==want_index,'whole archive index')
        index=json.loads(ib);rows=index['files'];need(len(rows)==want_files and len({r['path'] for r in rows})==want_files,'complete unique file population')
        expected={'index.json'}|{'objects/'+r['sha256'] for r in rows};members=tf.getmembers()
        need(len(members)==len(expected)==want_objects+1 and {m.name for m in members}==expected and all(m.isfile() and not m.issym() and not m.islnk() for m in members),'all exact ordinary TAR objects')
        blobs={}
        for row in rows:
            q=Path(row['path']);need(not q.is_absolute() and '..' not in q.parts and 0<=row['mode']<=0o777,'safe exact relative file')
            digest=row['sha256']
            if digest not in blobs:blobs[digest]=tf.extractfile('objects/'+digest).read()
            b=blobs[digest];need(pin(b)==dict(bytes=row['bytes'],sha256=digest),'whole logical file')
            target=dest/q;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream:stream.write(b)
            target.chmod(row['mode'])
            need(target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==row['mode'],'whole restored bytes and mode')
        for row in rows:need(pin((dest/row['path']).read_bytes())==dict(bytes=row['bytes'],sha256=row['sha256']),'complete second read')
    return index,dict(archive=pin(packed),tar=pin(raw),index=pin(ib),files=len(rows),objects=want_objects,logical_bytes=sum(row['bytes'] for row in rows),all_whole_file_bytes_and_modes_verified=True)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated recovery')
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('archive','reference-archive','comparer','output'):parser.add_argument('--'+name,type=Path,required=True)
    a=parser.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    a.output.mkdir(parents=True,exist_ok=False)
    comparer_pin=dict(bytes=14817,sha256='e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d')
    need(pin(a.comparer.read_bytes())==comparer_pin,'unchanged original whole comparer')
    success,sp=restore(a.archive,a.output/'success',dict(bytes=802546,sha256='7cc5fe244d64ac7295048119341728d6929b050775f0c51e28459d4cfb35f8fb'),dict(bytes=681777,sha256='f392cae776fe859587d6929754b778c143e1ef93eee8b3f001ef41e883848dae'),1588,990,dict(bytes=8919040,sha256='3e86f718b6341ed739e150a31bb425a7af74746968730d73eb46bf0032c2fc66'))
    reference,rp=restore(a.reference_archive,a.output/'reference',dict(bytes=1959189,sha256='446103b283024c4d5f95b81481d67f38b88ee179d0097bc49779d38140df5903'),dict(bytes=5139,sha256='8b57489361f32509acbccde050607de7fb610e1e0c8926bc77148958f23f195b'),28,25)
    old_raw=(a.output/'success/pure/observed/report.json').read_bytes()
    need(pin(old_raw)==dict(bytes=283671,sha256='377348ba87ba4d87b30ff11e713d8e29f7e3d13ed58e98b00bc9601947988473'),'complete actual successful comparison')
    old=json.loads(old_raw);out=a.output/'replayed'
    native=a.output/'success/native';ref=a.output/'reference'
    argv=[sys.executable,'-I','-S','-B',str(a.comparer),'--reference-root',str(ref/'actual'),'--native-root',str(native/'observed'),'--native-source',str(native/'package'),'--reference-source',str(ref/'package'),'--output',str(out),'--expected-reference-sha256','67f84c76d46cc46415dfff7da4179bf25b9d2bcc42e2ce42ccfa60b7ec04157c','--expected-native-report-sha256','39942efc72bd08d4549e3be4ec9641fd56d9fa5e1cc553255edb91347da93af6','--expected-self-sha256',comparer_pin['sha256']]
    save(a.output/'request.json',dict(argv=argv,cwd=str(a.output),timeout_seconds=1800,comparer=comparer_pin,scope='unchanged data-only original comparer'))
    p=subprocess.run(argv,cwd=a.output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
    for name,b in [('stdout.bin',p.stdout),('stderr.bin',p.stderr)]:
        with (a.output/name).open('xb') as stream:stream.write(b)
    save(a.output/'process.json',dict(exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True))
    need(p.returncode==0 and p.stderr==b'','actual original pure comparer')
    new_raw=(out/'report.json').read_bytes();new=json.loads(new_raw)
    remapped={};mapping={}
    old_comparer='/tmp/HeptaTorch-root-l1-public192-pure-v3-compare.py'
    for name,value in new['inputs'].items():
        if name==str(a.comparer):target=old_comparer
        elif name.startswith(str(native)+'/'):target=success['root_paths']['native']+name[len(str(native)):]
        elif name.startswith(str(ref)+'/'):target=reference['source_root']+name[len(str(ref)):]
        else:raise ValueError('unaccounted relocated input '+name)
        need(target not in remapped,'unique whole-input relocation')
        remapped[target]=value;mapping[name]=target
    need(remapped==old['inputs'],'all original complete input names and pins')
    normalized=dict(new);normalized['inputs']=remapped
    normalized_raw=(json.dumps(normalized,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    need(normalized==old and normalized_raw==old_raw,'every original comparison field and byte after input-path relocation')
    for folder,idx in [(a.output/'success',success),(a.output/'reference',reference)]:
        for row in idx['files']:need(pin((folder/row['path']).read_bytes())==dict(bytes=row['bytes'],sha256=row['sha256']),'all recovered inputs unchanged after replay')
    need(pin(a.comparer.read_bytes())==comparer_pin,'unchanged original comparer after replay')
    save(a.output/'input-path-relocation.json',mapping)
    proof=dict(schema='heptatorch.complete-l1-public192-primary-recovery-and-replay.v1',status='PASS_ALL1616_ORIGINAL_FILES_AND_UNCHANGED_PUBLIC192_REPLAY',success_capture=sp,original_reference_capture=rp,comparer=comparer_pin,original_comparison=pin(old_raw),replayed_comparison=pin(new_raw),input_count=len(new['inputs']),all_original_input_paths_and_pins_equal_after_explicit_relocation=True,every_comparison_field_equal=True,full_original_report_byte_equal_after_only_input_key_relocation=True,cases=new['cases'],cycles=new['cycles'],frames=new['frames'],counts=new['counts'],difference_count=new['difference_count'],original_policy_unchanged=True,all_64bit_observation_words_preserved=True,HIA_native_executed=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
    save(a.output/'recovery-and-replay.json',proof);print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=='__main__':main()
