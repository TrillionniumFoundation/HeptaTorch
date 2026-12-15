#!/usr/bin/env python3
"""Full offline replay of wire220's finite native capture; never launches HIA."""
from pathlib import Path,PurePosixPath
import argparse,gzip,json,resource,stat,sys,struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump,module
MANIFEST_SHA='b4d038438dcb75d714a228faebfea693c5b2b9305f8d1f3febf0a995699f3755'
ELF_SHA='9fb81c8a57e1e2825c7e93dae4ccf84193a7b85fb397aa1bfa1ce90e212d5414'
CORE_SHA='c966732a07a970a1a6b9b83d44378f3e7f41d20099af47a1138c3058cf0f8328'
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



def read_all(root,inputs):
 root=Path(root).resolve(strict=True);wanted=set()
 def read(name):
  path=relative_file(root,name);wanted.add(path);return inputs.read(path)
 report=json.loads(read('report.json'));preflight=json.loads(read('preflight.json'))
 need(report['schema']=='heptatorch.original-saved220.native-finite16.v1'
      and report['status']=='PASS_NATIVE_ORIGINAL_TENSOR_AND_EIGHT_OWNER_TABLES_ONLY'
      and report['original_plan_cases']==report['completed_cases']==16
      and report['complete_plan_run']is True and report['errors']==[]
      and report['Torch_executed']is False and report['full_SavedVariable_qualification']is False,
      'entire finite original report, no Torch/general qualification')
 raw=read('source/source-manifest.json');need(sha(raw)==MANIFEST_SHA,'fixed actual18 execution sources')
 manifest=json.loads(raw)
 for name,pin in manifest['files'].items():
  raw=read('source/'+name);need(len(raw)==pin['bytes']and sha(raw)==pin['sha256'],'complete executed source '+name)
 plan=json.loads(read('source/fixed-inputs.json'));recipes=plan['cases']
 need(plan['case_count']==len(recipes)==16 and report['selected_case_ids']==[r['case_id']for r in recipes]
      ==preflight['selected_case_ids'],'all16 independent original-input recipes in order')
 core=module(root/'source/native/original_core.py','saved219_frozen_replay_core',CORE_SHA,inputs)
 parts=core.framework();native,arena,wire,observer=parts
 counts=dict(cases=0,frames=0,owners=0,unique_owner_objects=0,decoded_owner_bytes=0,
             snapshots=0,snapshot_fields=0,alias_relations=0,controls=0,readonly_bytes=0,rollback_bytes=0)
 for recipe in recipes:
  release_order=plan['release_order'][recipe['case_id']]
  need(release_order in ('tensor-last','saved-last'),'declared exact release order')
  expected_frames,expected_owners=(49,156)if release_order=='tensor-last'else(48,153)
  folder=root/recipe['case_id']
  def child_read(name):
   path=relative_file(folder,name);wanted.add(path);return inputs.read(path)
  case=json.loads(child_read('case.json'));observations=json.loads(child_read('observations.json'))
  events=json.loads(child_read('events.json'));objects=json.loads(child_read('owner-objects.json'))
  transport=json.loads(child_read('transport/transport.json'))
  need(case['recipe']==recipe and case['case_id']==recipe['case_id']and case['child_exit']==transport['exit_code']==0
       and transport['executable_sha256']==ELF_SHA and transport['responses_before_stdin_eof']is True,
       'exact child identity and successful finite termination')
  requests=frames(child_read('transport/requests.frames.bin'),b'HTOWNR01')
  responses=frames(child_read('transport/responses.frames.bin'),b'HTOWNS01')
  need(len(requests)==len(responses)==len(observations['frames'])==case['frames']==transport['frames']
       ==len(transport['rows'])==expected_frames,'all actual fixed48 or49 frames per lifetime')
  for index,(request,response,frame_row,tr)in enumerate(zip(requests,responses,observations['frames'],transport['rows']),1):
   status,result=wire.parse(response)
   need(frame_row['frame']==tr['frame']==index and frame_row['request_sha256']==sha(request)
        and frame_row['response_sha256']==sha(response)
        and status==frame_row['observed_status']==frame_row['expected_status']
        and tr['pid']==transport['pid']and tr['stdin_open']is True and tr['response_bytes']==len(response),
        'every actual request/response/status/transport row')
  owners={}
  for digest,owner_row in objects.items():
   need(owner_row['file']=='owners/'+digest+'.bin.gz','content addressed complete original Owner')
   compressed=child_read(owner_row['file']);raw=gzip.decompress(compressed)
   need(len(compressed)==owner_row['compressed_bytes']and sha(compressed)==owner_row['compressed_sha256']
        and len(raw)==owner_row['bytes']and sha(raw)==digest==owner_row['sha256'],'full compressed+raw Owner')
   owners[digest]=raw
  need(len(observations['owners'])==case['owners']==expected_owners
       and [dict(r,kind='owner')for r in observations['owners']]==[r for r in events if r['kind']=='owner'],
       'all153 or156 original Owner reads in exact event order')
  replay=ReplaySession(events,owners,requests,responses,transport)
  active=core.OriginalRun(parts,Path('/unexecuted-original-image'),folder,recipe,release_order=release_order,session=replay,persist=False)
  reproduced=active.execute();run=active.run
  need(run.session.session is replay and replay.finished and (json.dumps(reproduced,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()==child_read('case.json'),
       'whole original bytes, Saved, Version, eight-table, refusal, rollback and release predicates replayed')
  need(run.frames==observations['frames']and run.owners==observations['owners']
       and run.events==events and run.structural==observations['structural']
       and run.rollback_bytes==observations['rollback_bytes']
       and run.readonly_bytes==observations['readonly_bytes'],'entire original logical capture reproduced')
  need(set(run.owner_objects)==set(objects),'all and only original complete Owner objects')
  for digest,record in run.owner_objects.items():
   need({k:record[k]for k in ('file','bytes','sha256')}=={k:objects[digest][k]for k in ('file','bytes','sha256')},
        'raw Owner identity unchanged; new compression is not attributed to old execution')
  for observation in case['physical']:
   memory=observer.Memory(owners[observation['owner_sha256']])
   handles={name:value['token']for name,value in observation['roles'].items()}
   saved={name:dict(token=value['token'],version=value['row'][4])for name,value in observation['audit']['saved'].items()}
   physical,audited=core.audit(memory,arena,handles,saved,recipe,case['original_node'],case['original_incarnation'])
   need(physical==observation['roles']and {**audited,'retained_nodes':{str(k):v for k,v in audited['retained_nodes'].items()}}==observation['audit'],'all eight Owner tables independently decoded again')
  counts['cases']+=1;counts['frames']+=len(requests);counts['owners']+=len(observations['owners'])
  counts['unique_owner_objects']+=len(objects);counts['decoded_owner_bytes']+=sum(map(len,owners.values()))
  counts['snapshots']+=sum(len(t['snapshots'])for t in case['timeline'])
  counts['snapshot_fields']+=sum(len(s)for t in case['timeline']for s in t['snapshots'].values())
  counts['alias_relations']+=sum(len(t['relations'])for t in case['timeline'])
  counts['controls']+=len(case['controls']);counts['readonly_bytes']+=run.readonly_bytes;counts['rollback_bytes']+=run.rollback_bytes
 actual=set()
 for path in root.rglob('*'):
  st=path.lstat()
  if stat.S_ISREG(st.st_mode):
   need(st.st_nlink==1,'regular single-link original record');actual.add(path.resolve())
  else:need(stat.S_ISDIR(st.st_mode),'no symlink/special original record')
 need(actual=={p.resolve()for p in wanted},'whole original record census')
 for key in ('frames','owners','snapshots','snapshot_fields','alias_relations','controls','readonly_bytes','rollback_bytes'):
  need(counts[key]==report[key],('actual aggregate count',key))
 need((counts['cases'],counts['frames'],counts['owners'],counts['snapshots'],counts['snapshot_fields'],counts['controls'])==
      (16,776,2472,392,6664,336),'entire executed finite denominator')
 return dict(schema='heptatorch.original-saved220.full-native-record-replay.v1',
  status='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY',counts=counts,source_sha256='fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa',
  elf_sha256=ELF_SHA,native_executed=False,Torch_executed=False,full_SavedVariable_qualification=False,
  original_execution_source_preserved=True,all_original_owner_bytes_and_error_conditions_replayed=True)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
 a=parser.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated pure replay')
 resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
 inputs=Inputs();result=read_all(a.native,inputs);result['complete_inputs']=inputs.recheck()
 need(not a.output.exists(),'new independent read-only result');a.output.mkdir(parents=True)
 dump(a.output/'report.json',result);print(json.dumps({k:result[k]for k in ('status','counts')},sort_keys=True))
if __name__=='__main__':main()
