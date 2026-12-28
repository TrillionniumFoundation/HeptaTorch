#!/usr/bin/env python3
"""Package a complete assembly only after binding it to a real cold build."""
import argparse
import io
from pathlib import Path
import sys
import tarfile
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ('assembly', 'build', 'output'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    entry_path = Path(__file__).resolve().with_name('r50.py')
    entry = types.ModuleType('portable_r50_entry')
    entry.__file__ = str(entry_path)
    exec(compile(entry_path.read_bytes(), str(entry_path), 'exec'), entry.__dict__)
    need = entry.require
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, 'run with -I -S -B')
    assembly, build, output = (entry.clean(getattr(args, key)) for key in ('assembly', 'build', 'output'))
    need(not output.exists() and assembly not in output.parents and build not in output.parents
         and output not in assembly.parents and output not in build.parents, 'fresh independent output')
    watched = {}

    def read(path):
        raw = entry.read_regular(path)
        identity = entry.identity(raw)
        need(str(path) not in watched or watched[str(path)] == identity, 'input changed during packaging')
        watched[str(path)] = identity
        return raw

    read(entry_path)
    cold = entry.parse(read(build / 'build.json'))
    need(cold['status'] == 'PASS_NATIVE_BUILD_ONLY' and cold['limits'] == entry.LIMITS
         and cold['all_inputs_unchanged'] is True and cold['objects_reused'] is False,
         'original cold-build contract')
    need(len(cold['units']) == 64 and len(cold['processes']) == 65
         and cold['processes'][-1]['name'] == 'link', 'complete cold process population')
    need(all(row['exit_code'] == 0 and row['stdout_EOF'] and row['stderr_EOF']
             and row['stderr_bytes'] == 0 for row in cold['processes']), 'successful cold children')
    native = entry.identity(read(build / 'heptatorch'))
    need(native == {'bytes': cold['native_bytes'], 'sha256': cold['native_sha256']}, 'actual cold native image')
    need(native['bytes'] <= entry.LIMITS['image_bytes'], 'original image limit')
    files = {}
    for group, count in entry.GROUP_COUNTS.items():
        members = sorted(p for p in (assembly / group).rglob('*') if p.is_file())
        need(len(members) == count, 'complete group: ' + group)
        for path in members:
            name = path.relative_to(assembly).as_posix()
            entry.relative_name(name)
            files[name] = read(path)
    source = 'source82/tools/current_runtime/source/'
    manifest_raw = files[source + 'manifest.json']
    manifest = entry.parse(manifest_raw)
    need(entry.identity(manifest_raw)['sha256'] == cold['manifest_sha256'], 'manifest binding')
    need(entry.identity(files[source + manifest['runtime']['path']])['sha256']
         == manifest['runtime']['sha256'] == cold['source_sha256'], 'aggregate source binding')
    need(len(manifest['units']) == 64, 'complete source unit population')
    for unit, built in zip(manifest['units'], cold['units']):
        need(unit['name'] == built['name'] and entry.identity(files[source + unit['path']])['sha256']
             == unit['sha256'] == built['source_sha256'], 'cold source unit binding')
    need(entry.identity(files['source82/tools/current_runtime/build.py'])['sha256']
         == entry.BUILDER_SHA256, 'original builder identity')
    output.mkdir(parents=True)
    archive = output / 'SOURCE.tar.xz'
    with tarfile.open(archive, 'w:xz', format=tarfile.USTAR_FORMAT, preset=6) as stream:
        for name, raw in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            info.mode = 0o644
            info.mtime = info.uid = info.gid = 0
            info.uname = info.gname = ''
            stream.addfile(info, io.BytesIO(raw))
    index = {'schema': entry.SCHEMA,
             'archive': {'path': 'SOURCE.tar.xz', **entry.identity(entry.read_regular(archive))},
             'files': {name: entry.identity(raw) for name, raw in sorted(files.items())},
             'native': native}
    entry.write_json(output / 'SOURCE_INDEX.json', index)
    restored_index, _, _, restored_files = entry.load_package(output)
    need(restored_index == index and restored_files == files, 'complete entry round trip')
    need(all(entry.identity(entry.read_regular(Path(path))) == identity
             for path, identity in watched.items()), 'all inputs unchanged after packaging')
    report = {'schema': 'heptatorch.current96-r50.package.v1', 'status': 'PASS_PACKAGE',
              'source_files': len(files), 'groups': entry.GROUP_COUNTS,
              'source_index': entry.identity(entry.read_regular(output / 'SOURCE_INDEX.json')),
              'archive': index['archive'], 'native': native, 'all_inputs_unchanged': True,
              'inputs': watched, 'runtime_semantic_qualification': False,
              'full_pytorch_rewrite_complete': False}
    entry.write_json(output / 'PACKAGE_REVIEW.json', report)
    print({'status': report['status'], 'source_files': len(files), 'archive': index['archive'], 'native': native})


if __name__ == '__main__':
    main()
