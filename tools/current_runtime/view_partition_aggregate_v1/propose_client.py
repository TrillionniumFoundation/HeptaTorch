#!/usr/bin/env python3
"""Prepare feature-gated canonical F32 view/group routing without editing shared bindings."""
import argparse
import ast
import difflib
import hashlib
import json
from pathlib import Path


def once(source,before,after):
    assert source.count(before)==1,before
    result=source.replace(before,after)
    assert result.replace(after,before)==source
    return result


def tensor_proposal(source):
    for method,action,arguments in (('select',1,'axis, index, 0, 0'),('narrow',2,'axis, start, length, 0')):
        begin=source.index('    def '+method+'(');end=source.index('\n    def ',begin+1)
        original=source[begin:end]
        anchor='            if (meta.dtype is float64 and meta.requires_grad and len(meta.shape) <= 4\n'
        addition='''            if (meta.dtype is float32 and not self._rankn
                    and self._session.runtime_capabilities().get("f32_selection_views") is True):
                return self._session._wrap(self._session.native.command(
                    61131, 1, ACTION, self._session._handle(self), ARGUMENTS))
'''.replace('ACTION',str(action)).replace('ARGUMENTS',arguments)
        updated=once(original,anchor,addition+anchor)
        source=once(source,original,updated)
    anchor='            if meta.dtype is float32 and meta.requires_grad and not self._rankn and len(shape) <= 4:\n'
    return once(source,anchor,'''            if (meta.dtype is float32 and not self._rankn and len(shape) <= 4
                    and self._session.runtime_capabilities().get("f32_expand_views") is True):
                return self._session._wrap(self._session.native.command(
                    61132, 1, 1, handle, Payload(data), len(shape)))
'''+anchor)


def partition_proposal(source):
    source=once(source,'from ._tensor import Tensor, _axis, _integer, int64, float64\n',
                'from ._tensor import Tensor, _axis, _integer, int64, float32, float64\n')
    anchor='        if (is_grad_enabled() and operation in ("split", "chunk") and meta.dtype is float64\n'
    return once(source,anchor,'''        if (is_grad_enabled() and operation in ("split", "chunk") and meta.dtype is float32
                and meta.requires_grad and not input._rankn
                and input._session.runtime_capabilities().get("f32_partition_groups") is True):
            group = input._session._wrap(input._session.native.command(
                61131, 1, 3, input._session._handle(input), axis, 0, 0, 0))
            source = group
        elif (is_grad_enabled() and operation in ("split", "chunk") and meta.dtype is float64
''')


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--input-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    rows={}
    for name,propose in (('_tensor.py',tensor_proposal),('_functional_partition.py',partition_proposal)):
        path=args.input_root/name;original=path.read_bytes();candidate=propose(original.decode()).encode()
        ast.parse(candidate,filename=name)
        (args.output/name).write_bytes(candidate)
        relative='bindings/python/heptatorch/'+name
        patch=''.join(difflib.unified_diff(original.decode().splitlines(True),candidate.decode().splitlines(True),
                                         fromfile='a/'+relative,tofile='b/'+relative))
        (args.output/(name+'.patch')).write_text(patch)
        assert path.read_bytes()==original
        rows[name]={'before_sha256':hashlib.sha256(original).hexdigest(),
                    'after_sha256':hashlib.sha256(candidate).hexdigest()}
    (args.output/'proposal.json').write_text(json.dumps({'files':rows,'shared_client_changed':False,
        'canonical_mode_aware_native_required':True,'canonical_integration_executed':False},indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
