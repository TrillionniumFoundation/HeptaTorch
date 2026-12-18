#!/usr/bin/env python3
"""Declare a small deterministic RMSprop arithmetic matrix before execution."""
import itertools
import json
from pathlib import Path

cases = []
base = dict(lr=0.03125, alpha=0.9, eps=0.0078125, weight_decay=0.0,
            momentum=0.0, centered=False, maximize=False)
initial = [1.0, -2.0, 0.125, 0.75]
gradients = [None, [0.25, -0.5, 0.0, 2.0], [-1.0, 0.75, 0.125, -0.25],
             None, [0.0, 0.0, 0.0, 0.0], [0.5, 0.25, -0.75, -0.5]]
for centered, momentum, decay, maximize in itertools.product((False, True), repeat=4):
    options = dict(base, centered=centered, momentum=0.75 if momentum else 0.0,
                   weight_decay=0.125 if decay else 0.0, maximize=maximize)
    cases.append(dict(name=f'options_c{int(centered)}_m{int(momentum)}_w{int(decay)}_x{int(maximize)}',
                      initial=initial, gradients=gradients, options=options, step_f64=False))

def add(name, values, grads, **options):
    step_f64 = options.pop('step_f64', False)
    cases.append(dict(name=name, initial=values, gradients=grads,
                      options=dict(base, **options), step_f64=step_f64))

add('default_alpha99', [0.1, -0.7, 1.3], [[0.2, -0.3, 1.1], None, [-0.8, 0.17, 0.4]],
    lr=0.01, alpha=0.99, eps=1e-8)
g17 = [-0.0 if i in (0,16) else (i % 5 - 2) * 0.25 for i in range(17)]
add('alpha_zero_centered_vector_tail', [0.5] * 17, [g17, None, [-x for x in g17]],
    alpha=0.0, centered=True, eps=0.125)
add('alpha_half_centered_vector_tail', [0.5] * 17, [g17, [0.25] * 17],
    alpha=0.5, centered=True, momentum=0.5)
add('alpha_one_centered', initial, gradients[:3], alpha=1.0, centered=True, eps=0.125)
add('epsilon_after_sqrt', [1.0], [[4.0]], alpha=0.75, lr=0.25, eps=0.5)
add('zero_lr_still_updates_states', initial, gradients[:3], lr=0.0, centered=True,
    momentum=0.75, weight_decay=0.125, maximize=True)
add('positive_momentum_underflows_f32', [0.7], [[0.3], [0.1], None], momentum=1e-50)
add('nonzero_decay_underflows_f32', [0.7, -0.7], [[-0.0, 0.0], [0.1, -0.1]], weight_decay=1e-50)
add('f64_scalar_step_with_f32_tensors', initial, gradients[:4], step_f64=True,
    centered=True, momentum=0.75)
add('empty_tensor_has_gradient', [], [None, [], None, []])

if __name__ == '__main__':
    target = Path(__file__).with_name('cases.json')
    target.write_text(json.dumps(dict(schema='heptatorch.rmsprop-math.cases.v1',
        device='cpu', dtype='float32', foreach=False, capturable=False,
        differentiable=False, cpu_capability='AVX2', lerp_vector_width=16,
        comparison_policy='exact_finite_bits_including_signed_zero',
        cases=cases), sort_keys=True, indent=2, allow_nan=False) + '\n')
    print(len(cases), 'cases')
