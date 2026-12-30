"""Bind every frozen package member to the complete launch payload."""
import ast, base64, hashlib, json, zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SOURCE = Path('/tmp/heptatorch-numeric-logical-next-v1/logical-not-supervised65-v1')
def need(ok, message):
    if not ok: raise ValueError(message)
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def git(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def unique(rows):
    result={}
    for k,v in rows:
        need(k not in result, 'duplicate JSON key'); result[k]=v
    return result
def parse(b): return json.loads(b, object_pairs_hook=unique)
def enc(v): return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def definitions(b):
    s=b.decode(); t=ast.parse(s)
    return {n.name:(ast.get_source_segment(s,n)+'\n').encode() for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
    ledger=parse((ROOT/'LEDGER.json').read_bytes()); loaded={}
    for row in ledger['files']:
        raw=(SOURCE/row['name']).read_bytes()
        need(pin(raw)=={k:row[k] for k in ('bytes','sha256')}, 'whole local identity')
        sha=next(row[k] for k in ('git_sha','git_blob_sha','git_blob_sha1','git','sha') if k in row)
        need(git(raw)==sha, 'complete independently read Git identity'); loaded[row['name']]=raw
    need(len(loaded)==59, 'complete59 package')
    install=parse(loaded['prepared/INSTALL_LAUNCH.json']); raw=loaded['prepared/INSTALL_REQUEST.json']; q=parse(raw)
    source=loaded['prepared/INSTALL.py']
    need(install['stdin'].encode()==raw and install['args']==['-I','-S','-B','-c',source.decode()], 'whole isolated installer launch')
    need(install['timeout_seconds']==35 and install['memory_max_bytes']==268435456 and install['nice']==19, 'original install budget')
    need(enc(q)==raw, 'complete canonical request')
    e=q['package']; c=base64.b64decode(e['data_base64'],validate=True)
    need(base64.b64encode(c).decode()==e['data_base64'] and pin(c)==e['compressed'], 'canonical complete compressed bytes')
    z=zlib.decompressobj(); b=z.decompress(c,16<<20); need(not z.unconsumed_tail,'bounded decode'); b+=z.flush()
    need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==e['decoded'], 'single complete stream EOF')
    bundle=parse(b); need(enc(bundle)==b and len(bundle['files'])==28,'complete canonical28')
    checked=[]; syntax=[]
    for name,row in sorted(bundle['files'].items()):
        data=row['whole_utf8'].encode()
        need(pin(data)=={k:row[k] for k in ('bytes','sha256')} and data==loaded['prepared/'+name], 'whole payload equals complete Git file')
        checked.append(dict(name=name,**pin(data),git_blob=git(data)))
        if name.endswith('.py'):
            ast.parse(data,filename=name); compile(data,name,'exec',dont_inherit=True,optimize=0); syntax.append(name)
    need(len(syntax)==11,'complete11 AST')
    checks=parse(loaded['prepared/LOCAL_PACKAGE_CHECK.json'])
    old=definitions(loaded['original/ORIGINAL_INSTALL.py']); new=definitions(source)
    for name,expected in checks['installer_original_helpers'].items():
        need(new[name]==old[name] and pin(new[name])==expected,'whole unchanged original helper')
    prefix=loaded['prepared/PARENT_SOURCE_BINDING.py']
    need(len(prefix)==22110 and loaded['prepared/LOGICAL_NOT_SOURCE_BINDING.py'].startswith(prefix),'both full parent source verifiers retained')
    launch=parse(loaded['prepared/LAUNCH.ready.json']); request=parse(loaded['prepared/REQUEST.ready.json'])
    need(launch['stdin'].encode()==loaded['prepared/REQUEST.ready.json'],'whole native stdin')
    need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==0 and 'cpu_quota_percent' not in launch,'original native budget')
    need(request['limits']==parse(loaded['original/PARENT_REQUEST.ready.json'])['limits'] and len(request['limits'])==14,'all14 unchanged limits')
    need(request['expected_source_counts']==dict(functions=4470,blocks=44363,instructions=211338,external_calls=26479,unit_count=64),'whole new source counts')
    need(request['source_index']['sha256']=='f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e','actual new source index')
    for name,data in loaded.items(): need((SOURCE/name).read_bytes()==data,'all59 final whole rereads')
    report=dict(schema='heptatorch.root.logical-not65.complete-package-review.v1',status='PASS_FROZEN_PACKAGE_ONLY',complete_input_files=59,complete_decoded_bundle=pin(b),complete_embedded_files=checked,all_python_AST_and_compile=syntax,original_helpers_checked=sorted(checks['installer_original_helpers']),full_parent_source_verifier_prefix=pin(prefix),original_limits=request['limits'],source_counts=request['expected_source_counts'],H_executed=False,native_executed=False,full_SOURCE_admission=None)
    output=enc(report)
    with (ROOT/'ROOT_REVIEW.json').open('xb') as f: f.write(output)
    need((ROOT/'ROOT_REVIEW.json').read_bytes()==output,'whole review readback')
    print(json.dumps(dict(status=report['status'],files=59,payload_files=28,AST=11,helpers=11,report=pin(output)),sort_keys=True))
if __name__=='__main__': main()
