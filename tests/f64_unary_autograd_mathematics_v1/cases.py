"""Reconstruct each complete frozen graph's observable mathematical trajectory."""
from fractions import Fraction
import numeric as n


def need(value, message):
    if not value:
        raise ValueError(message)


def words(item, count):
    values = item['numerical']['rows']
    need(item['numerical']['elements'] == len(values) == count, 'whole tensor word population')
    actual, reference = [], []
    for index, value in enumerate(values):
        need(value['index'] == index, 'ordered complete logical element index')
        for key, output in (('actual_word', actual), ('expected_word', reference)):
            text = value[key]
            need(isinstance(text, str) and len(text) == 16 and text == text.lower(), 'canonical binary64 word')
            word = int(text, 16)
            need(0 <= word <= n.MASK and f'{word:016x}' == text, 'entire binary64 word')
            output.append(word)
    return actual, reference


def exact_row(actual, expected):
    both_nan = n.classification(actual) == n.classification(expected) == 'nan'
    return dict(actual_word=f'{actual:016x}', exact_model_word=f'{expected:016x}',
        accepted=n.equivalent(actual, expected), bitwise_equal=actual == expected,
        NaN_classification_only=both_nan, NaN_sign_different=bool(both_nan and (actual ^ expected) & n.SIGN),
        NaN_payload_different=bool(both_nan and (actual ^ expected) & ((1 << 51) - 1)),
        NaN_quiet_bit_different=bool(both_nan and (actual ^ expected) & (1 << 51)),
        ulp_distance=n.finite_ulp(actual, expected))


def tanh_decomposition(gn, gr, yn, yr, pn, pr, vn, vr, an, ar, first):
    nr = vn if first else n.add(pn, vn)
    rr = vr if first else n.add(pr, vr)
    values = (gn, gr, yn, yr, pn, pr, vn, vr, nr, rr, an, ar)
    if any(n.classification(word) not in ('finite', 'zero') for word in values):
        return dict(finite_decomposition=False, reason='nonfinite explicitly outside rational decomposition')
    g, h, y, z, p, q, v, w, r, s, a, b = map(n.rational, values)
    native_ideal = g * (1 - y * y)
    reference_ideal = h * (1 - z * z)
    terms = dict(previous_observed_accumulation=p-q,
        modeled_incoming_gradient_propagation=(g-h)*(1-z*z),
        own_forward_propagation=g*(z-y)*(z+y),
        native_VJP_rounding=v-native_ideal,
        reference_VJP_rounding=-(w-reference_ideal),
        native_accumulation_rounding=r-(p+v),
        reference_accumulation_rounding=-(s-(q+w)),
        native_observation_minus_model=a-r,
        reference_observation_minus_model=-(b-s))
    if first:
        need(p == q == 0, 'first assignment has no previous gradient')
    need(sum(terms.values(), Fraction(0)) == a-b, 'whole exact conditioned-error identity')
    bound = abs(g) * abs(y-z) * abs(y+z)
    need(bound == abs(terms['own_forward_propagation']), 'exact own-forward propagation magnitude')
    return dict(finite_decomposition=True, observed_difference=n.fraction_json(a-b),
        terms={key:n.fraction_json(value) for key,value in terms.items()},
        own_forward_absolute_propagation=n.fraction_json(bound),
        inputs_are_reconstructed_formula_values_not_instrumented_internal_registers=True,
        acceptance_tolerance_changed=False)


def evaluate(saved, spec):
    result = saved['result']
    count, depth = len(spec['logical_words']), len(spec['operations'])
    need(result['operations'] == spec['operations'] and result['shape'] == spec['shape'], 'entire literal graph')
    need(result['backward_calls'] == 3 and result['forward_calls'] == depth,
         'whole forward and repeated backward graph population')
    need(result['complete_lifecycle_and_generator'] and result['complete_old_nonleaf_gradients_preserved'],
         'original entire physical lifecycle prerequisites')
    comparisons = iter(result['comparisons'])
    observation_count = 0
    def take(phase, node, step=None):
        nonlocal observation_count
        value = next(comparisons)
        need(value['phase'] == phase and value['node_index'] == node and value['step'] == step
             and value['operation'] == (spec['operations'][node-1] if node else None),
             'all and only ordered complete tensor observations')
        observation_count += 1
        return words(value, count)

    native_values = [spec['logical_words']]
    reference_values = [spec['logical_words']]
    forward_rows, gradient_rows, held_rows, conditioned = [], [], [], []
    failed_forward = failed_backward = failed_held = 0
    reference_model_differences = 0
    for node, operation in enumerate(spec['operations'], 1):
        actual, reference = take('forward', node)
        checks = [dict(index=i, **n.forward_check(operation, source, word))
                  for i, (source, word) in enumerate(zip(native_values[-1], actual))]
        failed_forward += sum(not value['accepted'] for value in checks)
        forward_rows.append(dict(node_index=node, operation=operation, elements=count, checks=checks,
            recorded_actual_Torch_words=[f'{word:016x}' for word in reference]))
        native_values.append(actual)
        reference_values.append(reference)

    expected_history, reference_history = [], []
    observed_history, actual_reference_history = [], []
    for step, seeds in enumerate(spec['gradient_seeds']):
        need(len(seeds) == count and len(spec['gradient_seeds']) == 3, 'complete frozen seed population')
        transient = [None] * (depth+1)
        reference_transient = [None] * (depth+1)
        transient[-1] = list(seeds)
        reference_transient[-1] = list(seeds)
        for node in range(depth, 0, -1):
            op = spec['operations'][node-1]
            transient[node-1] = [n.vjp(op,g,x,y) for g,x,y in
                                zip(transient[node],native_values[node-1],native_values[node])]
            reference_transient[node-1] = [n.vjp(op,g,x,y) for g,x,y in
                                zip(reference_transient[node],reference_values[node-1],reference_values[node])]
        expected = [[n.add(old, incoming) for old,incoming in zip(expected_history[-1][node], values)]
                    if step else list(values) for node, values in enumerate(transient)]
        reference_model = [[n.add(old, incoming) for old,incoming in zip(reference_history[-1][node], values)]
                    if step else list(values) for node, values in enumerate(reference_transient)]
        actual_step, reference_step = [], []
        for node in range(depth+1):
            actual, reference = take('gradient', node, step)
            checks = [dict(index=i, **exact_row(a,e)) for i,(a,e) in enumerate(zip(actual,expected[node]))]
            failed_backward += sum(not value['accepted'] for value in checks)
            ref_checks = [dict(index=i, **exact_row(a,e)) for i,(a,e) in enumerate(zip(reference,reference_model[node]))]
            reference_model_differences += sum(not value['accepted'] for value in ref_checks)
            gradient_rows.append(dict(step=step, node_index=node, checks=checks,
                actual_Torch_model_diagnostic=ref_checks))
            actual_step.append(actual)
            reference_step.append(reference)
        for node, operation in enumerate(spec['operations'],1):
            if operation != 15:
                continue
            for index in range(count):
                previous_native = observed_history[-1][node-1][index] if step else 0
                previous_reference = actual_reference_history[-1][node-1][index] if step else 0
                condition = tanh_decomposition(transient[node][index],reference_transient[node][index],
                    native_values[node][index],reference_values[node][index],previous_native,previous_reference,
                    transient[node-1][index],reference_transient[node-1][index],
                    actual_step[node-1][index],reference_step[node-1][index],step==0)
                conditioned.append(dict(step=step, node_index=node, index=index, **condition))
        expected_history.append(expected)
        reference_history.append(reference_model)
        observed_history.append(actual_step)
        actual_reference_history.append(reference_step)
    need(len(expected_history) == 3, 'all repeated backward steps modeled')
    held = [(0, expected_history[-1][0])]
    held += [(node, expected_history[step][node]) for step in range(3) for node in range(1,depth+1)]
    need(len(held) == result['held_gradient_objects'] == 1+3*depth, 'whole distinct held gradient population')
    for phase in ('held-after-clear','held-after-drop'):
        for ordinal,(node,expected) in enumerate(held):
            actual,reference = take(phase,node)
            checks = [dict(index=i, **exact_row(a,e)) for i,(a,e) in enumerate(zip(actual,expected))]
            failed_held += sum(not value['accepted'] for value in checks)
            held_rows.append(dict(phase=phase,ordinal=ordinal,node_index=node,checks=checks))
    need(next(comparisons,None) is None, 'no unconsumed original mathematical observation')
    summary = dict(forward_calls=depth,backward_calls=3,forward_elements=count*depth,
        gradient_elements=count*3*(depth+1),held_elements=count*2*(1+3*depth),
        forward_failures=failed_forward,gradient_failures=failed_backward,held_failures=failed_held,
        tensor_observations=observation_count,actual_Torch_model_differences=reference_model_differences,
        conditioned_finite_rows=sum(item['finite_decomposition'] for item in conditioned),
        conditioned_nonfinite_rows=sum(not item['finite_decomposition'] for item in conditioned))
    return dict(index=saved['index'],status='PASS_FIXED_SAMPLE_MATHEMATICAL_PROFILE'
        if not (failed_forward or failed_backward or failed_held) else 'FAIL_FIXED_SAMPLE_MATHEMATICAL_PROFILE',
        original_strict_parity_status=saved['status'],original_strict_parity_reclassified=False,
        summary=summary,forwards=forward_rows,gradients=gradient_rows,held=held_rows,
        conditioned_tanh=conditioned)
