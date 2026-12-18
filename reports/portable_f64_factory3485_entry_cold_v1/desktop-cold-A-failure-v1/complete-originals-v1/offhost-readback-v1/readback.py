"""Independently read the complete fixed failed-cold archive obtained through Git."""
import hashlib,json,os,stat,sys,zipfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-bf-entry-cold-failure-offhost-c10d-v1')
PREFIX='reports/portable_f64_factory3485_entry_cold_v1/desktop-cold-A-failure-v1/complete-originals-v1/'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(value,message):
    if not value: raise AssertionError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def metadata(path): return {key:getattr(path.lstat(),key)for key in FIELDS}
def exact(path,row):
    a=metadata(path)
    need(stat.S_ISREG(a['st_mode']) and a['st_nlink']==1 and not path.is_symlink(),'independent actual input')
    need(stat.S_IMODE(a['st_mode'])==0o644,'actual input mode')
    raw=path.read_bytes()
    need(metadata(path)==a and pin(raw)=={key:row[key]for key in('bytes','sha256')},'complete stable actual bytes')
    need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['sha'],'independent whole Git blob')
    return raw,a
def digest(path):
    h=hashlib.sha256();size=0
    with path.open('rb')as f:
        while True:
            b=f.read(1<<20)
            if not b: break
            h.update(b);size+=len(b)
    return dict(bytes=size,sha256=h.hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated reader')
entries=json.loads((ROOT/'remote-entries.json').read_bytes())
need(len(entries)==67 and len({r['path']for r in entries})==67,'all fixed remote entries')
physical={};observed=[]
for row in entries:
    relative=row['path'].removeprefix(PREFIX)
    need(relative!=row['path'] and not relative.startswith('/') and '..'not in Path(relative).parts,'original namespace')
    path=ROOT/Path(relative).name if relative.startswith('archive-zip/') else ROOT/'metadata'/relative
    raw,meta=exact(path,row)
    physical[str(path)]=meta
    observed.append(dict(path=str(path),repository_path=row['path'],bytes=len(raw),sha256=row['sha256'],git_sha=row['sha'],physical_identity=meta))
index=json.loads((ROOT/'metadata/index.json').read_bytes())
preservation=json.loads((ROOT/'metadata/preservation-report.json').read_bytes())
need(pin((ROOT/'metadata/preservation-report.json').read_bytes())==dict(bytes=139441,sha256='15922da1ca94b2436878d7e2b13da886b50af39206c84e018a1d956b01ea5c9d'),'complete original manifest')
need(index['original_zip']==dict(bytes=55666417,sha256='183f28b9e782f0e2464832563eeefa9478000666ffaab830660138efb90c938c'),'fixed complete ZIP')
archive=ROOT/'complete-originals.zip'
need(not archive.exists(),'new off-host reassembly')
at=0;h=hashlib.sha256()
with archive.open('xb')as f:
    for row in index['archive_parts']:
        need(row['offset']==at,'every contiguous archive byte')
        b=(ROOT/Path(row['path']).name).read_bytes()
        need(pin(b)=={key:row[key]for key in('bytes','sha256')},'all complete parts')
        f.write(b);h.update(b);at+=len(b)
need(dict(bytes=at,sha256=h.hexdigest())==index['original_zip']==digest(archive),'whole independent reassembly')
archive_before=metadata(archive)
with archive.open('rb')as f:
    f.seek(-22,2);ending=f.read()
need(len(ending)==22 and ending[:4]==b'PK\x05\x06' and ending[-2:]==b'\0\0','exact physical ZIP EOF')
expected={}
for name,row in preservation['members'].items():
    need(name and not name.startswith('/') and not any(x in name for x in('\\','\0','\n','\r','\t')) and all(x not in('','.','..')for x in name.split('/')),'safe original member')
    directory=row['type']=='directory'
    need(row['type']in('file','directory'),'original member type')
    member=name+('/'if directory else '')
    need(member not in expected,'unique member')
    expected[member]=(row,(stat.S_IFDIR if directory else stat.S_IFREG)|row['mode'])
need(len(expected)==248 and preservation['files']==222 and preservation['directories']==26,'whole original population')
decoded=[];total=0
with zipfile.ZipFile(archive)as z:
    infos=z.infolist()
    need(not z.comment and len(infos)==len(expected)==len({i.filename for i in infos}) and set(z.namelist())==set(expected),'complete members without omissions or additions')
    for info in infos:
        row,mode=expected[info.filename]
        need(info.create_system==3 and not(info.flag_bits&1) and info.external_attr>>16==mode and info.is_dir()==stat.S_ISDIR(mode),'exact type and original mode')
        want=pin(b'')if row['type']=='directory'else{key:row[key]for key in('bytes','sha256')}
        need(info.file_size==want['bytes'],'original uncompressed size')
        h=hashlib.sha256();size=0
        with z.open(info)as f:
            while True:
                b=f.read(1<<20)
                if not b: break
                h.update(b);size+=len(b)
                need(size<=want['bytes'],'bounded complete member')
        actual=dict(bytes=size,sha256=h.hexdigest())
        need(actual==want,'all original member bytes, CRC and EOF')
        total+=size;decoded.append(dict(name=info.filename,type=row['type'],mode=row['mode'],**actual))
need(total==865596739,'every original uncompressed byte')
need(metadata(archive)==archive_before and digest(archive)==index['original_zip'],'archive unchanged after full read')
for row in entries:
    relative=row['path'][len(PREFIX):]
    path=ROOT/Path(relative).name if relative.startswith('archive-zip/') else ROOT/'metadata'/relative
    _,meta=exact(path,row);need(meta==physical[str(path)],'every remote-recovered input unchanged')
report=dict(schema='entry3485.failed-cold.offhost-complete-readback.v1',status='PASS_COMPLETE_FAILED_COLD_ARCHIVE_OFFHOST_READBACK_ONLY',
    source_commit='66baa3ca7020c931913065c1789177cc7d641640',remote_files=67,archive_parts=54,files=222,directories=26,
    complete_original_file_bytes=total,archive=index['original_zip'],whole_Git_SHA256_equal=True,
    all_member_names_types_modes_CRC_EOF_SHA256_verified=True,all_actual_inputs_physically_unchanged=True,
    inputs=observed,members=decoded,historical_cold_failure_remains_failure=True,
    source_or_cold_or_numerical_gate_reexecuted=False,native_or_Torch_executed=False,
    full_external_source_input_tree_archived=False,original_physical_identity_claimed_for_offhost_copies=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with (ROOT/'offhost-readback.json').open('xb')as f:f.write(raw)
print(json.dumps(dict(status=report['status'],report=pin(raw),files=222,directories=26,raw_file_bytes=total),sort_keys=True),flush=True)
