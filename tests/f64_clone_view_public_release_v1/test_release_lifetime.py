"""Ordinary public release with live views and retained autograd references.

The same frozen file runs against the basis and the independently built image.
Expected gradients follow the identity/permutation coordinate maps. This suite
does not execute Torch or qualify the full compatibility/source contracts.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import struct
import sys
import traceback


def pin(path):
    with path.open('rb') as stream:
        before=os.fstat(stream.fileno())
        assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
        raw=stream.read()
        after=os.fstat(stream.fileno())
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    assert fields(before)==fields(after)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),device=before.st_dev,
                inode=before.st_ino,mode=stat.S_IMODE(before.st_mode),links=before.st_nlink,
                mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns)


def packed(values,dtype):
    return struct.pack('<'+str(len(values))+dtype.format,*values)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--sha256',required=True)
    parser.add_argument('--bindings',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    binary,bindings=args.binary.resolve(),args.bindings.resolve()
    native=pin(binary)
    assert native['sha256']==args.sha256
    byte_identity={key:native[key] for key in ('bytes','sha256')}
    sys.path.insert(0,str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve()==bindings/'heptatorch/__init__.py'
    args.output.mkdir(parents=True,exist_ok=False)
    sources={str(p):pin(p) for p in sorted((bindings/'heptatorch').glob('*.py'))}
    sources[str(Path(__file__).resolve())]=pin(Path(__file__))
    originals=args.output/'executed-sources'
    originals.mkdir()
    for index,name in enumerate(sources):
        (originals/f'{index:02d}-{Path(name).name}').write_bytes(Path(name).read_bytes())
    rows=[]

    def check_frames(directory,terminal):
        frames=[json.loads(line) for line in (directory/'frames.jsonl').read_text().splitlines()]
        assert len(frames)==terminal['completed_frames']
        for kind in ('request','response'):
            raw=(directory/(kind+'s.frames.bin')).read_bytes()
            at=0
            for frame in frames:
                size=frame[kind]['bytes'];piece=raw[at:at+size]
                assert len(piece)==size and hashlib.sha256(piece).hexdigest()==frame[kind]['sha256']
                assert struct.unpack_from('<Q',piece,8)[0]+16==size
                at+=size
            assert at==len(raw)
        return len(frames)

    def case(name,body):
        directory=args.output/name
        row=dict(name=name,status='FAIL',events=[])
        try:
            with ht.TensorSession(binary,expected_sha256=args.sha256,trace_directory=directory) as session:
                row['result']=body(session,row['events'])
                if not session.closed:
                    assert session.audit()
            terminal=json.loads((directory/'transport.json').read_text())
            assert terminal['clean_eof'] and terminal['process_stopped']
            assert terminal['exit_code']==0 and not terminal['cleanup_errors']
            assert terminal['binary_before']==terminal['binary_after']==byte_identity
            row['frames']=check_frames(directory,terminal)
            row['status']='PASS'
        except BaseException as error:
            row['error']=traceback.format_exc()
            if isinstance(error,ht.NativeError):
                row['native_status']=error.status
        terminal_path=directory/'transport.json'
        if terminal_path.exists():
            row['terminal']=json.loads(terminal_path.read_text())
            try:
                row['frames']=check_frames(directory,row['terminal'])
                row['frame_bytes_verified']=True
            except BaseException:
                row['frame_verification_error']=traceback.format_exc()
                row['status']='FAIL'
        rows.append(row)
        print(json.dumps({key:value for key,value in row.items() if key!='terminal'},sort_keys=True),flush=True)

    def unavailable(tensor):
        for method in (tensor.metadata,tensor.to_bytes,tensor.release):
            try:
                method()
            except ht.ProtocolError:
                pass
            else:
                raise AssertionError('released public Tensor remained usable')

    def release(session,tensor,label,events):
        events.append('release:'+label)
        tensor.release()
        unavailable(tensor)
        assert session.audit()
        events.append('released-and-audited:'+label)

    def make(session,shape,dtype,tracked=True,clones=1):
        count=math.prod(shape)
        values=[(index-3)/4 for index in range(count)]
        leaf=session.from_bytes(packed(values,dtype),shape,dtype=dtype,requires_grad=tracked)
        chain=[];parent=leaf
        for _ in range(clones):
            parent=parent.clone();chain.append(parent)
        assert parent.to_bytes()==packed(values,dtype)
        return leaf,chain,parent,values

    def weights(count,dtype):
        return [((index%7)-3)/8+(1099511627776.25 if index==0 and dtype is ht.float64 else 0)
                for index in range(count)]

    def expect_grad(leaf,expected,dtype):
        grad=leaf.grad
        assert grad is not None and grad.shape==leaf.shape and grad.dtype is dtype
        assert grad.to_bytes()==packed(expected,dtype)

    def direct(session,events,clones):
        leaf,chain,parent,values=make(session,(2,3),ht.float64,clones=clones)
        release(session,parent,'parent',events)
        if parent is not leaf:
            assert leaf.to_bytes()==packed(values,ht.float64)
            release(session,leaf,'leaf',events)
        return dict(public_handles_revoked=True,had_clone=bool(clones))

    def one_view(session,events,*,shape=(2,3),dtype=None,clones=1,tracked=True,
                 kind='reshape',order='parent',phase='before',repeat=False,release_view=False):
        dtype=ht.float64 if dtype is None else dtype
        leaf,chain,parent,values=make(session,shape,dtype,tracked,clones)
        count=math.prod(shape);mapping=list(range(count))
        if kind=='reshape':
            view=parent.reshape(count)
        elif kind=='as_strided':
            view=parent.as_strided((count,),(1,),0)
        elif kind=='transpose':
            assert shape==(2,3)
            view=parent.transpose(0,1);mapping=[0,3,1,4,2,5]
        elif kind=='permute':
            assert shape==(2,3)
            view=parent.permute(1,0);mapping=[0,3,1,4,2,5]
        else:
            raise AssertionError(kind)
        expected_values=packed([values[index] for index in mapping],dtype)
        view_meta=view.metadata();parent_meta=parent.metadata()
        assert view_meta.storage_id==parent_meta.storage_id
        assert view_meta.version_id==parent_meta.version_id
        assert view.to_bytes()==expected_values
        assert session.audit()
        if order=='parent':
            planned=[('parent',parent)]
        elif order=='forward':
            planned=[(f'clone-{index}',tensor) for index,tensor in enumerate(chain)]
        elif order=='reverse':
            planned=[(f'clone-{index}',chain[index]) for index in reversed(range(len(chain)))]
        elif order=='leaf-parent':
            assert chain
            planned=[('leaf',leaf),('parent',parent)]
        elif order=='parent-leaf':
            assert chain
            planned=[('parent',parent),('leaf',leaf)]
        else:
            raise AssertionError(order)
        leaf_released=False
        def drop():
            nonlocal leaf_released
            for label,tensor in planned:
                release(session,tensor,label,events)
                leaf_released=leaf_released or tensor is leaf
                assert view.to_bytes()==expected_values
        if phase=='before':
            drop()
        runs=0
        expected=[0.0]*count
        if tracked:
            seed_values=weights(count,dtype)
            seed=session.from_bytes(packed(seed_values,dtype),view_meta.shape,dtype=dtype)
            for index,parent_index in enumerate(mapping):
                expected[parent_index]=seed_values[index]
            view.backward(seed,retain_graph=repeat);runs+=1
            events.append('backward:1')
            if not leaf_released:
                expect_grad(leaf,expected,dtype)
            assert view.to_bytes()==expected_values and session.audit()
            if phase=='between':
                assert repeat
                drop()
            if repeat:
                view.backward(seed);runs+=1
                events.append('backward:2')
                if not leaf_released:
                    expect_grad(leaf,[2*value for value in expected],dtype)
                assert view.to_bytes()==expected_values and session.audit()
        if phase=='after':
            drop()
        assert view.to_bytes()==expected_values
        after=view.metadata()
        assert (after.shape,after.strides,after.storage_id,after.version_id)==(
            view_meta.shape,view_meta.strides,view_meta.storage_id,view_meta.version_id)
        if release_view:
            release(session,view,'view',events)
        return dict(shape=shape,dtype=dtype.name,clones=clones,view=kind,release_order=order,
                    release_phase=phase,backward_runs=runs,leaf_released=leaf_released,
                    view_values_preserved=True,expected_gradient_hex=packed(expected,dtype).hex() if tracked else None)

    def two_views(session,events,mode):
        leaf,chain,parent,values=make(session,(2,3),ht.float64)
        first=parent.reshape(6);second=parent.reshape(3,2)
        expected=weights(6,ht.float64)
        if mode=='view-first':
            release(session,first,'first-view',events)
        release(session,parent,'parent',events)
        assert second.to_bytes()==packed(values,ht.float64)
        if mode=='parent-then-view':
            release(session,first,'first-view',events)
        if mode in ('view-first','parent-then-view'):
            seed=session.from_bytes(packed(expected,ht.float64),(3,2),dtype=ht.float64)
            second.backward(seed);expect_grad(leaf,expected,ht.float64)
            runs=1
        elif mode=='both-backward':
            seed_a=session.from_bytes(packed(expected,ht.float64),(6,),dtype=ht.float64)
            first.backward(seed_a,retain_graph=True)
            expect_grad(leaf,expected,ht.float64)
            assert session.audit()
            seed_b=session.from_bytes(packed(expected,ht.float64),(3,2),dtype=ht.float64)
            second.backward(seed_b)
            expect_grad(leaf,[2*value for value in expected],ht.float64)
            runs=2
        elif mode=='close-only':
            assert first.to_bytes()==packed(values,ht.float64)
            runs=0
        else:
            raise AssertionError(mode)
        assert second.to_bytes()==packed(values,ht.float64) and session.audit()
        return dict(views=2,mode=mode,backward_runs=runs,values_preserved=True)

    def views_before_parent(session,events):
        leaf,chain,parent,values=make(session,(2,3),ht.float64)
        first=parent.reshape(6);second=parent.as_strided((6,),(1,),0)
        release(session,first,'first-view',events)
        release(session,second,'second-view',events)
        assert parent.to_bytes()==packed(values,ht.float64)
        release(session,parent,'parent',events)
        assert leaf.to_bytes()==packed(values,ht.float64)
        release(session,leaf,'leaf',events)
        return dict(all_public_handles_released=True)

    def mixed_children(session,events,view_first):
        leaf,chain,parent,values=make(session,(2,3),ht.float64)
        child=parent.clone();view=parent.reshape(6)
        release(session,parent,'parent',events)
        expected=weights(6,ht.float64)
        children=[view,child] if view_first else [child,view]
        for index,tensor in enumerate(children):
            assert tensor.to_bytes()==packed(values,ht.float64)
            seed=session.from_bytes(packed(expected,ht.float64),tensor.shape,dtype=ht.float64)
            tensor.backward(seed,retain_graph=index==0)
            expect_grad(leaf,[(index+1)*value for value in expected],ht.float64)
            assert session.audit()
        return dict(gradient_only_child=True,view_child=True,view_first=view_first,backward_runs=2)

    def manual_close(session,events,release_leaf):
        leaf,chain,parent,values=make(session,(2,3),ht.float64)
        view=parent.reshape(6)
        release(session,parent,'parent',events)
        if release_leaf:
            release(session,leaf,'leaf',events)
        assert view.to_bytes()==packed(values,ht.float64) and session.audit()
        session.close()
        assert session.closed
        unavailable(view)
        unavailable(leaf)
        session.close()
        return dict(explicit_close=True,repeat_close=True,live_view_at_close=True,leaf_released=release_leaf)

    case('leaf-no-view-release',lambda s,e:direct(s,e,0))
    case('clone-no-view-release',lambda s,e:direct(s,e,1))
    specs=[
        ('leaf-view-release',dict(clones=0)),
        ('leaf-release-after-backward',dict(clones=0,phase='after')),
        ('clone-reshape-release',dict()),
        ('clone-as-strided-release',dict(kind='as_strided')),
        ('clone-transpose-release',dict(kind='transpose')),
        ('clone-permute-release',dict(kind='permute')),
        ('two-clones-forward-release',dict(clones=2,order='forward')),
        ('two-clones-reverse-release',dict(clones=2,order='reverse')),
        ('three-clones-forward-release',dict(clones=3,order='forward')),
        ('three-clones-reverse-release',dict(clones=3,order='reverse')),
        ('leaf-then-clone-release',dict(order='leaf-parent')),
        ('clone-then-leaf-release',dict(order='parent-leaf')),
        ('clone-release-repeat-backward',dict(repeat=True)),
        ('clone-release-between-backwards',dict(phase='between',repeat=True)),
        ('clone-release-after-backward',dict(phase='after')),
        ('clone-and-view-release-after-backward',dict(phase='after',release_view=True)),
        ('scalar-clone-release',dict(shape=())),
        ('empty-clone-release',dict(shape=(2,0,3))),
        ('maximum-256-clone-release',dict(shape=(16,16))),
        ('f32-clone-release',dict(dtype=ht.float32)),
        ('f32-leaf-release',dict(dtype=ht.float32,clones=0)),
        ('untracked-f64-clone-release',dict(tracked=False)),
        ('untracked-f64-leaf-release',dict(tracked=False,clones=0)),
    ]
    for name,options in specs:
        case(name,lambda s,e,options=options:one_view(s,e,**options))
    for mode in ('view-first','parent-then-view','both-backward','close-only'):
        case('two-views-'+mode,lambda s,e,mode=mode:two_views(s,e,mode))
    case('release-all-views-before-parent',views_before_parent)
    case('mixed-children-view-backward-first',lambda s,e:mixed_children(s,e,True))
    case('mixed-children-clone-backward-first',lambda s,e:mixed_children(s,e,False))
    case('close-with-private-clone-live-view',lambda s,e:manual_close(s,e,False))
    case('close-with-private-leaf-clone-live-view',lambda s,e:manual_close(s,e,True))
    report=dict(schema='heptatorch.f64.clone-view-release.numeric.v1',
        status='PASS' if all(row['status']=='PASS' for row in rows) else 'FAIL',
        passed=sum(row['status']=='PASS' for row in rows),total=len(rows),cases=rows,
        native_before=native,native_after=pin(binary),sources_before=sources,
        sources_after={name:pin(Path(name)) for name in sources},torch_executed=False,
        numeric_interoperability_qualified=False,original35_qualified=False,
        source33_qualified=False,full_pytorch_rewrite_complete=False)
    assert report['native_before']==report['native_after']
    assert report['sources_before']==report['sources_after']
    (args.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','total')},sort_keys=True))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
