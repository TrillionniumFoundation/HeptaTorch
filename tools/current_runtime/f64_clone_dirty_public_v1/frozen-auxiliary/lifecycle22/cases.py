"""Independent finite derivative oracles and actual native scan lifecycle cases."""
import dataclasses
import math
import struct


def lanes(shape, axis):
    count = math.prod(shape)
    if not shape:
        return [[0]]
    if not count:
        return []
    inner, extent = math.prod(shape[axis + 1:]), shape[axis]
    return [[(n // inner) * extent * inner + n % inner + j * inner
             for j in range(extent)] for n in range(count // extent)]


def forward(values, shape, axis, kind):
    result = [0] * len(values)
    for lane in lanes(shape, axis):
        for at, index in enumerate(lane):
            prefix = [values[i] for i in lane[:at + 1]]
            result[index] = sum(prefix) if kind == 'cumsum' else math.prod(prefix)
    return result


def vjp(values, seed, shape, axis, kind):
    result = [0] * len(values)
    for lane in lanes(shape, axis):
        for at, index in enumerate(lane):
            result[index] = sum(seed[lane[j]] for j in range(at, len(lane))) \
                if kind == 'cumsum' else sum(
                    seed[lane[j]] * math.prod(values[lane[k]]
                                             for k in range(j + 1) if k != at)
                    for j in range(at, len(lane)))
    return result


def register(case, ht, pack):
    def raw(values):
        return pack(ht.float32, values)

    def tensor(session, values, shape, requires=False):
        return session.from_bytes(raw(values), shape, requires_grad=requires)

    def gradient(value):
        result = value.grad
        return None if result is None else result.to_bytes()

    def same_grad(value, expected):
        actual = gradient(value)
        assert actual == raw(expected), (actual.hex() if actual is not None else None, expected)

    def refusal(status, operation):
        try:
            operation()
        except ht.NativeError as error:
            assert error.status == status, (error.status, status)
            return dict(error_status=error.status)
        raise AssertionError('native accepted an operation expected to be refused')

    def snapshot(values):
        result = []
        for value in values:
            grad = gradient(value)
            result.append(dict(metadata=dataclasses.asdict(value.metadata()),
                               value_hex=value.to_bytes().hex(),
                               gradient_hex=None if grad is None else grad.hex()))
        return result

    datasets = [('cumsum', 'ordinary', [1, 2, 3, 4, 5, 6]),
                ('cumprod', 'ordinary', [1, 2, 3, 4, 5, 6]),
                ('cumprod', 'zeros', [2, 0, 3, 4, 0, 0])]
    for kind, data_name, values in datasets:
        def retained(session, kind=kind, values=values):
            leaf = tensor(session, values, (2, 3), True)
            scan = getattr(leaf, kind)(1)
            scan.retain_grad()
            assert scan.retains_grad
            view = scan.permute(1, 0)
            incoming = [1, 3, 5, 2, 4, 6]
            seed = tensor(session, [1, 2, 3, 4, 5, 6], (3, 2))
            expected = vjp(values, incoming, (2, 3), 1, kind)
            view.backward(seed, retain_graph=True)
            same_grad(leaf, expected)
            same_grad(scan, incoming)
            view.backward(seed)
            same_grad(leaf, [2 * x for x in expected])
            same_grad(scan, [2 * x for x in incoming])
            before = snapshot([leaf, scan, view])
            if kind == 'cumprod':
                refused = refusal(10, lambda: view.backward(seed))
                assert before == snapshot([leaf, scan, view])
            else:
                view.backward(seed)
                same_grad(leaf, [3 * x for x in expected])
                same_grad(scan, [3 * x for x in incoming])
                refused = None
            return dict(expected_gradient=expected, retained_scan_gradient=incoming,
                        repeated_accumulation=True, release_reuse_refusal=refused,
                        unsaved_repeat=kind == 'cumsum')
        case('retained-' + kind + '-' + data_name, retained)

        def branches(session, kind=kind, values=values):
            leaf = tensor(session, values, (2, 3), True)
            scan = getattr(leaf, kind)(1)
            scan.retain_grad()
            joined = scan.view(6) + scan.permute(1, 0).reshape(6)
            incoming = [2, 5, 8, 6, 9, 12]
            seed = tensor(session, [1, 2, 3, 4, 5, 6], (6,))
            expected = vjp(values, incoming, (2, 3), 1, kind)
            for count, retain in ((1, True), (2, False)):
                joined.backward(seed, retain_graph=retain)
                same_grad(leaf, [count * x for x in expected])
                same_grad(scan, [count * x for x in incoming])
            return dict(expected_gradient=expected, incoming_from_both_views=incoming,
                        distinct_branches=True, retained_repeat=True)
        case('two-branches-' + kind + '-' + data_name, branches)

    for first_kind in ('cumsum', 'cumprod'):
        for second_kind in ('cumsum', 'cumprod'):
            for data_name, values in (('ordinary', [1, 2, 3, 4, 5, 6]),
                                      ('zeros', [2, 0, 3, 4, 0, 0])):
                def chain(session, first_kind=first_kind, second_kind=second_kind, values=values):
                    leaf = tensor(session, values, (2, 3), True)
                    first = getattr(leaf, first_kind)(1)
                    first.retain_grad()
                    second = getattr(first, second_kind)(0)
                    view = second.view(6)
                    intermediate = forward(values, (2, 3), 1, first_kind)
                    expected_forward = forward(intermediate, (2, 3), 0, second_kind)
                    assert view.to_bytes() == raw(expected_forward)
                    seed_values = [1, 2, 3, 4, 5, 6]
                    seed = tensor(session, seed_values, (6,))
                    incoming = vjp(intermediate, seed_values, (2, 3), 0, second_kind)
                    expected = vjp(values, incoming, (2, 3), 1, first_kind)
                    for count, retain in ((1, True), (2, False)):
                        view.backward(seed, retain_graph=retain)
                        same_grad(leaf, [count * x for x in expected])
                        same_grad(first, [count * x for x in incoming])
                    if 'cumprod' in (first_kind, second_kind):
                        before = snapshot([leaf, first, second, view])
                        refusal(10, lambda: view.backward(seed))
                        assert before == snapshot([leaf, first, second, view])
                    return dict(first=first_kind, second=second_kind, axes=[1, 0],
                                expected_forward=expected_forward, expected_gradient=expected,
                                retained_intermediate_gradient=incoming, repeated_backward=True)
                case('chain-' + first_kind + '-' + second_kind + '-' + data_name, chain)

    for target_name in ('input', 'output'):
        for timing in ('before-first', 'after-retained'):
            def mutation(session, target_name=target_name, timing=timing):
                values = [2, 0, 3, 4, 0, 0]
                leaf = tensor(session, values, (2, 3), True)
                scan = leaf.cumprod(1)
                scan.retain_grad()
                view = scan.view(6)
                seed_values = [1, 2, 3, 4, 5, 6]
                seed = tensor(session, seed_values, (6,))
                expected = vjp(values, seed_values, (2, 3), 1, 'cumprod')
                if timing == 'after-retained':
                    view.backward(seed, retain_graph=True)
                    same_grad(leaf, expected)
                    same_grad(scan, seed_values)
                target = leaf if target_name == 'input' else scan
                before_version = target.metadata().version
                # Exact existing public F32 fill command from original Saved84.
                word = struct.unpack('<Q', struct.pack('<d', 1.25))[0]
                response = session.native.command(204, 1, 2, session._handle(target), 4, word, 1, 0)
                assert not response.payload
                assert target.metadata().version == before_version + 1
                assert target.to_bytes() == raw([1.25] * 6)
                before = snapshot([leaf, scan, view, seed])
                refused = refusal(6, lambda: view.backward(seed))
                assert before == snapshot([leaf, scan, view, seed])
                assert session.audit()
                return dict(target=target_name, timing=timing, version_increment=1,
                            refusal=refused, state_unchanged_after_refusal=True)
            case('saved-mutation-' + target_name + '-' + timing, mutation)

    for kind in ('cumsum', 'cumprod'):
        def empty(session, kind=kind):
            leaf = tensor(session, [], (2, 0, 3), True)
            scan = getattr(leaf, kind)(1)
            view = scan.permute(2, 0, 1)
            assert view.shape == (3, 2, 0) and view.to_bytes() == b''
            seed = tensor(session, [], view.shape)
            for retain in (True, False):
                view.backward(seed, retain_graph=retain)
                grad = leaf.grad
                assert grad is not None and grad.shape == (2, 0, 3) and grad.to_bytes() == b''
            return dict(empty_native_seed_hold=True, shape=[2, 0, 3], repeated_backward=True)
        case('empty-native-workspace-' + kind, empty)

        def scalar(session, kind=kind):
            leaf = tensor(session, [0], (), True)
            scan = getattr(leaf, kind)(0)
            view = scan.unsqueeze(0)
            seed = tensor(session, [2], (1,))
            view.backward(seed, retain_graph=True)
            same_grad(leaf, [2])
            view.backward(seed)
            same_grad(leaf, [4])
            return dict(scalar=True, zero_value=True, weighted_gradient=2, retained_repeat=True)
        case('scalar-zero-' + kind, scalar)
