#!/usr/bin/env python3
"""Replay original completed13 and independent AD6 captures; preserve the original failed14 prefix."""
from pathlib import Path,PurePosixPath
import argparse,gzip,json,resource,stat,sys,struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump,module
ELF_SHA='f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962'
SOURCE_SHA='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df'
CORE_SHA='de6cdf202e9095e2bfac8c2f71ab37f9e111a22485ac6f62277284565408a344'
FROZEN_FILES={"native/saved_core.py":{"bytes":14112,"sha256":"de6cdf202e9095e2bfac8c2f71ab37f9e111a22485ac6f62277284565408a344"},"native/qualify.py":{"bytes":7625,"sha256":"cf16d1fdcbc8ee860392f13cee9a0677223e19fa068ba1ce03e7ab36f2540c94"},"run-native-supervised.py":{"bytes":3880,"sha256":"caeef6764b8703c5c50b238c8676e59c784b15785d1b56c37a807bb4d0e9dd0a"},"generate-inputs.py":{"bytes":1931,"sha256":"7863050df79bb7d231c8a3124a1037ca25b64cb9da767929ba7d0d57511d43ae"},"fixed-inputs.json":{"bytes":30781,"sha256":"6d703b6b849e014bd71e793b3cd791a8e1719ef6f97a07335a0237153fa9d3b2"},"original-process.py":{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"support-lineage.json":{"bytes":1673,"sha256":"28627f19d48954f2ddcf8540ada2ad983c4f57b176087cf22cd9a4a74b93cd95"},"source-manifest.json":{"bytes":2842,"sha256":"d8e9d7eefb4a1f0339d41de218484b09c49ece1b31d8bd90b459d84e512eecdd"},"prelaunch-harness-derivation.json":{"bytes":29810,"sha256":"b140709a6142aefb928e033c5d0819ded6f21e8ad1d3226fb0c64299b71e401b"},"native/support/native.py":{"bytes":11299,"sha256":"42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"},"native/support/observer.py":{"bytes":6156,"sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"native/support/arena.py":{"bytes":7010,"sha256":"9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45"},"native/support/wire/protocol.py":{"bytes":4215,"sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"native/support/wire/owner_client.py":{"bytes":9780,"sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"}}
GROUPS={"first":{"manifest":{"bytes":90638,"sha256":"89c8e74649df674ecdbac9feffd714f19723c8c9464802ba4d4b83d94440a1e2","git_blob_sha1":"eb6e680228c72b8fff5eb7fa5e6ba9fff14d14fe"},"controller":{"bytes":11666,"sha256":"9b7837fe8ddb07bce06b47173ded1792fd2b95f7dc7f2234f84db860aa7bb240","git_blob_sha1":"c0d3de29b9fb03795abfa8386a16f3a4507f407a"},"archive":{"bytes":95836,"sha256":"6b7a90479a8237b1a6caacbadf712456c34969348413d32d8205a557bea7dbbd"},"files":205,"bytes":1539685,"exit_code":1,"completed":13,"planned":19,"frames":122,"owners":382,"readonly_bytes":19572672,"rollback_bytes":16077552},"tail":{"manifest":{"bytes":40760,"sha256":"870a58ed3677268ddb6c88847150cebfa21c9e8154a896d0e8f17bf1b36d60b1","git_blob_sha1":"e41b7e99ae227bfbd7813ee6c7a60e36aeb0dfb0"},"controller":{"bytes":11863,"sha256":"26efac7cc91e891c498cd56318748c239c6bae0be02bce54f071994a7582f96d","git_blob_sha1":"23a44aeebc1b16fb142a03c348450845ccec5934"},"archive":{"bytes":58128,"sha256":"372c273d1eec174562ce88da3a8b0f30290eb528ca45dbbb0d6c25758dcd8925"},"files":92,"bytes":643297,"exit_code":0,"completed":6,"planned":6,"frames":28,"owners":90,"readonly_bytes":0,"rollback_bytes":4194144}}
def frames(raw, magic):
    out = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'whole frame header')
        found, count = struct.unpack_from('<8sQ', raw, at)
        need(found == magic and at + 16 + count <= len(raw), 'complete framed body')
        out.append(raw[at + 16:at + 16 + count])
        at += 16 + count
    need(at == len(raw), 'whole stream EOF')
    return out


class ReplaySession:
    """Serve exactly the recorded event order; cannot launch a native child."""
    def __init__(self, events, owners, requests, responses, transport):
        self.events = events
        self.owners = owners
        self.requests = requests
        self.responses = responses
        self.transport = transport
        self.position = 0
        self.frames = 0
        self.exit_code = transport['exit_code']
        self.finished = False

    def event(self, kind):
        need(not self.finished and self.position < len(self.events), 'complete next recorded event')
        result = self.events[self.position]
        need(result['kind'] == kind, 'exact owner/exchange event order')
        self.position += 1
        return result

    def owner(self):
        row = self.event('owner')
        need(row['frame'] == self.frames and row['live'] == 1,
             'actual complete Owner at this frame')
        raw = self.owners[row['sha256']]
        need(len(raw) == row['length'], 'entire original Owner extent')
        return dict(pointer=row['pointer'], length=row['length'], bytes=raw, live=row['live'])

    def exchange(self, request):
        row = self.event('exchange')
        need(self.frames < len(self.requests) and request == self.requests[self.frames],
             'complete unchanged serialized original request')
        response = self.responses[self.frames]
        self.frames += 1
        need(row['frame'] == self.frames and row['request_bytes'] == len(request)
             and row['response_bytes'] == len(response) and row['request_sha256'] == sha(request)
             and row['response_sha256'] == sha(response), 'exact original exchange bytes')
        return response

    def finish(self):
        need(self.position == len(self.events) and self.frames == len(self.requests) == len(self.responses)
             and self.frames == self.transport['frames'] and self.exit_code == 0,
             'complete original events/streams and actual child terminal')
        self.finished = True


def relative_file(root, name):
    part = PurePosixPath(name)
    need(not part.is_absolute() and '..' not in part.parts and str(part) == name,
         'ordinary declared evidence path')
    path = root.joinpath(*part.parts)
    need(path.resolve(strict=True).is_relative_to(root.resolve(strict=True)), 'bounded evidence path')
    return path




class ControlReplaySession(ReplaySession):
    def poll(self):
        # Only the already recorded successful terminal; no process exists here.
        return self.exit_code


def member_census(root,manifest,inputs):
    expected=manifest['members'];actual=set();total=0
    for path in root.rglob('*'):
        state=path.lstat()
        if stat.S_ISREG(state.st_mode):
            need(state.st_nlink==1,'all restored files are separate regular single links')
            name=path.relative_to(root).as_posix();need(name in expected,'no extra restored record')
            wanted=expected[name];raw=inputs.read(path,wanted)
            need(stat.S_IMODE(state.st_mode)==wanted['mode'],'original member mode retained')
            actual.add(name);total+=len(raw)
        else:need(stat.S_ISDIR(state.st_mode),'no symlink or special record')
    need(actual==set(expected) and len(actual)==manifest['files'] and total==manifest['bytes'],
         'complete original member population and byte sum')
    return dict(files=len(actual),bytes=total)

def process_record(root,inputs,report,group):
    p=inputs.json(root/'process/runner.json')
    need(p['started']is True and p['exit_code']==group['exit_code'] and p['timeout_seconds']==2400
         and p['forced_cleanup']is False and p['cleanup_errors']==[]
         and p['running_descendants_after_cleanup']==[] and p['terminated_process_groups']==[],
         'original bounded process termination including original failure')
    streams={}
    for stream in ('stdout','stderr'):
        raw=inputs.read(root/('process/runner.'+stream))
        need(p[stream+'_EOF']is True and len(raw)==p[stream+'_bytes']
             and sha(raw)==p[stream+'_sha256'],'complete original process stream through EOF')
        streams[stream]=dict(bytes=len(raw),sha256=sha(raw))
        if stream=='stderr':need(raw==b'','original empty stderr')
        else:
            expected={k:v for k,v in report.items()if k not in ('build','source_files','results')}
            need(json.loads(raw)==expected,'entire original summary, not a reconstructed substitute')
    version='v1'if group['exit_code']==1 else'v2'
    folder='native-controls19-v1'if group['exit_code']==1 else'native-AD-tail6-v2'
    base='/tmp/heptatorch_scope_saved219_v1'
    need(p['argv']==['/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3',
         '-I','-S','-B',base+'/controls-source-'+version+'/controls.py',
         '--build',base+'/own-cold-v1','--output',base+'/'+folder+'/native',
         '--source',base+'/tests-source-v1'],'whole original argv remains truthful')
    return dict(original=p,streams=streams)

def capture(folder,inputs,wire,*,successful):
    observations=inputs.json(folder/'observations.json')
    events=inputs.json(folder/'events.json');objects=inputs.json(folder/'owner-objects.json')
    requests=frames(inputs.read(folder/'transport/requests.frames.bin'),b'HTOWNR01')
    responses=frames(inputs.read(folder/'transport/responses.frames.bin'),b'HTOWNS01')
    need(len(requests)==len(responses)==len(observations['frames']),'all original request/response frames')
    owners={}
    for digest,row in objects.items():
        need(row['file']=='owners/'+digest+'.bin.gz','original content addressed Owner path')
        compressed=inputs.read(relative_file(folder,row['file']));raw=gzip.decompress(compressed)
        need(len(compressed)==row['compressed_bytes']and sha(compressed)==row['compressed_sha256']
             and len(raw)==row['bytes']and sha(raw)==digest==row['sha256'],'whole compressed and raw Owner')
        owners[digest]=raw
    need([dict(row,kind='owner')for row in observations['owners']]==
         [row for row in events if row['kind']=='owner'],'all original Owner events in exact order')
    frame=0
    for event in events:
        if event['kind']=='exchange':
            need(frame<len(requests),'bounded original exchange population')
            request,response=requests[frame],responses[frame];frame+=1
            need(event==dict(kind='exchange',frame=frame,request_bytes=len(request),response_bytes=len(response),
                 request_sha256=sha(request),response_sha256=sha(response)),'complete original exchange event')
        else:
            need(event['kind']=='owner'and event['frame']==frame and event['live']==1
                 and event['sha256']in owners and len(owners[event['sha256']])==event['length'],
                 'entire live original Owner at the recorded frame')
    need(frame==len(requests),'all exchanges consumed')
    for index,(request,response,row)in enumerate(zip(requests,responses,observations['frames']),1):
        status,result=wire.parse(response)
        need(row['frame']==index and row['request_sha256']==sha(request)
             and row['response_sha256']==sha(response) and row['observed_status']==status,
             'original full frame/status identity')
        if successful:need(status==row['expected_status'],'all successful control expectations')
    transport=None
    if successful:
        transport=inputs.json(folder/'transport/transport.json')
        need(transport['exit_code']==0 and transport['executable_sha256']==ELF_SHA
             and transport['responses_before_stdin_eof']is True
             and len(transport['rows'])==transport['frames']==len(requests),'complete successful child')
        for index,(response,row)in enumerate(zip(responses,transport['rows']),1):
            need(row['frame']==index and row['pid']==transport['pid']and row['stdin_open']is True
                 and row['response_bytes']==len(response),'each actual transport exchange')
    else:
        need(not(folder/'case.json').exists()and not(folder/'transport/transport.json').exists(),
             'failed prefix does not invent a terminal child record')
    return observations,events,objects,requests,responses,owners,transport

def all_eight_again(case,plan,owners,core,parts):
    native,arena,wire,observer=parts;kind=plan['kind'];row=dict(plan['row'],case_id=plan['case_id'])
    for item in case['physical']:
        m=observer.Memory(owners[item['owner_sha256']])
        if kind in ('sole-saved-unpack','last-saved-release'):
            handles={name:value['token']for name,value in item['roles'].items()}
            saved={name:dict(token=value['token'],version=value['row'][4])
                   for name,value in item['audit']['saved'].items()}
            physical,audited=core.audit(m,arena,handles,saved,row)
            need(physical==item['roles']and audited==item['audit'],'all retention tables independently decoded')
        elif kind=='legacy-mixed':
            tables=arena.live_tables(m)
            need({k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()}==item['tables']
                 and arena.inspect(m)==item['arena'],'all eight mixed legacy/typed tables and pages')
            need({name:m.tensor(value['token'])for name,value in item['physical'].items()}==item['physical'],
                 'all old/new public Tensor bytes and descriptor geometry')
            for name,value in item['saved'].items():
                if name=='typed':
                    actual=core.saved_image(m,value['token'],row,value['row'][4])
                else:
                    tokens=[token for token,saved_row in tables['5'].items()if list(saved_row)==value['row']]
                    need(len(tokens)==1,'unique actual old Saved handle from full table')
                    token=tokens[0];sr=m.row(5,token);hr=m.row(6,sr[7]);metadata=m.storage(hr[2])[1]
                    actual=dict(row=list(sr),hold=list(hr),metadata_hex=metadata.hex())
                need(actual==value,'entire original old128 or new dynamic Saved image')
        else:
            tables=arena.live_tables(m)
            need({k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()}==item['all_eight_tables'],
                 'all eight actual AD-domain tables')
            witnesses={}
            for name,value in item['raw_witnesses'].items():
                tokens=[token for token,public in tables['1'].items()if list(public)==value['public']]
                need(len(tokens)==1,'unique real AD handle from its complete table row')
                witnesses[name]=native.input_witness(m,tokens[0])
            need(witnesses==item['raw_witnesses'],'all complete real AD witnesses; strict noAD reader not weakened')
            need(not tables['5'],'AD-domain refusal created no Saved')
            if not item['raw_witnesses']:arena.inspect(m,reclaimed=True)

def failed_prefix(root,plan,parts,inputs):
    native,arena,wire,observer=parts;folder=root/'native'/plan['case_id']
    obs,events,objects,requests,responses,owners,transport=capture(folder,inputs,wire,successful=False)
    need(len(requests)==3 and [f['observed_status']for f in obs['frames']]==[0,0,9]
         and [f['expected_status']for f in obs['frames']]==[0,0,7],
         'original fixture failure remains status9 versus expected7 at third frame')
    s,values=wire.parse(responses[0]);need(s==0 and len(values)==1,'actual original created AD base')
    token=values[0]['value'];row=plan['row'];geometry=native.geometry(row);data=bytes.fromhex(row['physical_hex'])
    expected=[wire.packet([(147,1,1,wire.Payload(geometry),len(geometry),wire.Payload(data),len(data),0)]),
              wire.packet([(202,1,1,token,0,0,0,0)]),
              wire.packet([(219,1,1,token,0,0,0,0)])]
    need(requests==expected and wire.parse(responses[-1])==(9,[]),'all original failing commands unchanged')
    pre=[e for e in events if e['kind']=='owner'and e['frame']==2][-1]
    memory=observer.Memory(owners[pre['sha256']]);witness=native.input_witness(memory,token)
    need(witness['descriptor'][4]==1 and not arena.live_tables(memory)['5'],
         'real requires-grad fixture; no Saved before rejected request')
    decoded={}
    for digest,raw in owners.items():
        if raw:
            tables=arena.live_tables(observer.Memory(raw))
            decoded[digest]={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()}
        else:decoded[digest]={'original_empty_owner':True}
    return dict(original_failure_preserved=True,frames=3,owners=len(obs['owners']),
        unique_owner_objects=len(owners),decoded_owner_bytes=sum(map(len,owners.values())),
        expected_status=7,actual_status=9,whole_original_AD_witness=witness,all_original_Owner_tables=decoded,
        after_refusal_Owner_capture_present=any(e['kind']=='owner'and e['frame']==3 for e in events),
        successful_child_terminal_present=False,qualification=False)

def read_all(first,first_manifest,tail,tail_manifest,inputs):
    group_results=[];original_plans=None;original_source_files=None;original_build=None;partial=None
    for name,root,manifest_path in (('first',Path(first),Path(first_manifest)),('tail',Path(tail),Path(tail_manifest))):
        root=root.resolve(strict=True);group=GROUPS[name];manifest=inputs.json(manifest_path,group['manifest'])
        census=member_census(root,manifest,inputs)
        need(census==dict(files=group['files'],bytes=group['bytes']),'complete original archive boundary')
        report=inputs.json(root/'native/report.json');plans=inputs.json(root/'native/plans.json')
        need(report['Torch_executed']is False and report['original36_modified']is False
             and report['completed']==group['completed']and report['planned']==group['planned'],
             'original planned/completed populations remain separate')
        if name=='first':
            need(report['schema']=='heptatorch.typed-saved219.separate19-controls.v1'
                 and report['status']=='FAILED'and len(report['errors'])==1
                 and report['errors'][0]['case_id']=='noAD-refuses-leaf-0'
                 and "('219-noAD-domain-refusal', 'status', 9, 7)"in report['errors'][0]['traceback'],
                 'entire first failed19 report preserved')
        else:
            need(report['schema']=='heptatorch.typed-saved219.independent-AD-tail6.v2'
                 and report['status']=='PASS_NATIVE_AD_DOMAIN_TAIL6'and report['errors']==[],
                 'separate actual six-case correction')
        source=root/'fixed36-execution-source'
        need(report['source_files']=={path:row['sha256']for path,row in FROZEN_FILES.items()},
             'all14 original finite36 sources unmodified')
        for path,pin in FROZEN_FILES.items():inputs.read(source/path,pin)
        control_path=root/'execution-source/controls.py'
        controls=module(control_path,'saved219_original_controls_'+name,group['controller']['sha256'],inputs)
        full=controls.plans(source);need(len(full)==19,'original nineteen frozen control recipes')
        if name=='first':
            original_plans=full;original_source_files=report['source_files'];original_build=report['build']
            need(plans==full,'entire first19 plan')
            selected=plans[:13]
        else:
            need(full==original_plans and plans==original_plans[13:]
                 and report['source_files']==original_source_files and report['build']==original_build,
                 'same original six AD inputs, full same14 source and exact own-cold metadata')
            selected=plans
        need(report['build']['artifacts']['heptatorch']['bytes']==8056832
             and report['build']['artifacts']['heptatorch']['sha256']==ELF_SHA
             and report['build']['artifacts']['runtime.hepta']['sha256']==SOURCE_SHA,
             'own typed Saved cold source/ELF identity')
        process=process_record(root,inputs,report,group)
        core=module(source/'native/saved_core.py','saved219_core_'+name,CORE_SHA,inputs);parts=core.framework()
        native,arena,wire,observer=parts
        counts=dict(cases=0,frames=0,owners=0,unique_owner_objects=0,decoded_owner_bytes=0,
                    physical_checkpoints=0,snapshots=0,snapshot_fields=0,alias_relations=0,
                    controls=0,readonly_bytes=0,rollback_bytes=0)
        cases=[]
        for plan in selected:
            folder=root/'native'/plan['case_id'];case=inputs.json(folder/'case.json')
            obs,events,objects,requests,responses,owners,transport=capture(folder,inputs,wire,successful=True)
            need(case['plan']==plan and case['frames']==len(requests)and case['owners']==len(obs['owners'])
                 and case['child_exit']==0 and case['Torch_executed']is False,'complete original successful control')
            replay=ControlReplaySession(events,owners,requests,responses,transport)
            run,reproduced=controls.execute(plan,source,Path('/unexecuted-native-image'),folder,session=replay,persist=False)
            need(run.session.session is replay and replay.finished and reproduced==case,
                 'whole original control code replays unchanged without launching a child')
            need(run.frames==obs['frames']and run.owners==obs['owners']and run.structural==obs['structural']
                 and run.events==events and run.rollback_bytes==obs['rollback_bytes']==case['rollback_bytes']
                 and run.readonly_bytes==obs['readonly_bytes']==case['readonly_bytes'],
                 'entire original frames, Owners, event order, rollback and readonly bytes')
            need(set(run.owner_objects)==set(objects),'all and only original Owner objects')
            for digest,record in run.owner_objects.items():
                need({k:record[k]for k in ('file','bytes','sha256')}==
                     {k:objects[digest][k]for k in ('file','bytes','sha256')},
                     'raw Owner identity; newly recompressed bytes never attributed to old capture')
            all_eight_again(case,plan,owners,core,parts)
            counts['cases']+=1;counts['frames']+=len(requests);counts['owners']+=len(obs['owners'])
            counts['unique_owner_objects']+=len(objects);counts['decoded_owner_bytes']+=sum(map(len,owners.values()))
            counts['physical_checkpoints']+=len(case['physical'])
            counts['snapshots']+=sum(len(c['snapshots'])for c in case.get('timeline',[]))
            counts['snapshot_fields']+=sum(len(s)for c in case.get('timeline',[])for s in c['snapshots'].values())
            counts['alias_relations']+=sum(len(c['relations'])for c in case.get('timeline',[]))
            counts['controls']+=len(case.get('controls',[]));counts['readonly_bytes']+=run.readonly_bytes;counts['rollback_bytes']+=run.rollback_bytes
            cases.append(dict(case_id=plan['case_id'],kind=plan['kind'],frames=len(requests),owners=len(obs['owners'])))
        need(cases==report['results'],'complete original result order')
        for key in ('frames','owners','readonly_bytes','rollback_bytes'):
            need(counts[key]==report[key]==group[key],('original group totals',name,key))
        if name=='first':partial=failed_prefix(root,original_plans[13],parts,inputs)
        group_results.append(dict(group=name,original_status=report['status'],original_process=process,
            original_case_ids=[p['case_id']for p in selected],counts=counts,census=census))
    total={key:sum(g['counts'][key]for g in group_results)for key in group_results[0]['counts']}
    need(total['cases']==19 and total['frames']==150 and total['owners']==472,
         'split completed13 plus corrected6; original failure not converted to a successful19 run')
    return dict(schema='heptatorch.typed-saved219.completed13-and-independentAD6-pure.v1',
        status='PASS_SPLIT_NATIVE_RECORD_REPLAY_ONLY',groups=group_results,counts=total,
        original_failed_prefix=partial,original19_native_status='FAILED',
        actual_independent_tail6_status='PASS_NATIVE_AD_DOMAIN_TAIL6',original36_unmodified=True,
        all_original_source14_and_eight_owner_tables_checked=True,source_sha256=SOURCE_SHA,elf_sha256=ELF_SHA,
        native_executed=False,Torch_executed=False,full_SavedVariable_qualification=False)

def main():
    p=argparse.ArgumentParser()
    for name in ('first','first-manifest','tail','tail-manifest','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                         'isolated read-only record replay')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    inputs=Inputs();result=read_all(a.first,a.first_manifest,a.tail,a.tail_manifest,inputs)
    result['complete_inputs']=inputs.recheck()
    need(not a.output.exists(),'new independent pure result');a.output.mkdir(parents=True)
    dump(a.output/'report.json',result)
    print(json.dumps({k:result[k]for k in ('status','counts','original19_native_status')},sort_keys=True))
if __name__=='__main__':main()
