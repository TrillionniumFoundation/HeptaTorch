"""Replay exact original frames and complete Owner snapshots without a process.

This reader performs no native execution, interpreter emulation or Torch import.
It supplies only the already captured bytes at each original event, and makes
the unchanged recipe/checker request those exact bytes in their original order.
"""
import json
from pathlib import Path
import struct
import zlib

from common import IMAGE, need, sha
from stream_inputs import census

MAX_FRAME=1<<20
MAX_OWNER=64<<20


def frames(raw,magic):
    rows=[]
    cursor=0
    while cursor<len(raw):
        need(len(raw)-cursor>=16,'complete original transport frame header')
        tag,size=struct.unpack_from('<8sQ',raw,cursor)
        need(tag==magic and 32<=size<=MAX_FRAME and cursor+16+size<=len(raw),
             'whole original bounded frame body')
        rows.append(raw[cursor+16:cursor+16+size])
        cursor+=16+size
    need(cursor==len(raw),'no unparsed transport tail')
    return rows


def gunzip(raw,expected):
    need(type(expected)is int and 0<=expected<=MAX_OWNER,'original full Owner size bound')
    decoder=zlib.decompressobj(31)
    value=decoder.decompress(raw,expected+1)
    need(len(value)==expected and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         'one complete bounded gzip member without tail or expansion overflow')
    return value


class ReplaySession:
    def __init__(self,path,inputs):
        self.path=Path(path).absolute()
        self.inputs=inputs
        self.events=inputs.json(self.path/'events.json')
        self.owners=inputs.json(self.path/'owner-objects.json')
        self.original_observations=inputs.json(self.path/'observations.json')
        self.original_case=inputs.json(self.path/'case-report.json')
        self.transport=inputs.json(self.path/'transport/transport.json')
        self.requests=frames(inputs.bind(self.path/'transport/requests.frames.bin'),b'HTOWNR01')
        self.responses=frames(inputs.bind(self.path/'transport/responses.frames.bin'),b'HTOWNS01')
        need(set(self.transport)=={'pid','frames','executable_sha256','rows','exit_code','responses_before_stdin_eof'},
             'complete original transport receipt schema')
        self.pid=self.transport['pid']
        need(type(self.pid)is int and self.pid>0,'actual original child PID')
        self.binary_sha256=self.transport['executable_sha256']
        need(self.binary_sha256==IMAGE and self.transport['exit_code']==0
             and self.transport['responses_before_stdin_eof']is True,'actual same-image zero exit and live-stream boundary')
        count=self.transport['frames']
        need(type(count)is int and count>0 and len(self.requests)==len(self.responses)==len(self.transport['rows'])==count,
             'complete original process frame census')
        for i,(response,row)in enumerate(zip(self.responses,self.transport['rows']),1):
            need(row==dict(frame=i,pid=self.pid,response_bytes=len(response),stdin_open=True),
                 'each original live response belongs to this one actual process')
        self.event_index=0
        self.frames=0
        self.finished=False
        self.exit_code=None
        self.cache=None
        self.used_owners=set()
        expected_files={'events.json','owner-objects.json','observations.json','case-report.json',
                        'transport/transport.json','transport/requests.frames.bin','transport/responses.frames.bin'}
        for digest,row in self.owners.items():
            need(set(row)=={'file','bytes','sha256','compressed_bytes','compressed_sha256'}
                 and digest==row['sha256']and row['file']=='owners/'+digest+'.bin.gz',
                 'fixed complete original Owner CAS record')
            expected_files.add(row['file'])
        population=census(self.path,inputs)
        need(set(population['files'])==expected_files and set(population['directories'])=={'owners','transport'},
             'complete exact case file population, no resolved aliases or ignored special files')

    def next_event(self,kind):
        need(not self.finished and self.event_index<len(self.events),'original event still available')
        event=self.events[self.event_index]
        need(event['kind']==kind,'original Owner/frame event order')
        self.event_index+=1
        return event

    def owner(self):
        event=self.next_event('owner')
        need(set(event)=={'kind','label','frame','pointer','length','live','sha256','file'}
             and event['frame']==self.frames and event['live']==1,'original complete live Owner event')
        digest=event['sha256']
        row=self.owners[digest]
        need(event['length']==row['bytes']and event['file']==row['file']
             and type(event['pointer'])is int and event['pointer']>=0
             and (event['pointer']==0)==(event['length']==0),'actual original pointer/extent relation')
        if self.cache is None or self.cache[0]!=digest:
            compressed=self.inputs.bind(self.path/row['file'],row['compressed_sha256'])
            need(len(compressed)==row['compressed_bytes'],'full original compressed Owner length')
            raw=gunzip(compressed,row['bytes'])
            need(sha(raw)==digest,'complete original Owner bytes')
            self.cache=(digest,raw)
        self.used_owners.add(digest)
        return dict(pointer=event['pointer'],length=row['bytes'],bytes=self.cache[1],live=1)

    def exchange(self,request):
        event=self.next_event('exchange')
        need(set(event)=={'kind','frame','request_bytes','response_bytes','request_sha256','response_sha256'},
             'original complete exchange event schema')
        need(self.frames<len(self.requests)and request==self.requests[self.frames],
             'entire original request reproduced byte-for-byte')
        response=self.responses[self.frames]
        self.frames+=1
        need(event==dict(kind='exchange',frame=self.frames,request_bytes=len(request),response_bytes=len(response),
             request_sha256=sha(request),response_sha256=sha(response)),
             'all original request/response event fields reproduced')
        return response

    def poll(self):
        return self.exit_code

    def finish(self):
        need(self.frames==len(self.requests)and self.event_index==len(self.events)
             and self.used_owners==set(self.owners),'every original frame, event and full Owner object consumed')
        self.finished=True
        self.exit_code=0


def compare_capture(record,replay,row):
    need(record.session.session is replay,'explicit real replay session under original EventSession')
    need(replay.finished,'complete original EOF is reached')
    wanted=replay.original_observations
    actual=dict(frames=record.frames,owners=record.owners,structural=record.structural,
                rollback_bytes=record.rollback_bytes,readonly_bytes=record.readonly_bytes)
    need(actual==wanted,'all original captured frame/Owner/structural/rollback observations reproduced')
    need(record.events==replay.events and record.owner_objects==replay.owners,
         'complete original event order and CAS bodies reproduced')
    need(row==replay.original_case,'entire original case report reconstructed, with all dynamic counters')
    return dict(frames=replay.frames,full_Owner_captures=len(record.owners),
        full_Owner_objects=len(record.owner_objects),structural_frames=len(record.structural),
        rollback_bytes=record.rollback_bytes,complete_case_report_equal=True,
        complete_original_transport_and_event_bytes_consumed=True,native_or_Torch_executed=False)
