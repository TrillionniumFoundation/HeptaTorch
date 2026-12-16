"""Admit the recorded empty Owner only before the first initialization frame."""
from types import SimpleNamespace
EMPTY_SHA='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'

def adapt(original):
    observed=[]
    class Session(original.Session):
        def owner(self,label):
            if self.owner_at != 0:
                return super().owner(label)
            original.need(self.at==0 and self.frames and self.owners,'initial Owner precedes the first frame')
            frame=self.frames[0];row=self.owners[0]
            original.need(frame['frame']==1 and frame['commands']==0
                and frame['expected_status']==frame['observed_status']==0
                and frame['label'].endswith('/initialize')
                and label==frame['label']+'-complete-frame-before',
                'only the complete endpoint before the original empty initialization packet')
            original.need(self.requests[0]==original.encode([])
                and original.response(self.responses[0])==(0,[]),
                'whole actual initialization request and complete successful response')
            original.need(row==dict(label=label,frame=0,pid=self.pid,pointer=0,length=0,live=1,sha256=EMPTY_SHA),
                'exact zero pointer, zero extent, live child, empty digest and original PID before initialization')
            raw=self.cas.get(EMPTY_SHA,0)
            original.need(raw==b'','the complete retained empty Owner manifest contains no bytes')
            self.owner_at+=1
            observed.append(dict(session=self.path.name,frame=0,pid=self.pid,sha256=EMPTY_SHA))
            return row,raw
    for name in ('__init__','call','memory','finish'):
        original.need(getattr(Session,name) is getattr(original.Session,name),
            'all original traffic, status, positive-extent Owner and final-census predicates unchanged')
    proxy=SimpleNamespace(Session=Session,Payload=original.Payload,encode=original.encode,
        response=original.response,ref=original.ref)
    return proxy,observed
