#!/usr/bin/env python3
"""Full offline replay of every recorded wire218 frame and all eight Owner tables."""
from pathlib import Path,PurePosixPath
import argparse,gzip,json,resource,stat,sys,struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump
import admit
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



def read_all(root,binding_path,build,reference,repository,inputs):
    import native_core as core
    import native_controls as controls
    import reference_records
    import qualify
    root=Path(root).resolve(strict=True)
    binding,manifest,binary=admit.bind(binding_path,build,HERE.parent/'source-manifest.json',repository,inputs)
    for name in ('reference_actual','reference_root'):admit.whole(inputs,binding[name])
    original,reference_proof=reference_records.read_all(reference,repository,inputs)
    refs={r['case_id']:r for r in original};plan=inputs.json(HERE.parent/'reference/fixed-inputs.json')
    selected=qualify.expected_cases(plan,controls);parts=core.framework()
    native,arena,audit,wire,observer=parts
    complete=inputs.json(root/'report.json')
    need(complete['schema']=='heptatorch.typed-chain218.native-qualification.v1'
         and complete['status']=='PASS_FINITE_STRICT_ORACLE_AND_OWNER'
         and complete['source']==admit.SOURCE and complete['elf']==binding['elf']
         and complete['functions']==2077 and complete['objects']==38 and complete['artifacts']==120
         and complete['reference_proof']==reference_proof
         and complete['source_manifest']==admit.identity(inputs.read(HERE.parent/'source-manifest.json'))
         and complete['actual_binding']==admit.identity(inputs.read(binding_path))
         and complete['supported_lifetimes']==26 and complete['independent_domain_observations']==4
         and complete['native_control_children']==14 and complete['child_count']==44
         and complete['native_domain_refusal_children']==4
         and complete['domain_refusals_are_not_Torch_rejections']is True
         and complete['general_autograd_qualified']is False and complete['Torch_executed']is False
         and complete['H_executed']is False,'whole own2077 Add-layout qualification report')
    need([(r['recipe'],r['kind'])for r in complete['cases']]==selected,'all44 recipes and kinds in fixed order')
    wanted={root/'report.json'};counts=dict(children=0,frames=0,owners=0,owner_unique=0,
       snapshots=0,complete_gate_replays=0,rollback_bytes=0,readonly_bytes=0)
    for (row,kind),declared in zip(selected,complete['cases']):
        folder=root/row['case_id']
        def read(name):
            path=relative_file(folder,name);wanted.add(path);return inputs.read(path)
        case=json.loads(read('case-report.json'));observation=json.loads(read('observations.json'))
        objects=json.loads(read('owner-objects.json'));events=json.loads(read('events.json'))
        transport=json.loads(read('transport/transport.json'))
        need(case==declared['result'] and declared['case_id']==row['case_id']
             and case['child_exit']==transport['exit_code']==0
             and transport['executable_sha256']==binding['elf']['sha256']
             and transport['responses_before_stdin_eof']is True,'entire actual native child')
        requests = frames(read('transport/requests.frames.bin'), b'HTOWNR01')
        responses = frames(read('transport/responses.frames.bin'), b'HTOWNS01')
        need(len(requests) == len(responses) == len(observation['frames']) == transport['frames']
             == case['frames'] == len(transport['rows']), 'full actual child frame census')
        for index, (request, response, frame_row, tr) in enumerate(zip(requests, responses,
                observation['frames'], transport['rows']), 1):
            status, records = wire.parse(response)
            need(frame_row['frame'] == tr['frame'] == index and frame_row['request_sha256'] == sha(request)
                 and frame_row['response_sha256'] == sha(response)
                 and status == frame_row['observed_status'] == frame_row['expected_status']
                 and tr['pid'] == transport['pid'] and tr['stdin_open']
                 and tr['response_bytes'] == len(response), 'all original status/transport fields')
        owners = {}
        for digest, owner_row in objects.items():
            need(owner_row['file'] == 'owners/' + digest + '.bin.gz', 'complete content-addressed Owner name')
            compressed = read(owner_row['file'])
            raw = gzip.decompress(compressed)
            need(len(compressed) == owner_row['compressed_bytes'] and sha(compressed) == owner_row['compressed_sha256']
                 and len(raw) == owner_row['bytes'] and sha(raw) == digest == owner_row['sha256'],
                 'whole original compressed and decompressed Owner')
            owners[digest] = raw
        need(len(observation['owners']) == case['owners']
             and [dict(row, kind='owner') for row in observation['owners']]
                 == [row for row in events if row['kind'] == 'owner'], 'every original Owner event')

        replay=ReplaySession(events,owners,requests,responses,transport)
        reproduced,value=qualify.execute_case(core,controls,parts,binary,folder,row,kind,
            refs.get(row['case_id']),session=replay,persist=False)
        run=reproduced.run
        need(run.session.session is replay and replay.finished and value==case,
             'all original numerical, Owner, refusal, rollback and release predicates replayed')
        need(run.frames==observation['frames'] and run.owners==observation['owners']
             and run.events==events and run.structural==observation['structural']
             and run.rollback_bytes==observation['rollback_bytes']
             and run.readonly_bytes==observation['readonly_bytes'],'whole original logical capture reproduced')
        need(set(run.owner_objects)==set(objects),'all and only complete original Owner objects')
        for digest,record in run.owner_objects.items():
            need({k:record[k]for k in ('file','bytes','sha256')}==
                 {k:objects[digest][k]for k in ('file','bytes','sha256')},
                 'raw Owner unchanged; new compression is not claimed as old compression')
        for snapshot in case['physical_snapshots']:
            memory=observer.Memory(owners[snapshot['owner_sha256']])
            physical={n:core.layout(memory,p['node'])for n,p in snapshot['roles'].items()}
            need(physical==snapshot['roles'] and audit(memory,{n:p['token']for n,p in physical.items()},physical)==snapshot['audit'],
                 'independent complete Owner decode and all eight table predicates')
        counts['children']+=1;counts['complete_gate_replays']+=1
        counts['frames']+=len(requests);counts['owners']+=len(observation['owners'])
        counts['owner_unique']+=len(objects);counts['snapshots']+=len(case['snapshots'])
        counts['rollback_bytes']+=run.rollback_bytes;counts['readonly_bytes']+=run.readonly_bytes
    actual=set()
    for path in root.rglob('*'):
        st=path.lstat()
        if stat.S_ISREG(st.st_mode):
            need(st.st_nlink==1,'ordinary single-link complete record');actual.add(path.resolve())
        else:need(stat.S_ISDIR(st.st_mode),'no symlink or special record entry')
    need(actual=={p.resolve()for p in wanted},'whole original native evidence population')
    need(counts['children']==counts['complete_gate_replays']==44
         and all(counts[k]==complete[k]for k in ('frames','owners','snapshots')),
         'all actual complete records and declared totals reproduced')
    return dict(schema='heptatorch.typed-chain218.pure-replay.v1',status='PASS_FULL_RECORD_REPLAY',
        counts=counts,source=admit.SOURCE,elf=binding['elf'],
        native_executed=False,Torch_executed=False,original_native_and_reference_preserved=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('native','binding','build','reference','repository','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure reader')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    inputs=Inputs();result=read_all(a.native,a.binding,a.build,a.reference,a.repository,inputs)
    result['complete_inputs']=inputs.recheck()
    need(not a.output.exists(),'new pure output directory');a.output.mkdir(parents=True)
    dump(a.output/'report.json',result);print(json.dumps({k:result[k]for k in ('status','counts')},sort_keys=True))

if __name__=='__main__':main()
