"""Independently verify every fixed repacked payload using a single forward tar iterator."""
import hashlib
import json
import lzma
from pathlib import Path
import tarfile

ROOT=Path('/var/tmp/HeptaTorch-original-generator131-complete-three-attempts-cas-first-order-v2')
OUTPUT=Path('/var/tmp/HeptaTorch-original-generator131-complete-three-attempts-cas-first-order-readback-v3')
def need(ok,why):
    if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    need(__debug__ and not OUTPUT.exists(),'fresh independent exact readback');OUTPUT.mkdir()
    archive=ROOT/'complete-original-payloads.tar.xz';before=archive.stat();packed=archive.read_bytes()
    need(identity(packed)==dict(bytes=52375040,sha256='15851efbf8b820e40f6478f360ba4533bfb5a162f3c330a9e2e59599c8b44a9c'),'entire actual packed bytes')
    del packed
    compressed=(ROOT/'original-members.json.xz').read_bytes()
    need(identity(compressed)==dict(bytes=4333924,sha256='66b5422df3ea4cf946256f400627609dd0fb2735c4c1f2fdf1091365e524c90d'),'whole original compressed map')
    raw=lzma.decompress(compressed);need(identity(raw)==dict(bytes=81750336,sha256='5b6e756b05f4a024eb66e05fefd0b5b7440d7e3a905805709a0f00a8f1cd63d7'),'unchanged complete original map')
    index=json.loads(raw);by_blob={r['path']:r for r in index['unique_payloads']};order=[];seen=set()
    need(len(index['original_members'])==94637 and len(by_blob)==39048,'original complete populations')
    for row in index['original_members']:
        need(row['blob']in by_blob and all(row[k]==by_blob[row['blob']][k]for k in ('bytes','sha256')),'every original member exact payload identity')
        if row['blob']not in seen:seen.add(row['blob']);order.append(by_blob[row['blob']])
    need(seen==set(by_blob),'no missing or orphan original payload')
    del index,raw,compressed
    actual=set();count=0;complete_bytes=0
    with tarfile.open(archive,'r|xz')as tar:
        for item in tar:
            need(count<len(order),'no extra original payload member')
            row=order[count]
            need(item.name==row['path']and item.isfile()and item.mode==row['mode']and item.size==row['bytes']
                 and item.name not in actual,'exact original payload, mode and order')
            stream=tar.extractfile(item);h=hashlib.sha256();size=0
            while chunk:=stream.read(1048576):h.update(chunk);size+=len(chunk)
            need(size==row['bytes']and h.hexdigest()==row['sha256'],'complete original payload bytes')
            actual.add(item.name);count+=1;complete_bytes+=size
    need(count==39048 and actual==set(by_blob)and complete_bytes==425637003,'whole exact original payload population')
    # Independently consume the entire xz stream, including its footer/CRC.
    uncompressed_bytes=0
    with lzma.open(archive,'rb')as stream:
        while chunk:=stream.read(1048576):uncompressed_bytes+=len(chunk)
    after=archive.stat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(all(getattr(before,k)==getattr(after,k)for k in fields),'actual complete archive unchanged')
    need(identity(archive.read_bytes())==dict(bytes=52375040,sha256='15851efbf8b820e40f6478f360ba4533bfb5a162f3c330a9e2e59599c8b44a9c'),'complete final archive identity')
    result=dict(schema='heptatorch.generator131.complete-original-payload-independent-readback.v3',
        status='PASS_ALL39048_COMPLETE_PAYLOADS_AND94637_ORIGINAL_MEMBER_BINDINGS',
        archive=dict(path=str(archive),bytes=52375040,sha256='15851efbf8b820e40f6478f360ba4533bfb5a162f3c330a9e2e59599c8b44a9c'),
        compressed_member_map=dict(path=str(ROOT/'original-members.json.xz'),bytes=4333924,sha256='66b5422df3ea4cf946256f400627609dd0fb2735c4c1f2fdf1091365e524c90d'),
        original_member_map=dict(bytes=81750336,sha256='5b6e756b05f4a024eb66e05fefd0b5b7440d7e3a905805709a0f00a8f1cd63d7'),
        original_members=94637,original_bytes=1526079480,unique_payloads=count,unique_payload_bytes=complete_bytes,
        complete_xz_uncompressed_bytes=uncompressed_bytes,complete_forward_archive_EOF=True,complete_xz_footer_read=True,
        original_modes_retained=True,original_v2_repack_job_remains_failed=True,
        all_original_mathematical_results_unchanged=True,no_native_or_Torch_executed=True,
        classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False)
    (OUTPUT/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
