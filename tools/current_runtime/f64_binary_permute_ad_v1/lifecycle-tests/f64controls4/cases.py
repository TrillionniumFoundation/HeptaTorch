"""Fresh source for the same four retained F64/Saved assertions; no old identity claim."""
import dataclasses
import struct


def register(case, ht, pack):
    values = [1, 2, 3, 4, 5, 6]

    def raw(numbers):
        return pack(ht.float64, numbers)

    def tensor(session, numbers, shape, requires=False):
        return session.from_bytes(raw(numbers), shape, dtype=ht.float64,
                                  requires_grad=requires)

    def gradient(value):
        grad = value.grad
        return None if grad is None else grad.to_bytes()

    def same_gradient(value, expected):
        got = gradient(value)
        wanted = None if expected is None else raw(expected)
        assert got == wanted, (None if got is None else got.hex(), expected)

    def snapshot(tensors):
        rows = []
        for value in tensors:
            metadata = value.metadata()
            item = dataclasses.asdict(metadata)
            item['dtype'] = metadata.dtype.name
            grad = gradient(value)
            rows.append(dict(metadata=item, value_hex=value.to_bytes().hex(),
                             gradient_hex=None if grad is None else grad.hex()))
        return rows

    for kind in ('leaf', 'square'):
        def retained(session, kind=kind):
            leaf = tensor(session, values, (2, 3), True)
            incoming = leaf if kind == 'leaf' else leaf * leaf
            total = incoming.sum()
            total.retain_grad()
            assert total.retains_grad
            assert total.dtype is ht.float64 and total.shape == ()
            assert total.to_bytes() == raw([sum(values) if kind == 'leaf'
                                           else sum(n * n for n in values)])
            seed = tensor(session, [2], ())
            same_gradient(leaf, None)
            same_gradient(total, None)
            expected = [2] * 6 if kind == 'leaf' else [4 * n for n in values]
            states = []
            for multiplier, retain in ((1, True), (2, False)):
                total.backward(seed, retain_graph=retain)
                same_gradient(leaf, [multiplier * n for n in expected])
                same_gradient(total, [2 * multiplier])
                states.append(snapshot([leaf, total, seed]))
            return dict(kind=kind, weighted_seed=2, leaf_gradient_first=expected,
                        sum_gradient_first=[2], repeated_accumulation=True,
                        public_states_after_each_backward=states)
        case('f64-retained-' + kind + '-sum', retained)

    for timing in ('before-first', 'after-retained'):
        def saved(session, timing=timing):
            leaf = tensor(session, values, (2, 3), True)
            square = leaf * leaf
            total = square.sum()
            total.retain_grad()
            assert total.retains_grad
            seed = tensor(session, [2], ())
            same_gradient(leaf, None)
            same_gradient(total, None)
            existing = timing == 'after-retained'
            if existing:
                total.backward(seed, retain_graph=True)
                same_gradient(leaf, [4 * n for n in values])
                same_gradient(total, [2])
            version = leaf.metadata().version
            word = struct.unpack('<Q', struct.pack('<d', 1.25))[0]
            response = session.native.command(201, 1, 1, session._handle(leaf), word, 1)
            assert response.payload == b''
            assert leaf.metadata().version == version + 1
            assert leaf.to_bytes() == raw([1.25] * 6)
            same_gradient(leaf, [4 * n for n in values] if existing else None)
            same_gradient(total, [2] if existing else None)
            before = snapshot([leaf, square, total, seed])
            try:
                total.backward(seed)
            except ht.NativeError as error:
                assert error.status == 6, error.status
                status = error.status
            else:
                raise AssertionError('native accepted stale Saved input')
            after = snapshot([leaf, square, total, seed])
            assert after == before
            same_gradient(leaf, [4 * n for n in values] if existing else None)
            same_gradient(total, [2] if existing else None)
            assert session.audit()
            return dict(timing=timing, version_increment=1, refusal_status=status,
                        existing_gradients=existing, full_public_before=before,
                        full_public_after=after, leaf_and_sum_gradients_unchanged=True)
        case('f64-saved-input-mutation-' + timing, saved)
