"""Restore only original hashed missing support members from their exact sources."""
from pathlib import Path, PurePosixPath
import base64,csv,hashlib,json,stat,urllib.request,zipfile

OLD=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
PREFIX=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle')
ROOT=Path('/tmp/HeptaTorch-original35-ai395-original-support-recovery-v3')
SITE=PREFIX/'lib/python3.12/site-packages'

def digest(raw):return hashlib.sha256(raw).hexdigest()
def expected(row):
    algorithm,word=row['hash'].split('=',1);assert algorithm=='sha256'
    return base64.urlsafe_b64decode(word+'='*((-len(word))%4)).hex()
def save(path,raw,mode):
    assert not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
    path.chmod(mode)
def main():
    ROOT.mkdir(exist_ok=False)
    raw=(PREFIX.parent/'support-record-readiness.json').read_bytes()
    assert len(raw)==7472436 and digest(raw)=='d72a8d1708e6ffe966a62c959b8c55d8943723485c8dc3ec19aacfb8e35ab3d7'
    readiness=json.loads(raw);missing={r['path']:r for r in readiness['missing']if r['hash']};assert len(missing)==34
    reports={}
    for name,want in [('pytorch-install.json','f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c'),('pytorch-reference-support-install.json','74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948')]:
        raw=(OLD/'HeptaTorch/build'/name).read_bytes();assert digest(raw)==want
        save(ROOT/name,raw,0o644);reports[name]=json.loads(raw)
    restored={};downloads=[]
    external={name:row for name,row in missing.items() if name.startswith('../../../')}
    missing={name:row for name,row in missing.items() if name not in external}
    assert len(missing)==25 and len(external)==9
    for package in('numpy','markupsafe'):
        source_report='pytorch-reference-support-install.json' if package=='numpy' else 'pytorch-install.json'
        rows=[r for r in reports[source_report]['install']if r['metadata']['name'].lower()==package];assert len(rows)==1
        if package=='numpy':
            original_rows=[r for r in reports['pytorch-install.json']['install']if r['metadata']['name'].lower()==package]
            assert len(original_rows)==1 and original_rows[0]==rows[0], 'both complete original NumPy pip rows agree'
        row=rows[0];info=row['download_info'];url=info['url'];archive=ROOT/(package+'.whl')
        with urllib.request.urlopen(url,timeout=45)as response,archive.open('xb')as out:
            http=dict(status=response.status,resolved_url=response.url,headers=list(response.headers.items()))
            while block:=response.read(1048576):out.write(block)
        raw=archive.read_bytes();observed=digest(raw)
        if package=='numpy':assert observed=='0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28'==info['archive_info']['hashes']['sha256']
        downloads.append(dict(name=package,version=row['metadata']['version'],url=url,archive_bytes=len(raw),archive_sha256=observed,original_archive_info=info['archive_info'],http=http))
        overlap=0
        with zipfile.ZipFile(archive)as wheel:
            for item in wheel.infolist():
                if item.is_dir():continue
                rel=PurePosixPath(item.filename);assert not rel.is_absolute()and'..'not in rel.parts
                name=rel.as_posix();raw=wheel.read(item)
                if name.endswith('.dist-info/RECORD'):continue
                target=SITE/name
                if target.exists():
                    assert not target.is_symlink()and target.read_bytes()==raw,'original support overlap changed: '+name
                    overlap+=1;continue
                assert name in missing,'no new unrecorded support file'
                prior=missing[name];assert len(raw)==int(prior['bytes'])and digest(raw)==expected(prior)
                mode=(item.external_attr>>16)&0o777&~0o022;save(target,raw,mode)
                restored[name]=dict(source=str(archive),member=name,bytes=len(raw),sha256=digest(raw),mode=mode,original_record_sha256=prior['record_sha256'])
        downloads[-1]['whole_existing_members_equal_original_wheel']=overlap
    assert set(restored)==set(missing)
    for name,row in missing.items():
        raw=(SITE/name).resolve().read_bytes();assert len(raw)==int(row['bytes'])and digest(raw)==expected(row)
    report=dict(schema='heptatorch.original35.original-support-hashed-members-restored.v3',status='PASS_ALL25_ORIGINAL_HASHED_MISSING_SUPPORT_LIBRARY_MEMBERS_RESTORED',external_original_script_and_manpage_records_still_missing=external,prefix=str(PREFIX),restored=restored,downloads=downloads,unhashed_missing_bytecode_records=6083,original_pip_reports_unchanged=True,Torch_executed=False,native_executed=False,oracle_qualification_transferred=False)
    raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();save(ROOT/'report.json',raw,0o644)
    print(json.dumps(dict(status=report['status'],restored_count=len(restored),report_bytes=len(raw),report_sha256=digest(raw),prefix=str(PREFIX),Torch_executed=False),sort_keys=True),flush=True)

if __name__=='__main__':main()
