#!/usr/bin/env python3
"""Observe ordinary RMSprop mathematical trajectories through fixed Torch APIs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--cases-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    cases_raw = args.cases.read_bytes()
    if pin(cases_raw)['sha256'] != args.cases_sha256:
        raise ValueError('complete preregistered case bytes')
    spec = json.loads(cases_raw)
    if spec['comparison_policy'] != 'exact_finite_bits_including_signed_zero':
        raise ValueError('fixed finite mathematical comparison policy')
    os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
    import torch
    if str(torch.__version__) != '2.15.0+cpu' or torch.version.git_version != 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e':
        raise ValueError('fixed actual Torch build, separate from source inventory revision')
    if torch.backends.cpu.get_cpu_capability() != 'AVX2':
        raise ValueError('explicit fixed AVX2 arithmetic profile')
    torch.set_num_threads(1)

    def words(tensor):
        value = tensor.detach().contiguous()
        if not bool(torch.isfinite(value).all()):
            raise ValueError('this matrix contains finite values only')
        if value.dtype == torch.float32:
            return [int(x) & 0xffffffff for x in value.reshape(-1).view(torch.int32).tolist()]
        if value.dtype == torch.float64:
            return [int(x) & 0xffffffffffffffff for x in value.reshape(-1).view(torch.int64).tolist()]
        raise ValueError('unexpected reference dtype')

    rows = []
    for case in spec['cases']:
        torch.set_default_dtype(torch.float64 if case['step_f64'] else torch.float32)
        parameter = torch.tensor(case['initial'], dtype=torch.float32, device='cpu', requires_grad=True)
        optimizer = torch.optim.RMSprop([parameter], foreach=False, capturable=False,
                                      differentiable=False, **case['options'])
        cycles = []
        for index, gradient in enumerate(case['gradients']):
            parameter.grad = None if gradient is None else torch.tensor(gradient, dtype=torch.float32, device='cpu')
            gradient_before = None if parameter.grad is None else words(parameter.grad)
            returned = optimizer.step()
            if returned is not None:
                raise ValueError('no-closure step result')
            gradient_after = None if parameter.grad is None else words(parameter.grad)
            if gradient_after != gradient_before:
                raise ValueError('RMSprop does not change the input gradient in this profile')
            state = optimizer.state.get(parameter, {})
            cycles.append(dict(index=index, gradient_is_none=gradient is None,
                parameter=words(parameter), gradient=gradient_after,
                state={key: words(value) for key, value in state.items()},
                step_dtype=None if not state else str(state['step'].dtype)))
        rows.append(dict(name=case['name'], spec=case, cycles=cycles))
    report = dict(schema='heptatorch.rmsprop-math.fixed-reference.v1',
        status='OBSERVED_FIXED_TORCH_FINITE_MATH', cases=len(rows),
        snapshots=sum(len(row['cycles']) for row in rows),
        torch_version=str(torch.__version__), torch_git_version=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), num_threads=torch.get_num_threads(),
        actual_python=str(Path(sys.executable).resolve()), python_version=sys.version,
        actual_torch_file=str(Path(torch.__file__).resolve()),
        case_source=pin(cases_raw), reference_source=pin(Path(__file__).read_bytes()),
        production_HIA_executed=False, native_HIA_executed=False,
        rows=rows)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n')
    print(json.dumps({key: report[key] for key in ('status','cases','snapshots','torch_version','torch_git_version','cpu_capability')}), flush=True)


if __name__ == '__main__':
    main()
