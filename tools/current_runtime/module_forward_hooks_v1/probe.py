"""Check ordinary local Module hooks; no Torch/native processes are executed."""
import argparse
import gc
import hashlib
import importlib
import json
import sys
import traceback
import warnings
import weakref
from pathlib import Path

def forbid_process(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork',
                 'os.forkpty') or event.startswith(('os.exec', 'os.spawn')):
        raise RuntimeError('process creation is forbidden in this API check')

sys.addaudithook(forbid_process)

def expect_exception(kind, function, contains=None, identity=None):
    try:
        function()
    except BaseException as exc:
        assert isinstance(exc, kind), (type(exc).__name__, str(exc))
        if contains is not None:
            assert contains in str(exc), str(exc)
        if identity is not None:
            assert exc is identity
        return {'type': type(exc).__name__, 'message': str(exc)}
    raise AssertionError('expected ' + kind.__name__)

def cases(nn):
    Module, Identity, Sequential = nn.Module, nn.Identity, nn.Sequential
    class Echo(Module):
        def forward(self, *args, **kwargs):
            return args, kwargs

    def no_hook_identity_and_kwargs():
        marker = object()
        assert Identity()(marker) is marker
        result = Echo()(marker, label=marker)
        assert result[0][0] is marker and result[1]['label'] is marker
        return {'identity': True, 'keyword_identity': True}

    def pre_none_passthrough():
        m = Echo(); log = []
        m.register_forward_pre_hook(lambda module, args: log.append((module is m, args)))
        result = m('a', key='b')
        assert result == (('a',), {'key': 'b'})
        assert log == [(True, ('a',))]
        return {'result': result, 'log': log}

    def pre_single_and_tuple_replacement():
        m = Echo()
        m.register_forward_pre_hook(lambda module, args: ['one', 'two'])
        result = m('old')
        assert result == ((['one', 'two'],), {})
        m = Echo()
        m.register_forward_pre_hook(lambda module, args: ('new', 'pair'))
        paired = m('old')
        assert paired == (('new', 'pair'), {})
        return {'single_list': result, 'tuple': paired}

    def pre_kwargs_replacement_and_mutation():
        m = Echo(); log = []
        def replace(module, args, kwargs):
            log.append((args, dict(kwargs)))
            return ('replacement',), {'key': 2}
        def mutate(module, args, kwargs):
            kwargs['more'] = 3
        m.register_forward_pre_hook(replace, with_kwargs=True)
        m.register_forward_pre_hook(mutate, with_kwargs=True)
        result = m('original', key=1)
        assert result == (('replacement',), {'key': 2, 'more': 3})
        assert log == [(('original',), {'key': 1})]
        return {'result': result, 'log': log}

    def invalid_pre_kwargs_return():
        errors = []
        for result in (0, 'bad', (), ('only',), ('a', 'b', 'c'), [(), {}]):
            m = Echo()
            m.register_forward_pre_hook(lambda module, args, kwargs, value=result: value,
                                        with_kwargs=True)
            errors.append(expect_exception(RuntimeError, lambda: m('x'),
                                           'forward pre-hook must return None or a tuple'))
        m = Echo()
        m.register_forward_pre_hook(lambda module, args, kwargs: (1, {}), with_kwargs=True)
        errors.append(expect_exception(TypeError, lambda: m('x')))
        return {'errors': errors}

    def prepend_order():
        m = Echo(); order = []
        for name, prepend in (('pre1', False), ('pre2', True), ('pre3', False)):
            m.register_forward_pre_hook(
                lambda module, args, name=name: order.append(name), prepend=prepend)
        for name, prepend in (('post1', False), ('post2', True), ('post3', False)):
            m.register_forward_hook(
                lambda module, args, output, name=name: order.append(name), prepend=prepend)
        result = m('x')
        assert order == ['pre2', 'pre1', 'pre3', 'post2', 'post1', 'post3']
        assert result == (('x',), {})
        return {'order': order}

    def forward_replacement_chain():
        m = Echo(); seen = []
        def first(module, args, result):
            seen.append(result)
            return 'replacement'
        def second(module, args, result):
            seen.append(result)
        def third(module, args, result):
            seen.append(result)
            return ('final', result)
        m.register_forward_hook(first)
        m.register_forward_hook(second)
        m.register_forward_hook(third)
        result = m('x')
        assert seen == [(('x',), {}), 'replacement', 'replacement']
        assert result == ('final', 'replacement')
        return {'result': result, 'seen': seen}

    def forward_kwargs_observation():
        m = Echo(); seen = []
        def pre(module, args, kwargs):
            return ('new',), {'v': 'changed'}
        def post(module, args, kwargs, output):
            seen.append([module is m, args, dict(kwargs), output])
            return output
        m.register_forward_pre_hook(pre, with_kwargs=True)
        m.register_forward_hook(post, with_kwargs=True)
        result = m('old', v='old')
        assert seen == [[True, ('new',), {'v': 'changed'}, result]]
        return {'result': result, 'seen': seen}

    def idempotent_remove_all_flags():
        m = Echo()
        a = m.register_forward_pre_hook(lambda *args: None, with_kwargs=True)
        b = m.register_forward_hook(lambda *args: None, with_kwargs=True, always_call=True)
        assert a.id != b.id
        for handle in (a, b):
            handle.remove(); handle.remove()
        assert all(not getattr(m, name) for name in (
            '_forward_hooks', '_forward_hooks_with_kwargs', '_forward_hooks_always_called',
            '_forward_pre_hooks', '_forward_pre_hooks_with_kwargs'))
        return {'all_five_registries_empty': True}

    def context_handle_normal_and_exception():
        m = Echo(); log = []
        h = m.register_forward_hook(lambda *args: log.append('normal'))
        with h as same:
            assert same is h
            m('x')
        m('x')
        assert log == ['normal']
        failure = ValueError('context failure')
        def run():
            with m.register_forward_hook(lambda *args: log.append('exception')):
                m('x')
                raise failure
        error = expect_exception(ValueError, run, identity=failure)
        m('x')
        assert log == ['normal', 'exception']
        return {'log': log, 'exception': error, 'remaining': len(m._forward_hooks)}

    def remove_during_snapshot_iteration():
        m = Echo(); log = []
        def first(module, args):
            log.append('first'); later.remove()
        m.register_forward_pre_hook(first)
        later = m.register_forward_pre_hook(lambda *args: log.append('later'))
        m('x'); m('x')
        assert log == ['first', 'later', 'first']
        n = Echo(); post = []
        def first_post(module, args, output):
            post.append('first'); final.remove()
        n.register_forward_hook(first_post)
        final = n.register_forward_hook(lambda *args: post.append('later'))
        n('x'); n('x')
        assert post == ['first', 'later', 'first']
        return {'pre': log, 'post': post}

    def register_during_iteration():
        m = Echo(); log = []; created = []
        def first(module, args):
            log.append('first')
            if not created:
                created.append(m.register_forward_pre_hook(
                    lambda *args: log.append('late')))
        m.register_forward_pre_hook(first)
        m('x'); m('x')
        assert log == ['first', 'first', 'late']
        n = Echo(); post = []; made = []
        def first_post(module, args, output):
            post.append('first')
            if not made:
                made.append(n.register_forward_hook(
                    lambda *args: post.append('late')))
        n.register_forward_hook(first_post)
        n('x'); n('x')
        assert post == ['first', 'first', 'late']
        return {'pre': log, 'post': post}

    def pre_registers_current_forward_hook():
        m = Echo(); log = []
        def pre(module, args):
            log.append('pre')
            module.register_forward_hook(lambda *args: log.append('post'))
        m.register_forward_pre_hook(pre)
        m('x')
        assert log == ['pre', 'post']
        return {'log': log}

    def always_on_forward_exception():
        failure = ValueError('forward failure')
        class Fails(Module):
            def forward(self, *args, **kwargs):
                raise failure
        m = Fails(); log = []
        m.register_forward_hook(lambda *args: log.append('ordinary'))
        m.register_forward_hook(
            lambda module, args, result: log.append(['always', args, result]),
            always_call=True)
        error = expect_exception(ValueError, lambda: m('x'), identity=failure)
        assert log == [['always', ('x',), None]]
        return {'error': error, 'log': log}

    def always_on_pre_exception():
        failure = ValueError('pre failure')
        m = Echo(); log = []
        def fail(module, args, kwargs):
            kwargs['after'] = True
            raise failure
        m.register_forward_pre_hook(fail, with_kwargs=True)
        m.register_forward_hook(
            lambda module, args, kwargs, result: log.append([args, dict(kwargs), result]),
            with_kwargs=True, always_call=True)
        error = expect_exception(ValueError, lambda: m('x', before=True), identity=failure)
        assert log == [[('x',), {'before': True, 'after': True}, None]]
        return {'error': error, 'log': log}

    def always_once_when_hook_fails():
        m = Echo(); log = []; failure = ValueError('hook failure')
        def fail(*args):
            log.append('failing')
            raise failure
        m.register_forward_hook(fail, always_call=True)
        m.register_forward_hook(lambda *args: log.append('tail'), always_call=True)
        error = expect_exception(ValueError, lambda: m('x'), identity=failure)
        assert log == ['failing', 'tail']
        return {'error': error, 'log': log}

    def always_warning_preserves_original_exception():
        failure = ValueError('original failure')
        class Fails(Module):
            def forward(self):
                raise failure
        m = Fails(); log = []
        def bad(*args):
            log.append('bad')
            raise RuntimeError('secondary failure')
        m.register_forward_hook(bad, always_call=True)
        m.register_forward_hook(lambda *args: log.append('tail'), always_call=True)
        with warnings.catch_warnings(record=True) as observed:
            warnings.simplefilter('always')
            error = expect_exception(ValueError, m, identity=failure)
        assert log == ['bad', 'tail'] and len(observed) == 1
        assert observed[0].category is UserWarning
        assert str(observed[0].message) == (
            'module forward hook with \x60\x60always_call=True\x60\x60 raised an exception '
            'that was silenced as another error was raised in forward: secondary failure')
        return {'error': error, 'log': log, 'warnings': [str(w.message) for w in observed]}

    def ordinary_failure_skips_non_always_tail():
        m = Echo(); log = []; failure = ValueError('ordinary hook failure')
        def bad(*args):
            log.append('bad'); raise failure
        m.register_forward_hook(bad)
        m.register_forward_hook(lambda *args: log.append('ordinary-tail'))
        m.register_forward_hook(lambda *args: log.append('always-tail'), always_call=True)
        error = expect_exception(ValueError, lambda: m('x'), identity=failure)
        assert log == ['bad', 'always-tail']
        return {'error': error, 'log': log}

    def always_result_chain():
        m = Echo(); log = []; failure = ValueError('after first')
        m.register_forward_hook(lambda *args: 'first-value')
        def bad(*args):
            raise failure
        m.register_forward_hook(bad)
        def first_always(module, args, result):
            log.append(result); return 'always-value'
        def second_always(module, args, result):
            log.append(result)
        m.register_forward_hook(first_always, always_call=True)
        m.register_forward_hook(second_always, always_call=True)
        error = expect_exception(ValueError, lambda: m('x'), identity=failure)
        assert log == ['first-value', 'always-value']
        return {'error': error, 'observed': log}

    def BaseException_not_intercepted():
        failure = KeyboardInterrupt('interrupt')
        class Fails(Module):
            def forward(self):
                raise failure
        m = Fails(); log = []
        m.register_forward_hook(lambda *args: log.append('always'), always_call=True)
        error = expect_exception(KeyboardInterrupt, m, identity=failure)
        assert log == []
        return {'error': error, 'log': log}

    def falsey_output_replacements():
        outputs = []
        for value in (0, False, '', (), [], {}):
            m = Identity()
            m.register_forward_hook(lambda *args, value=value: value)
            result = m(object())
            assert result is value
            outputs.append(result)
        return {'outputs': outputs, 'all_exact_identity': True}

    def noncallable_registration_deferred_error():
        m = Echo(); log = []
        h = m.register_forward_pre_hook(123)
        m.register_forward_hook(lambda *args: log.append('always'), always_call=True)
        error = expect_exception(TypeError, lambda: m('x'), 'not callable')
        assert log == ['always']
        h.remove()
        assert m('x') == (('x',), {})
        return {'error': error, 'log': log}

    def weak_handle_does_not_own_module():
        m = Echo()
        handle = m.register_forward_hook(lambda *args: None, with_kwargs=True, always_call=True)
        ref = weakref.ref(m)
        del m
        gc.collect()
        assert ref() is None and handle.hooks_dict_ref() is None
        assert all(ref() is None for ref in handle.extra_dict_ref)
        handle.remove()
        return {'module_collected': True, 'all_registry_references_dead': True}

    def independent_module_handles():
        left, right = Echo(), Echo(); log = []
        a = left.register_forward_hook(lambda *args: log.append('left'))
        b = right.register_forward_hook(lambda *args: log.append('right'))
        assert b.id > a.id
        a.remove()
        left('x'); right('x')
        assert log == ['right']
        return {'log': log, 'unique_monotonic_ids': True}

    def nested_and_shared_Sequential_order():
        log = []
        class Tag(Module):
            def forward(self, value):
                log.append('forward')
                return value
        child = Tag()
        outer = Sequential(child, child)
        child.register_forward_pre_hook(lambda *args: log.append('child-pre'))
        child.register_forward_hook(lambda *args: log.append('child-post'))
        outer.register_forward_pre_hook(lambda *args: log.append('outer-pre'))
        outer.register_forward_hook(lambda *args: log.append('outer-post'))
        marker = object()
        assert outer(marker) is marker
        assert log == ['outer-pre', 'child-pre', 'forward', 'child-post',
                       'child-pre', 'forward', 'child-post', 'outer-post']
        return {'log': log, 'identity': True}

    def direct_forward_bypasses_hooks():
        m = Echo(); log = []
        m.register_forward_pre_hook(lambda *args: log.append('pre'))
        m.register_forward_hook(lambda *args: log.append('post'))
        result = m.forward('x')
        assert result == (('x',), {}) and log == []
        return {'result': result, 'log': log}

    def subclass_call_override_bypasses_base():
        class Override(Module):
            def __call__(self, *args, **kwargs):
                return 'override'
        m = Override(); log = []
        m.register_forward_hook(lambda *args: log.append('post'))
        assert m('x') == 'override' and log == []
        return {'result': 'override', 'log': log}

    return {name: value for name, value in locals().copy().items()
            if callable(value) and name in (
                'no_hook_identity_and_kwargs', 'pre_none_passthrough',
                'pre_single_and_tuple_replacement', 'pre_kwargs_replacement_and_mutation',
                'invalid_pre_kwargs_return', 'prepend_order', 'forward_replacement_chain',
                'forward_kwargs_observation', 'idempotent_remove_all_flags',
                'context_handle_normal_and_exception', 'remove_during_snapshot_iteration',
                'register_during_iteration', 'pre_registers_current_forward_hook',
                'always_on_forward_exception', 'always_on_pre_exception',
                'always_once_when_hook_fails', 'always_warning_preserves_original_exception',
                'ordinary_failure_skips_non_always_tail', 'always_result_chain',
                'BaseException_not_intercepted', 'falsey_output_replacements',
                'noncallable_registration_deferred_error', 'weak_handle_does_not_own_module',
                'independent_module_handles', 'nested_and_shared_Sequential_order',
                'direct_forward_bypasses_hooks', 'subclass_call_override_bypasses_base')}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    sys.path.insert(0, str(args.client.resolve()))
    nn = importlib.import_module('heptatorch.nn')
    plan = json.loads(args.plan.read_bytes())
    tests = cases(nn)
    assert list(tests) == plan['cases']
    results = []
    for name in plan['cases']:
        try:
            observed = tests[name]()
            results.append({'case': name, 'status': 'PASS', 'observed': observed})
        except BaseException:
            results.append({'case': name, 'status': 'FAIL', 'traceback': traceback.format_exc()})
    report = {'status': 'PASS' if all(r['status'] == 'PASS' for r in results) else 'FAIL',
              'cases': len(results), 'passed': sum(r['status'] == 'PASS' for r in results),
              'failed': sum(r['status'] == 'FAIL' for r in results),
              'results': results, 'source': str(Path(__file__).resolve()),
              'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'plan_sha256': hashlib.sha256(args.plan.read_bytes()).hexdigest(),
              'process_creation_forbidden': True, 'new_Torch_execution': False,
              'new_native_execution': False, 'full_rewrite_complete': False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'cases', 'passed', 'failed')}))
    return report['failed'] != 0

if __name__ == '__main__':
    raise SystemExit(main())
