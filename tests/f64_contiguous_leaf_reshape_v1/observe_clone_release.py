"""Observe ordinary clone/view release without assigning a numerical PASS."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--bindings', type=Path, required=True)
    parser.add_argument('--view', choices=('none', 'as_strided', 'reshape'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binary, bindings = args.binary.resolve(), args.bindings.resolve()
    native = pin(binary)
    assert native['sha256'] == args.sha256
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / 'heptatorch/__init__.py'
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((bindings / 'heptatorch').glob('*.py'))}
    sources[str(Path(__file__).resolve())] = pin(Path(__file__))
    originals = args.output / 'executed-sources'
    originals.mkdir()
    for index, path in enumerate(sources):
        (originals / f'{index:02d}-{Path(path).name}').write_bytes(Path(path).read_bytes())
    observations = []

    def observe(name, operation):
        try:
            value = operation()
            observations.append(dict(name=name, outcome='RETURNED', value=value))
        except ht.NativeError as error:
            observations.append(dict(name=name, outcome='NATIVE_STATUS', native_status=error.status))

    with ht.TensorSession(binary, expected_sha256=args.sha256,
                          trace_directory=args.output / 'native') as session:
        leaf = session.tensor([[1., 2., 3.], [4., 5., 6.]], dtype=ht.float64, requires_grad=True)
        parent = leaf.clone()
        if args.view == 'as_strided':
            view = parent.as_strided((6,), (1,), 0)
        elif args.view == 'reshape':
            view = parent.reshape(6)
        else:
            view = None
        observe('audit-before-release', session.audit)
        observe('release-clone-parent', lambda: parent.release())
        observe('leaf-values-after-release', leaf.tolist)
        if view is not None:
            observe('view-values-after-release', view.tolist)
            observe('view-backward-after-release', lambda: view.backward(session.tensor([1., 2., 3., 4., 5., 6.], dtype=ht.float64)))
            observe('leaf-gradient-after-backward', lambda: None if leaf.grad is None else leaf.grad.tolist())
        observe('audit-after-release', session.audit)
    terminal = json.loads((args.output / 'native/transport.json').read_text())
    report = dict(schema='heptatorch.f64.clone-release.observation.v1',
                  status='OBSERVATION_ONLY', view=args.view, native=native,
                  observations=observations, terminal=terminal,
                  sources_before=sources, sources_after={name: pin(Path(name)) for name in sources},
                  numerical_case_pass=False, torch_executed=False, original35_qualified=False)
    assert report['sources_before'] == report['sources_after'] and pin(binary) == native
    (args.output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(dict(observations=observations, clean_eof=terminal['clean_eof'],
                         exit_code=terminal['exit_code']), sort_keys=True))


if __name__ == '__main__':
    main()
