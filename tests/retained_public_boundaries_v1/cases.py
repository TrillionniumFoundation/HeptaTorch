"""Fixed public-error cases, declared before either old or unified image execution."""
UINT64_MAX = (1 << 64) - 1
PROTOCOL_IDS = (
    'retain-all-rank05-transpose-v0',
    'retain-all-rank05-transpose-v1',
    'retain-all-rank64-positive-overlap-v0',
    'retain-all-rank64-positive-overlap-v1',
)


def population(recipes, controls, need):
    by_id = {row['id']: row for row in recipes}
    need(len(recipes) == len(by_id) == 1908 and all(key in by_id for key in PROTOCOL_IDS),
         'all original retained1908 recipes and the preselected four boundary fixtures')
    return controls.population(recipes) + [dict(id='protocol-' + key, profile='public-protocol-boundaries',
        recipe=by_id[key]) for key in PROTOCOL_IDS]


def refusals(opcode, target, seed, stale):
    def q(action, first=target, second=0, third=0):
        return (opcode, 1, action, first, second, third, 0, 0)
    rows = [
        ('version-zero', (opcode, 0, 5, target, 0, 0, 0, 0), 7),
        ('version-two', (opcode, 2, 5, target, 0, 0, 0, 0), 7),
        ('action-zero', q(0), 7),
        ('action-ten', q(10), 7),
        ('action-all-ones', q(UINT64_MAX), 7),
        ('reserved-word-six', (opcode, 1, 5, target, 0, 0, 1, 0), 7),
        ('reserved-word-seven', (opcode, 1, 5, target, 0, 0, 0, 1), 7),
        ('unary-extra-four', q(5, target, 1, 0), 7),
        ('unary-extra-five', q(5, target, 0, 1), 7),
        ('backward-retain-two', q(2, target, seed, 2), 7),
        ('header-before-invalid-handle', (opcode, 2, 5, UINT64_MAX, 0, 0, 0, 0), 7),
        ('geometry-outside-wire-payload', q(1, target, 1, 8), 7),
    ]
    for value, label in ((0, 'zero'), (UINT64_MAX, 'all-ones')):
        rows.extend((label + '-handle-action-' + str(action), q(action, value), 1)
                    for action in range(3, 10))
        rows.append((label + '-backward-target', q(2, value, seed, 1), 1))
        rows.append((label + '-backward-seed', q(2, target, value, 1), 1))
    rows.extend(('stale-after-new-allocation-action-' + str(action), q(action, stale), 1)
                for action in range(3, 10))
    assert len(rows) == 37 and len({row[0] for row in rows}) == 37
    return rows
