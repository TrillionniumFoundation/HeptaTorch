"""Recover the complete frozen compact proof and its original 205-body closure.

This records new physical reads and create-only copies. Historical manifest
versions remain historical observations; no historical inode event is inferred.
"""
from pathlib import Path
import base64,hashlib,io,json,os,re,stat,tarfile,zlib

ROOT=Path(__file__).resolve().parent
TRANSPORT=Path('/tmp/heptatorch-root-compact-reference-transport')
REFERENCE=Path('/dev/shm/heptatorch-root-physical-cache-model-reference-v1')
SOURCE=Path('/dev/shm/heptatorch-root-compact-model-inputs-v1/source')
CANONICAL=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source/runtime.hepta')
READS=[]
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return {k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
    before_path=p.lstat();need(stat.S_ISREG(before_path.st_mode),'ordinary non-symlink input')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb')as f:
        before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
    after_path=p.lstat()
    need(version(before_path)==version(before)==version(after)==version(after_path)and len(b)==before.st_size,'whole stable current input and all nine physical fields')
    READS.append(dict(path=str(p),**pin(b),git_blob_sha=gitsha(b),version_before=version(before),version_after=version(after)))
    return b
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,'complete create-only destination readback')
def gunzip(b,expected):
    d=zlib.decompressobj(31);raw=d.decompress(b,expected['bytes']+1)
    need(len(raw)<=expected['bytes']and not d.unconsumed_tail,'original exact decoded extent')
    raw+=d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected,'whole single gzip member CRC EOF and fixed decoded identity')
    return raw
def bodies(b):
    s=b.decode('utf-8');matches=list(re.finditer(r'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n',s,re.M))
    result={m[1]:m[0].encode()for m in matches}
    need(len(result)==len(matches),'unique complete function names')
    return result
def main():
    need(not REFERENCE.exists()and not SOURCE.exists(),'fresh reference and original closure roots')
    envelope_raw=read(TRANSPORT/'CAPSULE.envelope.json');e=json.loads(envelope_raw)
    manifest_raw=read(TRANSPORT/'CAPSULE.MANIFEST.json');m=json.loads(manifest_raw)
    need(e['schema']=='heptatorch.complete-directory-lossless-capsule-envelope.v1'and e['complete_roundtrip_equal']is True,'original complete capsule schema')
    need(pin(manifest_raw)==e['complete_manifest']==dict(bytes=2177,sha256='e26620ee18cf5b16904f2a46d6bd8a2e2828578d4504490b8be562419921cda2'),'whole fixed original manifest')
    need(len(e['parts'])==5 and e['logical_files']==e['unique_payloads']==m['files_count']==len(m['files'])==2,'complete original transport and member populations')
    packed_parts=[];offset=0
    for i,row in enumerate(e['parts']):
        need(row['name']==f'parts/part-{i:03d}.json','canonical ordered part path')
        raw=read(TRANSPORT/row['name']);need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'whole frozen part JSON identity')
        part=json.loads(raw);need(part['schema']=='heptatorch.complete-capsule-part.v1'and type(part['index'])is int and type(part['offset'])is int and part['index']==i and part['offset']==offset,'exact contiguous original part order')
        chunk=base64.b64decode(part['data_base64'],validate=True);need(pin(chunk)==part['raw'],'complete part decoded bytes')
        packed_parts.append(chunk);offset+=len(chunk)
    compressed=b''.join(packed_parts)
    need(pin(compressed)==e['compressed']==dict(bytes=2059278,sha256='528618aa423ae93634b3cdee557e0173ea8b2e84d18e59035bf05de730c35ce0'),'whole original compressed capsule')
    need(e['decoded_tar']==dict(bytes=2078720,sha256='0a049103cad800cab6c3de966581d0429d06fc77d3d8630c98872a1bf3a2aafe'),'fixed original decoded tar expectation')
    archive=gunzip(compressed,e['decoded_tar']);members={}
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:')as t:
        for item in t:
            need(item.isfile()and not item.sparse and item.name not in members,'unique ordinary archive member')
            value=t.extractfile(item).read();need(len(value)==item.size,'complete tar member bytes');members[item.name]=value
    need(members.pop('MANIFEST.json')==manifest_raw,'whole embedded and external manifest equality')
    need(set(members)=={row['member']for row in m['files']}and len(members)==2,'closed complete payload population')
    logical={}
    for row in m['files']:
        value=members[row['member']]
        need(row['version_before']==row['version_after']and pin(value)=={k:row[k]for k in('bytes','sha256')}and gitsha(value)==row['git_blob_sha'],'whole payload identity with preserved historical observation')
        need(row['member']=='content/'+row['sha256']and row['logical']not in logical,'canonical unique original member identity');logical[row['logical']]=value
    need(set(logical)=={'COMPLETE_PROOF.json.gz','REPORT.json'},'exact complete compact original outputs')
    original_report=json.loads(logical['REPORT.json'])
    expected=dict(bytes=5151995,sha256='00e1f8133060ba396c9da213eda5d8341ada6adc20d85bf3fd6c8e2a6bda2ecf')
    need(original_report['proof']['decoded']==expected and original_report['proof']['compressed']==pin(logical['COMPLETE_PROOF.json.gz']),'original report binds both complete proof representations')
    proof_raw=gunzip(logical['COMPLETE_PROOF.json.gz'],expected);proof=json.loads(proof_raw)
    need(len(proof['cases'])==279 and original_report['counts']['cases']==279,'all original compact model cases')
    closure_raw=proof['all205_original_bodies'].encode();closure=bodies(closure_raw)
    canonical_raw=read(CANONICAL)
    need(pin(canonical_raw)==dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'),'complete fixed canonical source identity')
    canonical=bodies(canonical_raw)
    need(len(closure)==205 and len(canonical)==4470,'all205 reference and all4470 canonical complete functions')
    comparisons=[]
    for name,body in closure.items():
        need(name in canonical and canonical[name]==body,'whole original closure body equals canonical source: '+name)
        comparisons.append(dict(function=name,**pin(body),git_blob_sha=gitsha(body),complete_byte_equality=True))
    put(REFERENCE/'COMPLETE_COMPACT_PROOF.json',proof_raw)
    put(REFERENCE/'COMPLETE_COMPACT_PROOF.json.gz',logical['COMPLETE_PROOF.json.gz'])
    put(REFERENCE/'ORIGINAL_REPORT.json',logical['REPORT.json'])
    put(SOURCE/'COMPLETE_ORIGINAL_CLOSURE.hepta',closure_raw)
    result=dict(schema='heptatorch.physical-cursor-model.complete-compact-reference-recovery.v1',status='PASS_COMPLETE_CAPSULE_AND_ALL205_CANONICAL_BODIES',transport=str(TRANSPORT),envelope=pin(envelope_raw),manifest=pin(manifest_raw),compressed=pin(compressed),decoded_tar=pin(archive),proof=expected,original_closure=pin(closure_raw),canonical4470=pin(canonical_raw),complete_function_comparisons=comparisons,current_physical_reads=READS,all_original_manifest_versions_retained=True,historical_inode_replacement_observed=False,model_execution_performed=False)
    p=ROOT/'COMPACT_REFERENCE_RECOVERY_REPORT.json'
    with p.open('xb')as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(status=result['status'],proof=expected,original_closure=result['original_closure'],complete_functions=len(comparisons),all_canonical_functions=len(canonical),current_physical_reads=len(READS)),sort_keys=True))
if __name__=='__main__':main()
