def audit_memory(memory, handles, physical):
    identity = arena.inspect(memory, reclaimed=not handles)
    tables = arena.live_tables(memory)
    arena_storage = {row['storage_token'] for row in identity['descriptor_pages']}
    arena_holds = {row['hold_token'] for row in identity['descriptor_pages']}
    data = {row['storage'] for row in physical.values()}
    versions = {row['version_handle'] for row in physical.values()}
    holds = {row['geometry_hold'] for row in physical.values() if row['geometry_hold']}
    geometry_storage = {memory.row(6, token)[2] for token in holds}
    need(len(physical) == len(handles) and {x['token'] for x in physical.values()} == set(handles.values()),
         'every live role has exactly its actual Tensor')
    need(len({x['node'] for x in physical.values()}) == len(handles) and len(holds) == len(handles),
         'every actual live rank-five descriptor has its own private geometry')
    need(not (data & geometry_storage) and not ((data | geometry_storage) & arena_storage),
         'data, private geometry and descriptor arena Storage have disjoint roles')
    expected = {'1': set(handles.values()), '2': data | geometry_storage | arena_storage,
                '3': versions, '4': set(), '5': set(), '6': holds | arena_holds, '7': set(), '8': set()}
    for kind, tokens in expected.items():
        need(set(tables[kind]) == tokens, ('complete live eight-table identity', kind))
    need(memory.geometry_holds() == {row['geometry_hold']: row['node'] for row in physical.values()},
         'all and only the surviving rank-five geometry holds')
    for role, row in physical.items():
        same_data = sum(other['storage'] == row['storage'] for other in physical.values())
        same_version = sum(other['version_handle'] == row['version_handle'] for other in physical.values())
        storage, _ = memory.storage(row['storage'])
        version = memory.row(3, row['version_handle'])
        need(storage[5:8] == (same_data, 1, 0) and version[3] == same_version,
             (role, 'exact shared Storage and Version references'))
    return dict(descriptor_arena=identity,
        complete_live_tables={kind: {str(token): list(value) for token, value in rows.items()}
                              for kind, rows in tables.items()})
