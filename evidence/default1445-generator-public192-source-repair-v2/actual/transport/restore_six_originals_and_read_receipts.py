#!/usr/bin/env python3
"""Restore the six actual1194f outputs and all original transport read SDKs. No execution gates."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat,zlib

def need(v,m):
    if not v:raise ValueError('1194f immutable evidence restoration: '+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def whole(p,pin):
    a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link source')
    h=hashlib.sha256();n=0
    with p.open('rb')as f:
        for b in iter(lambda:f.read(65536),b''):n+=len(b);h.update(b)
    z=p.lstat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns,z.st_mode),'stable source')
    need(n==pin['bytes']and h.hexdigest()==pin['sha256'],'whole immutable file pin')
def safe(root,name):
    need(name==Path(name).name and name not in ('','.','..'),'one fixed member basename')
    return root/name
def create(p,b):
    with p.open('xb')as f:f.write(b)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    root=a.source_root.resolve(strict=True);m=json.loads(a.manifest.read_bytes())
    need(m['schema']=='heptatorch.generator1194f.six-actual-compressed-files-publication-manifest.v1'and len(m['files'])==6,'exact six original source metadata members')
    out=a.output.resolve();out.mkdir(parents=False,exist_ok=False);(out/'originals').mkdir();(out/'read-sdk').mkdir()
    ip=safe(root,m['index']['name']);whole(ip,m['index']);index=json.loads(ip.read_bytes())
    need(index['source_files']==6 and index['source_bytes']==46919673 and len(index['files'])==6,'complete actual producer index')
    whole(safe(root,m['actual_report']['name']),m['actual_report'])
    report_raw=safe(root,m['actual_report']['name']).read_bytes()
    look={};restored=[];parts=0
    for i,f in enumerate(m['files']):
        need(f['ordinal']==i,'fixed member order');ix=index['files'][i];encpath=safe(root,f['base64']['name']);whole(encpath,f['base64'])
        offset=0
        with encpath.open('rb')as src:
            for p in ix['parts']:
                need(p['offset']==offset and offset%3==0,'complete contiguous original part extent')
                start=(offset//3)*4;src.seek(start);encoded=src.read(p['bytes'])
                need(len(encoded)==p['bytes']and sha(encoded)==p['sha256'],'exact actual original encoded part')
                raw=base64.b64decode(encoded,validate=True)
                need(len(raw)==p['decoded_bytes']and sha(raw)==p['decoded_sha256'],'exact actual original decoded part')
                need(p['path']not in look,'unique complete original part');look[p['path']]=p
                offset+=len(raw);parts+=1
        need(offset==ix['compressed_bytes']==f['compressed']['bytes'],'complete compressed extent')
        target=out/'originals'/('%04d-'%i+Path(ix['original']['path']).name)
        decoder=zlib.decompressobj();ch=hashlib.sha256();oh=hashlib.sha256();cn=on=0
        with encpath.open('rb')as src,target.open('xb')as dst:
            for encoded in iter(lambda:src.read(60000),b''):
                raw=base64.b64decode(encoded,validate=True);ch.update(raw);cn+=len(raw);pending=raw
                while pending:
                    b=decoder.decompress(pending,65536);pending=decoder.unconsumed_tail
                    need(not decoder.unused_data,'no trailing compressed stream')
                    on+=len(b);need(on<=ix['original']['bytes'],'bounded exact original byte count');oh.update(b);dst.write(b)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'complete original zlib stream')
        need(cn==ix['compressed_bytes']and ch.hexdigest()==ix['compressed_sha256']==f['compressed']['sha256'],'whole original compressed byte pin')
        need(on==ix['original']['bytes']==f['original']['bytes']and oh.hexdigest()==ix['original']['sha256']==f['original']['sha256'],'whole restored original identity')
        os.chmod(target,ix['original']['mode']);whole(target,f['original'])
        restored.append(dict(path=str(target),bytes=on,sha256=oh.hexdigest(),mode=ix['original']['mode']))
    need(parts==177,'complete original part denominator')
    lp=safe(root,m['read_receipts']['name']);whole(lp,m['read_receipts']);ledger=json.loads(lp.read_bytes())
    need(ledger['all_whole_original_SDK_inverses_exact']is True and len(ledger['receipts'])==46,'complete original SDK denominator')
    covered=set();success=errors=report_reads=0
    for r in ledger['receipts']:
        compact=r['compact_text'].encode();need(len(compact)==r['compact']['bytes']and sha(compact)==r['compact']['sha256'],'whole lossless SDK template')
        raw=compact
        for e in reversed(r['substitutions']):
            with safe(root,e['base64_name']).open('rb')as f:f.seek(e['base64_offset']);b=f.read(e['bytes'])
            token=e['token'].encode();need(len(b)==e['bytes']and sha(b)==e['sha256']and raw.count(token)==1,'one exact inverse payload site')
            raw=raw.replace(token,b,1)
        need(len(raw)==r['original']['bytes']and sha(raw)==r['original']['sha256'],'complete original raw SDK restored')
        need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['original']['git_sha1'],'complete original SDK Git identity')
        create(safe(out/'read-sdk',r['name']),raw)
        sdk=json.loads(raw)
        if sdk.get('isError',False):
            need(r['outcome']=='ORIGINAL_READ_ERROR_RETAINED'and not r['substitutions'],'exact original read failure retained');errors+=1;continue
        success+=1;content=[v['text']for v in sdk['content']if v['type']=='text'];need(len(content)==1,'one complete actual read response')
        read=json.loads(content[0]);need(read['truncated']is False,'complete original read')
        for f in read['files']:
            b=f['text'].encode();need(f['eof']is True and len(b)==f['size']and sha(b)==f['sha256'],'original full SDK file identity')
            if f['path'].endswith('/report.json'):
                need(b==report_raw,'whole original physical report');report_reads+=1;continue
            need(f['path']in look and f['path']not in covered,'all exact original part paths')
            p=look[f['path']];need(len(b)==p['bytes']and sha(b)==p['sha256'],'original actual encoded-part identity');covered.add(f['path'])
    need(len(covered)==177 and success==45 and errors==1 and report_reads==1,'complete actual SDK/part census')
    result=dict(status='PASS_SIX_ORIGINALS_AND_ALL_ORIGINAL_READ_SDKS_RESTORED',files=restored,source_bytes=sum(f['bytes']for f in restored),read_SDKs=46,successful_reads=45,original_read_errors_preserved=1,original_parts=177,recompression_performed=False,native_Torch_compiler_or_source_gates_executed=False)
    b=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();create(out/'restoration-report.json',b);print(b.decode(),end='')
if __name__=='__main__':main()
