#!/usr/bin/env python3
"""Recover and verify one immutable owned-SGD compact Actions artifact.

This reader starts no subprocess, imports no Torch, and executes no candidate.
All archive payloads are consumed, including binaries not copied out. Preserved
archive metadata is historical evidence, never a claim about a new local inode.
A compact artifact omits the full wheel/installation: this reader does not
substitute its output for the original whole-installation custody gates.
"""
import argparse
import ast
import decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import zipfile

MAX_ZIP=256<<20
MAX_TAR=2<<30
MAX_METADATA=32<<20
MAX_MEMBERS=200000
REF='tests/successor2044_owned_sgd_reference_v1'
NATIVE='tests/successor2044_owned_sgd_v1'

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def state(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def read(path,limit):
    path=Path(path).absolute()
    need(path.parent.resolve(strict=True)==path.parent,'canonical supplied input parent')
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size<=limit,
         'bounded ordinary single-link supplied input')
    with path.open('rb')as f:
        opened=os.fstat(f.fileno());raw=f.read(limit+1);after=os.fstat(f.fileno())
    need(state(before)==state(opened)==state(after)==state(path.lstat())
         and len(raw)==before.st_size,'entire stable supplied input')
    return raw

def write(path,raw):
    need(not path.exists()and not path.is_symlink(),'new recovery output only')
    with path.open('xb')as f:
        os.fchmod(f.fileno(),0o600);f.write(raw)
    need(path.read_bytes()==raw,'full new output readback')
    return pin(raw)

def dumps(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()

def check_pin(raw,expected):
    observed=pin(raw)
    need(all(observed[k]==expected[k]for k in ('bytes','sha256','git_blob_sha1')),
         'all complete original source identity fields')
    return observed

class DigestStream:
    def __init__(self,source,limit):
        self.source=source;self.limit=limit;self.count=0;self.digest=hashlib.sha256()
    def read(self,size=-1):
        if size<0:size=min(1<<20,self.limit-self.count+1)
        raw=self.source.read(size)
        self.count+=len(raw);need(self.count<=self.limit,'decoded archive byte bound')
        self.digest.update(raw);return raw

def safe_name(value):
    p=PurePosixPath(value)
    need(isinstance(value,str)and value and not p.is_absolute()and '..'not in p.parts
         and str(p)==value and '\\'not in value,'canonical relative archive name')
    return p

def json_body(bodies,name):
    need(name in bodies,'complete retained original JSON: '+name)
    return json.loads(bodies[name])

def verify_censuses(bodies,member_map):
    verified=[]
    for name,raw in sorted(bodies.items()):
        if not name.endswith('/records.json'):continue
        record=json.loads(raw)
        if not isinstance(record,dict)or not {'files','directories'}<=set(record):continue
        root=name.rsplit('/',1)[0]+'/'
        need(record.get('self_excluded')=='records.json','only the original census itself is excluded')
        observed={k[len(root):]:v for k,v in member_map.items()
            if k.startswith(root)and v['kind']=='file'and k!=name}
        directories=sorted(k[len(root):]for k,v in member_map.items()
            if k.startswith(root)and v['kind']=='directory')
        need(set(observed)==set(record['files'])and len(record['directories'])==len(set(record['directories']))
             and directories==sorted(record['directories']),
             'complete original file/directory set, without resolved-alias collapse')
        for rel,row in record['files'].items():
            actual=observed[rel];metadata=row['metadata']
            need(actual['size']==row['bytes']==metadata['size']
                 and actual['sha256']==row['sha256']and int(actual['mode'],8)==row['mode']==metadata['mode']
                 and actual['mtime_ns']==metadata['mtime_ns']
                 and metadata['nlink']==1 and type(metadata['inode'])is int and metadata['inode']>0
                 and type(metadata['device'])is int and metadata['device']>=0,
                 'archived content/mode/mtime and unchanged original single-link metadata declaration')
            need(actual['verified_git_blob_sha1']==row['git_blob_sha1'],'complete original census Git identity')
        verified.append(dict(path=name,files=len(observed),directories=len(directories),
            original_status=record.get('status'),historical_metadata_retained=True,
            new_local_inode_equivalence_claimed=False))
    return verified

def verify_processes(bodies,member_map):
    rows=[]
    for name,raw in sorted(bodies.items()):
        if not name.endswith('/runner.json'):continue
        result=json.loads(raw);root=name.rsplit('/',1)[0]+'/'
        for channel in('stdout','stderr'):
            key=root+'runner.'+channel
            need(key in member_map and member_map[key]['kind']=='file','complete captured stream entity')
            need(member_map[key]['size']==result[channel+'_bytes']
                 and member_map[key]['sha256']==result[channel+'_sha256'],'complete original stream bytes and SHA')
        rows.append(dict(path=name,original=result))
    return rows

def reference_counts(bodies,sources,prefix):
    original_name=prefix+'reference/original24/observations.json'
    schedules_name=prefix+'reference/schedule5/observations.json'
    if original_name not in bodies or schedules_name not in bodies:
        return dict(status='NOT_BOTH_ORIGINAL_OBSERVATIONS_AVAILABLE',
            original24_available=original_name in bodies,schedule5_available=schedules_name in bodies)
    code_name='workspace/'+REF+'/observations.py'
    plan_name='workspace/'+REF+'/plan.json'
    need(code_name in bodies and plan_name in bodies,'frozen whole pure census inputs')
    check_pin(bodies[code_name],sources[REF+'/observations.py'])
    check_pin(bodies[plan_name],sources[REF+'/plan.json'])
    nodes=ast.parse(bodies[code_name]).body
    need(len(nodes)==3 and isinstance(nodes[0],ast.Expr)and isinstance(nodes[1],ast.ImportFrom)
         and isinstance(nodes[2],ast.FunctionDef)and nodes[2].name=='check','one complete original census function')
    module=ast.Module(body=[nodes[2]],type_ignores=[]);ast.fix_missing_locations(module)
    plan=json.loads(bodies[plan_name])
    environment=dict(PLAN_SHA=hashlib.sha256(bodies[plan_name]).hexdigest(),need=need,plan=lambda:plan)
    exec(compile(module,code_name,'exec',dont_inherit=True,optimize=0),environment)
    result=environment['check'](json.loads(bodies[original_name]),json.loads(bodies[schedules_name]))
    return dict(status='PASS_ORIGINAL_WHOLE_OBSERVATION_CENSUS_FUNCTION',result=result,
        complete_original_function=pin(bodies[code_name]),plan=pin(bodies[plan_name]),
        actual_Torch_reexecuted=False,official_numeric_comparison_reexecuted=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('binding','api','log','zip','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--expected-binding-sha256',required=True)
    args=parser.parse_args()
    binding_raw=read(args.binding,MAX_METADATA)
    need(hashlib.sha256(binding_raw).hexdigest()==args.expected_binding_sha256,'explicit immutable acquisition binding')
    binding=json.loads(binding_raw)
    need(binding['schema']=='heptatorch.owned-sgd.exact-compact-acquisition.v1'
         and binding['mode']in('reference','native'),'fixed reference/native acquisition mode')
    e=binding['expected'];need(all(e.get(k)is not None for k in
        ('head','run_id','job_id','attempt','artifact_id','zip_bytes','zip_sha256')),'actual identities cannot be pending')
    api_raw=read(args.api,MAX_METADATA);api=json.loads(api_raw)
    run,job,artifact=api['run'],api['job'],api['artifact']
    need(run['id']==job['run_id']==e['run_id']and run['head_sha']==e['head']
         and run['run_attempt']==e['attempt']==1 and job['id']==e['job_id']
         and run['status']==job['status']=='completed'and run['event']=='push'
         and run['conclusion']==job['conclusion']and run['conclusion']in('success','failure','cancelled','timed_out'),
         'one complete actual immutable push run and original job terminal')
    artifact_name='successor2044-owned-sgd-'+binding['mode']+'-records-'+str(e['run_id'])+'-'+str(e['attempt'])
    need(artifact['id']==e['artifact_id']and artifact['name']==artifact_name
         and artifact['workflow_run']['id']==e['run_id']and artifact['workflow_run']['head_sha']==e['head']
         and artifact['size_in_bytes']==e['zip_bytes']
         and artifact['digest']=='sha256:'+e['zip_sha256'],'exact original compact artifact API binding')
    log_raw=read(args.log,MAX_METADATA);check_pin(log_raw,binding['original_log'])
    zip_path=args.zip.absolute();before=zip_path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==e['zip_bytes']<=MAX_ZIP,
         'one complete bounded original ZIP')
    sha=hashlib.sha256()
    with zip_path.open('rb')as f:
        need(state(os.fstat(f.fileno()))==state(before),'same opened ZIP entity')
        while True:
            block=f.read(1<<20)
            if not block:break
            sha.update(block)
    need(sha.hexdigest()==e['zip_sha256']and state(zip_path.lstat())==state(before),'original ZIP digest and stable identity')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),
         'fresh independent recovery output')
    output.mkdir();(output/'bodies').mkdir()
    bodies={};member_map={};body_index={};payload_bytes=0
    prefix='runner-temp/successor2044-owned-sgd-'+binding['mode']+'-ci/'
    try:
        with zipfile.ZipFile(zip_path)as archive:
            infos=archive.infolist()
            need(len(infos)==3 and {i.filename for i in infos}=={'native-evidence.tar','manifest.json','SHA256SUMS'},
                 'complete exact ZIP member set; ZIP directory order is not a semantic gate')
            need(all(not i.is_dir()and not(i.flag_bits&1)and i.compress_type in(0,8)for i in infos),
                 'ordinary unencrypted ZIP payloads only')
            metadata_info=archive.getinfo('manifest.json');need(metadata_info.file_size<=MAX_METADATA,'bounded complete manifest')
            manifest_raw=archive.read(metadata_info);manifest=json.loads(manifest_raw)
            sums=archive.read('SHA256SUMS')
            need(manifest['schema']=='heptatorch-evidence-archive-v1'
                 and manifest['qualification']=='transport-only'
                 and 0<len(manifest['members'])<=MAX_MEMBERS,'original complete transport manifest')
            need(manifest['archive']['path']=='native-evidence.tar'
                 and manifest['archive']['size']==archive.getinfo('native-evidence.tar').file_size<=MAX_TAR,
                 'bounded whole decoded tar identity')
            expected_sums=(manifest['archive']['sha256']+'  native-evidence.tar\n'
                +hashlib.sha256(manifest_raw).hexdigest()+'  manifest.json\n').encode()
            need(sums==expected_sums,'both complete original SHA256SUMS lines')
            sources=binding['sources'];need(len(sources)==(30 if binding['mode']=='reference'else 99),'complete frozen source denominator')
            with archive.open('native-evidence.tar')as zipped:
                digest=DigestStream(zipped,manifest['archive']['size'])
                with tarfile.open(fileobj=digest,mode='r|')as tar:
                    count=0
                    for member in tar:
                        need(count<len(manifest['members']),'no undeclared tar member')
                        expected=manifest['members'][count];count+=1
                        name=member.name;safe_name(name)
                        need(name==expected['path']and name not in member_map,'complete ordered unique original names')
                        need(member.uid==expected['uid']and member.gid==expected['gid']
                             and member.mode==int(expected['mode'],8)
                             and decimal.Decimal(member.pax_headers['mtime'])*1000000000==expected['mtime_ns'],
                             'exact historical mode, owner and integer nanosecond metadata')
                        row=dict(expected)
                        if expected['kind']=='directory':
                            need(member.isdir()and member.size==0,'original directory type')
                        elif expected['kind']=='symlink':
                            need(member.issym()and member.size==0 and member.linkname==expected['target']
                                 and hashlib.sha256(member.linkname.encode()).hexdigest()==expected['target_sha256'],
                                 'exact original symlink metadata, never followed or materialized')
                        elif expected['kind']=='file':
                            need(member.isfile()and not member.islnk()and member.size==expected['size'],'whole original regular payload')
                            stream=tar.extractfile(member);whole=hashlib.sha256()
                            git=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0')
                            is_json=name.endswith('.json')or name.endswith('.jsonl')
                            is_code=name.startswith('workspace/')and name.removeprefix('workspace/')in sources
                            keep=(is_json or is_code)and member.size<=MAX_METADATA and not name.endswith('.tar.xz')
                            parts=[];size=0
                            while True:
                                chunk=stream.read(1<<20)
                                if not chunk:break
                                size+=len(chunk);whole.update(chunk);git.update(chunk)
                                if keep:parts.append(chunk)
                            need(size==member.size and whole.hexdigest()==expected['sha256'],'complete payload bytes including binaries')
                            row['verified_git_blob_sha1']=git.hexdigest();payload_bytes+=size
                            if keep:
                                data=b''.join(parts);bodies[name]=data
                                path=output/'bodies'/(whole.hexdigest()+'.bin')
                                if path.exists():need(path.read_bytes()==data,'identical retained content-addressed body')
                                else:write(path,data)
                                body_index[name]=dict(pin(data),file=str(path.relative_to(output)))
                        else:raise AssertionError('unsupported original member type')
                        member_map[name]=row
                    need(count==len(manifest['members']),'all declared members consumed')
                while digest.read(1<<20):pass
                need(digest.count==manifest['archive']['size']and digest.digest.hexdigest()==manifest['archive']['sha256'],
                     'whole tar including padding and EOF')
            for relative,wanted in sources.items():
                name='workspace/'+relative
                need(name in member_map and member_map[name]['kind']=='file','every frozen source present')
                row=member_map[name]
                need(row['size']==wanted['bytes']and row['sha256']==wanted['sha256']
                     and row['verified_git_blob_sha1']==wanted['git_blob_sha1']
                     and int(row['mode'],8)==wanted.get('mode',0o644),'entire frozen source population identity')
            censuses=verify_censuses(bodies,member_map)
            processes=verify_processes(bodies,member_map)
            observations=reference_counts(bodies,sources,prefix)
            summaries={name:json.loads(raw)for name,raw in bodies.items()
                if name in {prefix+'before.json',prefix+'after.json',prefix+'source-inputs-before.json',
                    prefix+'postcheck.json',prefix+'reference/reference-results.json',
                    prefix+'native/report.json',prefix+'pure/report.json',prefix+'comparison/report.json'}}
            if run['conclusion']=='success':
                required=[prefix+'reference/reference-results.json',
                    prefix+('after.json'if binding['mode']=='reference'else'postcheck.json')]
                if binding['mode']=='native':required += [prefix+'native/report.json',prefix+'pure/report.json',prefix+'comparison/report.json']
                need(all(name in bodies for name in required),'successful original run retains all required whole result bodies')
                need(observations['status']=='PASS_ORIGINAL_WHOLE_OBSERVATION_CENSUS_FUNCTION',
                     'all original24 and all288 independent observations present for success')
            need(state(zip_path.lstat())==state(before),'same whole source ZIP after every read')
            result=dict(schema='heptatorch.owned-sgd.original-artifact-byte-recovery.v1',
                status='PASS_COMPLETE_ORIGINAL_ARCHIVE_BYTES_ONLY',original_ci_conclusion=run['conclusion'],
                exact_binding=pin(binding_raw),api=pin(api_raw),original_log=pin(log_raw),
                original_api=api,job_API_scope='original latest-attempt structured job; first attempt only; no invented job head/attempt fields',
                archive_manifest=pin(manifest_raw),zip=dict(bytes=before.st_size,sha256=sha.hexdigest()),
                verified_members=len(member_map),verified_regular_payloads=sum(x['kind']=='file'for x in member_map.values()),
                verified_payload_bytes=payload_bytes,complete_sources=len(sources),members=member_map,
                retained_bodies=body_index,complete_original_censuses=censuses,original_processes=processes,
                original_whole_observation_census=observations,original_result_bodies=summaries,
                original_public_state283='OPEN_UNCHANGED',owned_Version_exceptions_allowed=0,
                limitations=['Compact artifact excludes original wheel and full installed tree.',
                    'No claim of current-local inode equivalence to historical archive metadata.',
                    'This transport/census read does not rerun full custody, native replay or the Torch numeric comparator.'],
                Torch_executed=False,native_executed=False,new_H_CI_or_ref=False)
            write(output/'original-manifest.json',manifest_raw)
            write(output/'original-api.json',api_raw)
            write(output/'original-log.txt',log_raw)
            write(output/'report.json',dumps(result))
            print(json.dumps({k:result[k]for k in('status','original_ci_conclusion','verified_members',
                'verified_regular_payloads','verified_payload_bytes','complete_sources','original_whole_observation_census')},sort_keys=True))
    except BaseException as error:
        write(output/'recovery-failure.json',dumps(dict(status='FAIL_PRESERVED_PARTIAL_RECOVERY',
            type=type(error).__name__,message=str(error),verified_members=len(member_map),
            retained_bodies=body_index,no_original_mutation=True)))
        raise

if __name__=='__main__':main()
