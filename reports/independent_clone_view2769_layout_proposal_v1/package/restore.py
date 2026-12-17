#!/usr/bin/env python3
import sys
audit_counts={'process':0,'torch':0,'original_path_reads':0}
FORBIDDEN=('/workspace/scratch/26f138161a0c/half47-independent2769-layout-review-v1',
 '/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view',
 '/data/heptatorch-native-retainedview2748-normal160-execution-v2',
 '/data/heptatorch-native2769-layout-existing160-review-v1')
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
        audit_counts['process']+=1;raise RuntimeError('restore starts no process')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        audit_counts['torch']+=1;raise RuntimeError('restore imports no Torch')
    if event=='open' and args and isinstance(args[0],(str,bytes)):
        path=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if any(path==root or path.startswith(root+'/') for root in FORBIDDEN):
            audit_counts['original_path_reads']+=1;raise RuntimeError('restore cannot read original directories')
sys.addaudithook(audit)
import argparse,base64,hashlib,io,json,os,stat,tarfile
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True)
p.add_argument('--packet-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
raw=(a.package/'packet.json').read_bytes();need(pin(raw)['sha256']==a.packet_sha256,'entire packet identity')
packet=json.loads(raw);parts=[];offset=0
for item in packet['parts']:
    b=(a.package/item['path']).read_bytes();need(pin(b)=={k:item[k] for k in ('bytes','sha256')},'complete encoded part')
    part=base64.b64decode(b.strip(),validate=True)
    need(item['raw_offset']==offset and len(part)==item['raw_bytes'],'ordered full extent')
    parts.append(part);offset+=len(part)
archive=b''.join(parts);need(pin(archive)==packet['archive'],'entire archive')
raw_manifest=(a.package/'files.json').read_bytes();need(pin(raw_manifest)==packet['files_manifest'],'entire original manifest')
manifest=json.loads(raw_manifest);need(manifest['archive']==packet['archive'],'same archive')
need(manifest['count']==packet['full_original_count'] and manifest['bytes']==packet['full_original_bytes'],'complete original population')
expected={r['path']:r for r in manifest['files']}
need(len(expected)==len(manifest['files'])==manifest['count'],'unique complete members')
a.output.mkdir(parents=True,exist_ok=False);seen=set();rows=[]
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz') as tar:
    for member in tar:
        need(member.isfile() and member.name in expected and member.name not in seen,'only original unique regular members')
        need(Path(member.name).name==member.name and member.name not in ('.','..'),'bounded member name')
        row=expected[member.name];content=tar.extractfile(member).read()
        need(pin(content)=={k:row[k] for k in ('bytes','sha256')} and member.mode==row['mode'],'every original full member and mode')
        output=a.output/member.name;output.write_bytes(content);os.chmod(output,row['mode'])
        need(output.read_bytes()==content and stat.S_IMODE(output.stat().st_mode)==row['mode'],'whole restored byte/mode readback')
        rows.append(row);seen.add(member.name)
need(seen==set(expected),'no missing originals')
report={'status':'PASS_ALL20_ORIGINAL_PROPOSAL_FILES_BYTES_AND_MODES_NO_ORIGINAL_READS',
 'packet':pin(raw),'manifest':pin(raw_manifest),'archive':pin(archive),'restored_files':len(rows),
 'restored_bytes':sum(r['bytes'] for r in rows),'rows':rows,'audit':audit_counts,
 'actual_pid':os.getpid(),'actual_argv':sys.orig_argv,'native_or_Torch_qualification_replayed':False}
(a.output/'restore-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='rows'},sort_keys=True),flush=True)
