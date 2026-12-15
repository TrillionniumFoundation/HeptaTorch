"""Retain a failed child's remaining real streams without claiming a PASS.

The original successful transport and its predicates are unchanged. A failure
inside the original decoder may already have consumed a partial read; this
fallback records that limit rather than reconstructing an imaginary stream.
"""
import os
import select
import signal
import time

from common import need, pin, read, write


def preserve(record):
    need(record.persist_files,'failure capture is only for a real owned child')
    saved_error=None
    try:
        record.save()
    except BaseException as error:
        saved_error=repr(error)
    session=record.session.session
    need(not session.probe,'ordinary real owned-SGD process, without probe handshakes')
    session.close_input()
    streams={name:bytearray()for name in ('stdout','stderr')}
    descriptors={name:getattr(session,field)for name,field in (('stdout','output'),('stderr','stderr'))}
    eof={name:False for name in descriptors}
    unavailable={name:fd is None for name,fd in descriptors.items()}
    limited={name:False for name in descriptors}
    signals=[]
    started=time.monotonic()
    soft=started+5
    hard=soft+1
    stop=hard+1
    while time.monotonic()<stop:
        code=session.poll()
        pending={fd:name for name,fd in descriptors.items()if fd is not None and not eof[name]and not limited[name]}
        if code is not None and not pending:
            break
        now=time.monotonic()
        if code is None and now>=hard and 'SIGKILL'not in signals:
            try:
                os.kill(session.pid,signal.SIGKILL)
                signals.append('SIGKILL')
            except ProcessLookupError:
                pass
        elif code is None and now>=soft and 'SIGTERM'not in signals:
            try:
                os.kill(session.pid,signal.SIGTERM)
                signals.append('SIGTERM')
            except ProcessLookupError:
                pass
        if not pending:
            time.sleep(.001)
            continue
        ready,_,_=select.select(list(pending),[],[],.02)
        for fd in ready:
            name=pending[fd]
            part=os.read(fd,min(65536,(8<<20)-len(streams[name])))
            if not part:
                eof[name]=True
            else:
                streams[name].extend(part)
                if len(streams[name])==8<<20:
                    limited[name]=True
    code=session.poll()
    for field in ('input','output','stderr','marker','ack','read_control'):
        fd=getattr(session,field)
        if fd is not None:
            os.close(fd)
            setattr(session,field,None)
    for name in ('requests','responses'):
        stream=getattr(session,name,None)
        if stream is not None and not stream.closed:
            stream.flush()
            stream.close()
    tails={}
    for name,raw in streams.items():
        path=record.path/'transport'/('failure-'+name+'-remaining.bin')
        with path.open('xb')as stream:
            stream.write(raw)
        tails[name]=dict(pin(bytes(raw)),path=str(path),EOF_observed=eof[name],
                         descriptor_already_closed=unavailable[name],byte_limit_reached=limited[name])
    frames={}
    for name in ('requests.frames.bin','responses.frames.bin'):
        path=record.path/'transport'/name
        if path.exists():
            frames[name]=pin(read(path))
    receipt=dict(schema='heptatorch.owned-sgd.failed-child-remainder.v1',status='FAILED_CHILD_ONLY',
        actual_pid=session.pid,actual_exit_code=code,original_executable_sha256=session.binary_sha256,
        original_frames=session.frames,original_rows=session.rows,original_saved_frames=frames,
        remaining_streams=tails,termination_signals=signals,save_error=saved_error,
        complete_original_stream_claim=False,
        limitation='Bytes consumed before an exception by the unchanged original reader or finish method cannot be reconstructed. These files are only the original retained frames plus the actual unread remainders.',
        response_before_stdin_eof_proved_for_recorded_rows=True,
        native_success=False,qualification=False)
    write(record.path/'transport'/'failure-transport.json',receipt)
    return receipt
