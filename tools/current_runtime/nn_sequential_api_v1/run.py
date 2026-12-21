"""Reproduce Sequential metadata/API behavior from complete fixed original records."""
import argparse,base64,hashlib,io,json,os,stat,subprocess,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,sort_keys=True,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())
def norm(v):
    if isinstance(v.get('structuredContent'),dict):return v['structuredContent']
    return json.loads(v['content'][0]['text'])
def run(args,control,expected):
    control.mkdir();save(control/'request.json',{'argv':args,'timeout':30})
    with (control/'stdout.bin').open('xb') as out,(control/'stderr.bin').open('xb') as err:
        result=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=30,check=False)
        out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
    stdout=(control/'stdout.bin').read_bytes();stderr=(control/'stderr.bin').read_bytes()
    record={'exit_code':result.returncode,'stdout_eof':True,'stderr_eof':True,
            'stdout':{'bytes':len(stdout),'sha256':sha(stdout)},'stderr':{'bytes':len(stderr),'sha256':sha(stderr)}}
    save(control/'terminal.json',record);assert result.returncode==expected and not stderr;return record
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(exist_ok=False);seal=json.loads((HERE/'seal.json').read_bytes())
    mb=__import__('lzma').decompress(base64.b64decode((HERE/'manifest.json.xz.b64').read_bytes(),validate=True));assert sha(mb)==seal['manifest_sha256'];m=json.loads(mb)
    parts=[(HERE/name).read_bytes() for name in seal['base64_parts']];assert all(sha(b)==seal['base64_parts'][name] for name,b in zip(seal['base64_parts'],parts));payload=b''.join(parts);assert sha(payload)==seal['base64_sha256']
    raw=base64.b64decode(payload,validate=True);assert len(raw)==seal['archive_bytes'] and sha(raw)==seal['archive_sha256']
    rows={r['name']:r for r in m['records']};seen=set();restore=a.output/'originals';restore.mkdir()
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as tar:
        for member in tar:
            assert member.isfile() and member.name in rows and member.name not in seen
            assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
            row=rows[member.name];b=tar.extractfile(member).read();assert len(b)==row['bytes'] and sha(b)==row['sha256'] and member.mode==row['mode']
            q=restore/member.name;q.parent.mkdir(parents=True,exist_ok=True)
            with q.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
            q.chmod(member.mode);assert q.read_bytes()==b;seen.add(member.name)
    assert seen==set(rows) and len(seen)==m['files'];work=restore/'work'
    source=(work/'source/public_entry_v2.py').read_bytes();assert source==Path(__file__).read_bytes()
    control=json.loads(__import__('lzma').decompress((restore/'sdk/control.json.xz').read_bytes()))
    status=norm(control['status']);read=norm(control['read'])
    assert status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable']
    assert read['stdout']['eof'] and read['stderr']['eof'] and read['stderr']['size']==0
    assert control['request']['args'][-1].encode()==(work/'source/torch_producer_v1.py').read_bytes()
    original_reference=json.loads((work/'reference-v1/report.json').read_bytes())
    assert original_reference['inputs_before']==original_reference['inputs_after']
    profiles=[]
    for profile,passes in [('baseline',11),('candidate-v1',112)]:
        captured=a.output/(profile+'-capture');compared=a.output/(profile+'-comparison')
        command=[sys.executable,'-I','-S','-B',str(work/'source/capture_api_v1.py'),'--bindings',str(work/profile),
                 '--probe',str(work/'source/probe_v1.py'),'--plan',str(work/'plans/frozen-plan-v1.json'),'--output',str(captured)]
        capture_terminal=run(command,a.output/(profile+'-capture-control'),0)
        actual=json.loads((captured/'report.json').read_bytes());original=json.loads((work/(profile+'-capture-v1')/'report.json').read_bytes())
        assert actual['rows']==original['rows'] and actual['no_native_or_subprocess_execution'] and actual['torch_not_imported']
        command=[sys.executable,'-I','-S','-B',str(work/'source/compare_v1.py'),'--actual',str(captured/'report.json'),
                 '--reference',str(work/'reference-v1/report.json'),'--plan',str(work/'plans/frozen-plan-v1.json'),'--output',str(compared)]
        comparison_terminal=run(command,a.output/(profile+'-comparison-control'),0 if passes==112 else 1)
        comparison=json.loads((compared/'report.json').read_bytes());old=json.loads((work/(profile+'-comparison-v1')/'report.json').read_bytes())
        assert comparison['passed']==passes and comparison['rows']==old['rows'] and comparison['comparison_nodes']==old['comparison_nodes']
        profiles.append({'profile':profile,'passes':passes,'cases':112,'exact_original_observations':True,
                         'comparison_nodes':comparison['comparison_nodes'],'capture_terminal':capture_terminal,'comparison_terminal':comparison_terminal})
    result={'status':'PASS_COMPLETE_SEQUENTIAL_API_REPRODUCTION','files':m['files'],'original_bytes':m['original_bytes'],
            'profiles':profiles,'Torch_recaptured':False,'native_executed':False,'complete_original_failures_preserved':True,
            'whole_pytorch_rewrite_complete':False,'closes_full_gate':False}
    save(a.output/'report.json',result);print(json.dumps(result))
if __name__=='__main__':main()
