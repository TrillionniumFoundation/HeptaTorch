#!/usr/bin/env python3
"""Stream-verify complete regular-file custody; never extract or execute archive contents."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path,PurePosixPath


def need(value,message):
    if not value:raise ValueError(message)
def unique_object(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,'duplicate manifest object key');result[key]=value
    return result
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        while chunk:=stream.read(1<<20):h.update(chunk)
    return h.hexdigest()


class XZ:
    def __init__(self,path):
        self.file=Path(path).open('rb');self.decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        self.buffer=b'';self.finished=False;self.total=0
    def read(self,count):
        result=[];remaining=count
        while remaining:
            if self.buffer:
                piece,self.buffer=self.buffer[:remaining],self.buffer[remaining:]
                result.append(piece);remaining-=len(piece);continue
            if self.finished:break
            incoming=self.file.read(1<<20) if self.decoder.needs_input else b''
            need(incoming or not self.decoder.needs_input,'truncated XZ stream')
            self.buffer=self.decoder.decompress(incoming,max_length=1<<20)
            if self.decoder.eof:
                need(not self.decoder.unused_data and self.file.read(1)==b'','one exact complete XZ stream')
                self.finished=True;self.file.close()
        raw=b''.join(result);self.total+=len(raw);return raw
    def exact(self,count):
        raw=self.read(count);need(len(raw)==count,'truncated TAR content');return raw


def number(raw):
    value=raw.rstrip(b'\0 ').lstrip(b' ')
    need(value and all(c in b'01234567' for c in value),'canonical octal TAR number')
    return int(value,8)


def verify(path,expected):
    need(digest(path)==expected,'externally trusted full archive SHA256')
    stream=XZ(path);manifest=None;members={};position=0;captured_reports={}
    while True:
        header=stream.exact(512)
        if header==b'\0'*512:
            need(stream.exact(512)==b'\0'*512,'complete two-block TAR EOF')
            while chunk:=stream.read(1<<20):need(not any(chunk),'zero-only complete TAR trailing padding')
            need(stream.finished and stream.total%512==0,'complete XZ/TAR boundary');break
        need(header[257:263]==b'ustar\0' and header[263:265]==b'00','exact simple USTAR member')
        need(header[156:157] in (b'0',b'\0') and not any(header[157:257]) and not any(header[345:500]),
             'regular file only, no link or prefix records')
        checksum=number(header[148:156]);need(sum(header[:148])+8*32+sum(header[156:])==checksum,'USTAR header checksum')
        name=header[:100].split(b'\0',1)[0].decode('ascii');pure=PurePosixPath(name)
        need(str(pure)==name and not pure.is_absolute() and '..' not in pure.parts and name not in members,
             'one safe distinct archive member')
        size=number(header[124:136]);mode=number(header[100:108])
        need(mode==0o644 and number(header[108:116])==number(header[116:124])==0,'fixed content-container metadata')
        h=hashlib.sha256();remaining=size;chunks=[]
        capture=position==0
        if position==0:need(name=='MANIFEST.json' and size<64<<20,'bounded first complete manifest')
        else:
            need(manifest is not None and name in manifest['members'],'no undeclared member')
            capture=manifest['members'][name]['source_path'] in manifest['original_reports']
            if capture:need(size<64<<20,'bounded original complete report')
        while remaining:
            raw=stream.exact(min(remaining,1<<20));h.update(raw);remaining-=len(raw)
            if capture:chunks.append(raw)
        need(not any(stream.exact((-size)%512)),'exact zero member padding')
        row=dict(bytes=size,sha256=h.hexdigest(),archive_mode=mode)
        if position==0:
            manifest=json.loads(b''.join(chunks),object_pairs_hook=unique_object);need(manifest['schema']=='heptatorch.complete-file-custody.v1','custody schema')
            need(manifest['native_executed_by_archiver'] is False,'archival scope is not numeric execution')
            rows=manifest['members'];need(isinstance(rows,dict) and rows,'complete member inventory')
            need(set(rows)=={'files/'+str(i).zfill(8) for i in range(len(rows))},'complete contiguous content inventory')
            need(len({r['role'] for r in rows.values()})==len(rows),'each original file role is unique')
        else:
            expected_row=manifest['members'][name]
            need(size==expected_row['bytes'] and h.hexdigest()==expected_row['sha256'],'every original member byte identity')
            need(type(expected_row['mode']) is int and expected_row['mode']&~0o777==0,'captured original file mode')
            if capture:
                captured_reports[expected_row['source_path']]=json.loads(b''.join(chunks),object_pairs_hook=unique_object)
        members[name]=row;position+=1
    need(manifest is not None and set(members)=={'MANIFEST.json'}|set(manifest['members']),'all and only declared members')
    root_counts={name:0 for name in manifest['roots']};root_bytes={name:0 for name in manifest['roots']}
    for row in manifest['members'].values():
        if row['kind']=='raw':
            need(row['root'] in root_counts,'declared raw root');root_counts[row['root']]+=1;root_bytes[row['root']]+=row['bytes']
    need(all(root_counts[name]==r['files'] for name,r in manifest['roots'].items()),'every original raw-root file retained')
    need(all(root_bytes[name]==r['bytes'] for name,r in manifest['roots'].items()),'complete original raw-root byte totals')
    roles={row['source_path']:dict(member=name,sha256=row['sha256'],bytes=row['bytes'],mode=row['mode']) for name,row in manifest['members'].items()}
    need(len(roles)==len(manifest['members']),'each original source file has one complete member')
    for original,row in manifest['bound_inputs'].items():
        need(original in roles and all(row[key]==roles[original][key] for key in ('sha256','bytes','mode')),
             'every executed bound input retains complete original bytes and mode')
    reconstructed={}
    need(set(captured_reports)==set(manifest['original_reports']),'every original complete input report present')
    for original,pin in manifest['original_reports'].items():
        report=captured_reports[original]
        need(original in roles and roles[original]['sha256']==pin['sha256'],'original full report byte identity')
        need(report['status']==pin['status'] and isinstance(report['inputs'],dict)
             and len(report['inputs'])==pin['input_count'],'original report status and full input census')
        for name,record in report['inputs'].items():
            expected={key:record[key] for key in ('sha256','bytes','mode')}
            need(name not in reconstructed or reconstructed[name]==expected,'consistent original input claims')
            reconstructed[name]=expected
    need(reconstructed==manifest['bound_inputs'],'full bound-input union reconstructed from original report bytes')
    return dict(schema='heptatorch.complete-file-custody-readback.v1',status='PASS_COMPLETE_RAW_AND_BOUND_INPUT_BYTES',
        archive_sha256=expected,archive_bytes=Path(path).stat().st_size,manifest_sha256=members['MANIFEST.json']['sha256'],
        members=len(members),original_files=len(members)-1,original_bytes=sum(x['bytes'] for n,x in members.items() if n!='MANIFEST.json'),
        raw_roots=root_counts,bound_inputs=len(manifest['bound_inputs']),bound_input_union_reconstructed=True,
        complete_single_XZ_EOF=True,
        complete_USTAR_EOF=True,all_original_file_hashes_checked=True,no_extraction_performed=True,
        native_or_Torch_executed=False,numeric_pass_inferred_from_archive=False,scope=manifest['scope'])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--expected-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=verify(a.archive,a.expected_sha256)
    with a.output.open('x') as out:out.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
