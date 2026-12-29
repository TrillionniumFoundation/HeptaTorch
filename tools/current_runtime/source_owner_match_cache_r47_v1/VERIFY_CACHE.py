"""Exact parser-value and unchanged VM positive/negative cache controls."""
import importlib.util
import json
from pathlib import Path
import re
import types

from MATCH_CACHE import CACHE_ENTRIES, CALLER_FILENAME, ExactOwnerFullmatch, pin


def verify(derived_raw):
    vm = types.ModuleType('_exact_vm_cache_controls')
    exec(compile(derived_raw, CALLER_FILENAME, 'exec'), vm.__dict__)
    raw = bytearray(200000)
    raw[8:16] = (1).to_bytes(8, 'little')
    raw[139280:139288] = (1).to_bytes(8, 'little')
    pair = 'fn pair() -> (u64,u64) effects() entry(b)\nblock b()\n  a:u64 = const() {"value":2}\n  c:u64 = const() {"value":3}\n  ret(a,c)\nend\n'
    def probe(body):
        return 'fn probe() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n'+body+'\nend\n'
    base = '  v:u64 = const() {"value":17}\n  ret(v)'
    cases = [
        ('constant17', probe(base)), ('constant18', probe(base.replace(':17', ':18'))),
        ('invalid_assignment', probe(base.replace('v:u64 = ', 'v:u64 == '))),
        ('invalid_ret', probe(base.replace('ret(v)', 'ret(v) garbage'))),
        ('invalid_json', probe(base.replace('{"value":17}', '{"value":}'))),
        ('invalid_unsigned_value', probe(base.replace(':17', ':-1'))),
        ('invalid_scalar_type', probe(base.replace('v:u64', 'v:bool'))),
        ('jump', probe('  jump next()\nblock next()\n'+base)),
        ('invalid_jump', probe('  jump next(\nblock next()\n'+base)),
        ('branch_true', probe('  c:bool = const() {"value":true}\n  branch c yes() no()\nblock yes()\n'+base+'\nblock no()\n  v:u64 = const() {"value":18}\n  ret(v)')),
        ('branch_false', probe('  c:bool = const() {"value":false}\n  branch c yes() no()\nblock yes()\n'+base+'\nblock no()\n  v:u64 = const() {"value":18}\n  ret(v)')),
        ('invalid_branch', probe('  c:bool = const() {"value":true}\n  branch c yes( no()\nblock yes()\n'+base)),
        ('multi_result', probe('  a:u64,b:u64 = call() {"function":"pair"}\n  v:u64 = int.add.wrap(a,b)\n  ret(v)')),
        ('invalid_multi_type', probe('  a:bool,b:u64 = call() {"function":"pair"}\n  ret(b)')),
        ('missing_function', probe('  v:u64 = call() {"function":"absent"}\n  ret(v)')),
        ('invalid_instruction_effect', probe('  v:u64 = syscall.foo()\n  ret(v)')),
    ]
    write_header = 'fn probe(s:mutbuf) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf)\n'
    write_prefix = '  at:usize = const() {"value":0}\n  value:u8 = const() {"value":99}\n'
    write_tail = '  result:u64 = const() {"value":0}\n  ret(result)\nend\n'
    cases.extend([
        ('byte_store', write_header+write_prefix+'  _ = buffer.store(s,at,value)\n'+write_tail),
        ('byte_fill', write_header+write_prefix+'  count:usize = const() {"value":1}\n  _ = buffer.fill_range(s,at,count,value)\n'+write_tail),
        ('invalid_byte_store', write_header+write_prefix+'  _ = buffer.stor(s,at,value)\n'+write_tail),
        ('oversized_line_delegated', probe('  v:u64 = const() '+json.dumps({'value': 17, 'padding': 'x'*2200})+'\n  ret(v)')),
    ])
    def run(body):
        state = vm.VM({'probe': body, 'pair': pair}, raw)
        try:
            result = {'return': state.call('probe', [1] if body.startswith('fn probe(s:') else [])}
        except Exception as error:
            result = {'error_type': type(error).__name__, 'error_message': str(error)}
        result.update(memory=pin(state.memory), steps=state.steps, reads=state.reads, calls=state.calls)
        return result
    original = re.fullmatch
    baseline = [(name, run(body)) for name, body in cases]
    cache = ExactOwnerFullmatch(derived_raw)
    attribute_texts = ['{"value":17}', '{"function":"f","mode":"wrap"}',
                       '{"value":true}', '{"value":null}', '{"value":1,"value":2}',
                       '{"value":[1,2]}', '[1,{"a":2}]', 'null', '17',
                       '{"value":}', '{"padding":"'+'x'*2200+'"}']
    def decode_outcome(fn, text):
        try:
            return {'value': fn(text)}
        except Exception as error:
            return {'error': type(error).__name__, 'message': str(error)}
    for text in attribute_texts:
        for _ in range(2):
            assert decode_outcome(cache.json_proxy.loads, text) == decode_outcome(json.loads, text)
    mutable = cache.json_proxy.loads('{"value":17}')
    mutable['value'] = 99
    assert cache.json_proxy.loads('{"value":17}') == {'value': 17}
    nested = cache.json_proxy.loads('{"value":[1]}')
    nested['value'].append(2)
    assert cache.json_proxy.loads('{"value":[1]}') == {'value': [1]}
    assert cache.json_proxy.loads('{"value":17}', parse_int=str) == {'value': '17'}
    assert cache.json_proxy.loads('{"x":1,"x":2}', object_pairs_hook=list) == [('x', 1), ('x', 2)]
    assert cache.json_proxy.loads(bytearray(b'{"value":17}')) == {'value': 17}
    cache.attribute_cache.cache_clear()
    corpus = sorted({line.strip() for _, body in cases for line in body.splitlines()})
    def snapshot(match):
        if match is None:
            return None
        return {'groups': match.groups(), 'group0': match[0], 'span': match.span(),
                'regs': match.regs, 'lastindex': match.lastindex, 'lastgroup': match.lastgroup,
                'string_value': match.string, 'pattern': match.re.pattern, 'flags': match.re.flags}
    comparisons = 0
    for pattern in cache.patterns:
        for line in corpus:
            expected = snapshot(original(pattern, line, 0))
            for text in (line, (' '+line)[1:]):
                assert snapshot(cache.cached(pattern, text, 0)) == expected
                comparisons += 1
    cache.cached.cache_clear()
    with cache:
        first = [(name, run(body)) for name, body in cases]
        second = [(name, run(body)) for name, body in cases]
        assert first == second == baseline
        # Outside the exact caller, even a literal allowed pattern is delegated.
        pattern = next(iter(cache.patterns))
        before = cache.cached.cache_info()
        assert snapshot(re.fullmatch(pattern, 'bad', 0)) == snapshot(original(pattern, 'bad', 0))
        assert cache.cached.cache_info() == before
        assert re.fullmatch(re.compile('a'), 'a') is not None
        assert re.fullmatch(b'a', bytearray(b'a')) is not None
        assert re.fullmatch('a', 'A', re.I) is not None
    assert re.fullmatch is original
    assert cache.final_info['hits'] > 0 and cache.final_info['misses'] > 0
    assert cache.cached.cache_info().currsize == 0
    assert cache.attribute_cache.cache_info().currsize == 0
    assert cache.final_attribute_info['hits'] > 0
    assert sum('error_type' in x for _, x in baseline) >= 9
    assert dict(baseline)['constant17']['return'] == 17
    assert dict(baseline)['constant18']['return'] == 18
    assert dict(baseline)['byte_store']['memory'] != dict(baseline)['constant17']['memory']
    # Same filename and function name do not authorize a different VM.call body.
    changed = types.ModuleType('_unauthorized_vm_cache_control')
    edited = derived_raw.replace(b'self.steps+=1;', b'self.steps+=2;', 1)
    assert edited != derived_raw
    exec(compile(edited, CALLER_FILENAME, 'exec'), changed.__dict__)
    guarded = ExactOwnerFullmatch(derived_raw)
    with guarded:
        altered = changed.VM({'probe': probe(base)}, raw)
        assert altered.call('probe', []) == 17 and altered.steps == 2
        assert guarded.cached.cache_info().hits == guarded.cached.cache_info().misses == 0
        assert guarded.rejected_caller_calls > 0
    bounded = ExactOwnerFullmatch(derived_raw)
    pattern = next(iter(bounded.patterns))
    for index in range(CACHE_ENTRIES+5):
        bounded.cached(pattern, 'not an instruction '+str(index), 0)
    assert bounded.cached.cache_info().currsize == CACHE_ENTRIES
    bounded.cached.cache_clear()
    # Exceptions also restore the original process binding and clear retention.
    interrupted = ExactOwnerFullmatch(derived_raw)
    try:
        with interrupted:
            raise RuntimeError('intentional restoration control')
    except RuntimeError as error:
        assert str(error) == 'intentional restoration control'
    assert re.fullmatch is original and interrupted.cached.cache_info().currsize == 0
    return {'status': 'PASS_EXACT_VALUE_AND_ORIGINAL_VM_CACHE_CONTROLS_ONLY',
            'full_parser_value_comparisons': comparisons,
            'complete_vm_pairs': len(cases), 'repeated_cached_runs': 2,
            'negative_pairs': sum('error_type' in x for _, x in baseline),
            'records': [{'name': name, 'complete_outcome': result} for name, result in baseline],
            'cache': cache.info(), 'outside_caller_delegation_verified': True,
            'unsupported_types_and_flags_delegated': True,
            'JSON_default_and_negative_texts': len(attribute_texts),
            'JSON_fresh_mapping_and_nested_mutation_isolation': True,
            'JSON_bytes_and_decoder_keywords_delegated': True,
            'same_filename_changed_caller_delegated': True, 'cache_entry_bound_exercised': CACHE_ENTRIES,
            'exception_restoration_and_release_verified': True, 'full_SOURCE_admission': None}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(Path(__file__).with_name('DERIVED_VM.py').read_bytes())
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps({k: result[k] for k in ('status', 'full_parser_value_comparisons', 'complete_vm_pairs', 'negative_pairs')}))
