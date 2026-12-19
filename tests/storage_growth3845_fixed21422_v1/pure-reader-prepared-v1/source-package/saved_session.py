"""Strictly consume original public frames and full Owner captures; no process API."""
import gzip,hashlib,json,struct
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()

class SavedSession:
    """The original CapturedRun session interface backed only by complete raw files."""
    def __init__(self,directory,binary_sha256,read):
        self.path=Path(directory).resolve(strict=True);self.read=read
        self.original_events=json.loads(read(self.path/'events.json'))
        self.original_observations=json.loads(read(self.path/'observations.json'))
        self.original_objects=json.loads(read(self.path/'owner-objects.json'))
        self.transport=json.loads(read(self.path/'transport/transport.json'))
        self.requests=read(self.path/'transport/requests.frames.bin')
        self.responses=read(self.path/'transport/responses.frames.bin')
        need(isinstance(self.original_events,list)and isinstance(self.original_objects,dict),'complete original event/object tables')
        need(set(self.transport)=={'pid','frames','executable_sha256','rows','exit_code','responses_before_stdin_eof'},'exact original transport schema')
        need(self.transport['executable_sha256']==binary_sha256 and self.transport['exit_code']==0
             and self.transport['responses_before_stdin_eof']is True,'actual original executable and clean transport terminal')
        need(type(self.transport['pid'])is int and self.transport['pid']>0 and type(self.transport['frames'])is int
             and len(self.transport['rows'])==self.transport['frames'],'every original transport row')
        self.binary_sha256=binary_sha256;self.frames=0;self.exit_code=None
        self.event_offset=0;self.request_offset=0;self.response_offset=0
        self.seen_owners=set();self.owner_cache={};self.closed=False
        expected={'events.json','observations.json','owner-objects.json','transport/transport.json',
                  'transport/requests.frames.bin','transport/responses.frames.bin'}
        for key,row in self.original_objects.items():
            need(set(row)=={'file','bytes','sha256','compressed_bytes','compressed_sha256'},'whole original Owner object schema')
            need(len(key)==64 and row['sha256']==key and row['file']=='owners/'+key+'.bin.gz','exact Owner content address')
            need(type(row['bytes'])is int and 0<=row['bytes']<=64*(1<<20)
                 and type(row['compressed_bytes'])is int and row['compressed_bytes']>0,'original Owner byte limits')
            expected.add(row['file'])
        actual=set()
        for p in self.path.rglob('*'):
            need(not p.is_symlink(),'no linked native raw member')
            if p.is_file():actual.add(p.relative_to(self.path).as_posix())
        need(actual==expected,'complete original raw population, no omitted or added member')
    def next_event(self,kind):
        need(not self.closed and self.event_offset<len(self.original_events),'complete original event available')
        row=self.original_events[self.event_offset]
        need(row['kind']==kind,'exact original owner/exchange event order')
        self.event_offset+=1;return row
    def owner(self):
        row=self.next_event('owner')
        need(set(row)=={'kind','label','frame','pointer','length','live','sha256','file'},'complete original Owner event schema')
        need(row['frame']==self.frames and row['live']==1 and type(row['pointer'])is int and row['pointer']>=0
             and type(row['length'])is int and 0<=row['length']<=64*(1<<20)
             and (row['pointer']==0)==(row['length']==0),'original live Owner pointer/size/frame')
        key=row['sha256'];need(key in self.original_objects,'Owner event has full original bytes')
        record=self.original_objects[key]
        need(row['file']==record['file']and row['length']==record['bytes'],'Owner event and object exact join')
        if key not in self.owner_cache:
            compressed=self.read(self.path/record['file'])
            need(len(compressed)==record['compressed_bytes']and sha(compressed)==record['compressed_sha256'],'complete captured compressed Owner')
            raw=gzip.decompress(compressed)
            need(len(raw)==record['bytes']and sha(raw)==key,'complete captured original Owner bytes')
            self.owner_cache[key]=raw
        self.seen_owners.add(key)
        return dict(pointer=row['pointer'],length=row['length'],bytes=self.owner_cache[key],live=1)
    def frame(self,stream,offset,magic):
        need(offset+16<=len(stream),'whole original transport header')
        actual,size=struct.unpack_from('<8sQ',stream,offset)
        need(actual==magic and offset+16+size<=len(stream),'exact original transport magic and bounded body')
        start=offset+16;return stream[start:start+size],start+size
    def exchange(self,request):
        event=self.next_event('exchange')
        need(set(event)=={'kind','frame','request_bytes','response_bytes','request_sha256','response_sha256'},'complete exchange event schema')
        original,self.request_offset=self.frame(self.requests,self.request_offset,b'HTOWNR01')
        response,self.response_offset=self.frame(self.responses,self.response_offset,b'HTOWNS01')
        need(bytes(request)==original and len(original)==event['request_bytes']and sha(original)==event['request_sha256'],
             'full regenerated original request, without byte normalization')
        need(32<=len(response)<=1<<20 and len(response)==event['response_bytes']and sha(response)==event['response_sha256'],
             'complete original bounded native response')
        self.frames+=1;need(event['frame']==self.frames,'one consecutive original exchange frame')
        row=self.transport['rows'][self.frames-1]
        need(row==dict(frame=self.frames,pid=self.transport['pid'],response_bytes=len(response),stdin_open=True),
             'exact original transport process/frame row')
        return response
    def finish(self):
        need(not self.closed and self.event_offset==len(self.original_events),'all original ordered events consumed')
        need(self.request_offset==len(self.requests)and self.response_offset==len(self.responses),'both complete raw streams consumed with no extra bytes')
        need(self.frames==self.transport['frames']and self.seen_owners==set(self.original_objects),'every original frame and Owner object consumed')
        self.closed=True;self.exit_code=self.transport['exit_code']
    def poll(self):return self.exit_code
    def verify_captured_run(self,run):
        need(self.closed and self.exit_code==0,'complete original saved terminal observed')
        need(run.events==self.original_events and run.owner_objects==self.original_objects,'whole original generated event and Owner object dictionaries')
        observed=dict(frames=run.frames,owners=run.owners,structural=run.structural,
                      rollback_bytes=run.rollback_bytes,readonly_bytes=run.readonly_bytes)
        need(observed==self.original_observations,'whole original observation dictionary, no dropped fields')
        return dict(frames=self.frames,owners=len(self.original_objects),owner_observations=len(run.owners),exit_code=0,
                    complete_request_bytes=len(self.requests),complete_response_bytes=len(self.responses),
                    request_sha256=sha(self.requests),response_sha256=sha(self.responses),
                    all_original_events_and_observations_equal=True)
