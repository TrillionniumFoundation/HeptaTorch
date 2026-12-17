"""Controls of independent process custody with a synthetic packet server.

This file does not execute HIA or Torch. Its empty Owner and packet server are
explicit control fixtures, not evidence for any original numerical or Owner case.
The two entire fixed original transports and their packet readers are unmodified.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import traceback
import types


SERVER = r'''
#include <stdint.h>
#include <unistd.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
static int readall(void *b, size_t n, int first) {
  size_t p = 0;
  while (p < n) {
    ssize_t got = read(0, (char *)b+p, n-p);
    if (got < 0 && errno == EINTR) continue;
    if (got <= 0) return got == 0 && first && p == 0 ? 0 : -1;
    p += got;
  }
  return 1;
}
static int writeall(const void *b, size_t n) {
  size_t p = 0;
  while (p < n) {
    ssize_t got = write(1, (const char *)b+p, n-p);
    if (got < 0 && errno == EINTR) continue;
    if (got <= 0) return -1;
    p += got;
  }
  return 0;
}
static uint64_t q(const void *p) { uint64_t x; memcpy(&x,p,8); return x; }
static void put(void *p, uint64_t x) { memcpy(p,&x,8); }
int main(void) {
  for (;;) {
    unsigned char head[16]; int result=readall(head,16,1);
    if (result==0) return 0;
    if (result!=1 || memcmp(head,"HTOWNR01",8)) return 3;
    uint64_t size=q(head+8);
    if (size<32 || size>1048576) return 3;
    unsigned char *b=malloc(size);
    if (!b || readall(b,size,0)!=1) return 3;
    uint64_t count=q(b+8);
    if (memcmp(b,"HTORCH03",8) || q(b+16)!=size || q(b+24)!=0 || count>(size-32)/64) return 3;
    uint64_t status=0;
    for (uint64_t i=0;i<count;i++) {
      uint64_t op=q(b+32+64*i);
      if (op==29) status=7;
      else if (op!=12) return 3;
    }
    uint64_t records=status ? 0:count, total=32+32*records;
    unsigned char *out=calloc(1,total);
    if (!out) return 3;
    memcpy(out,"HTORSP03",8);put(out+8,3);put(out+16,records);put(out+24,status);
    for (uint64_t i=0;i<records;i++) put(out+32+32*i,q(b+32+64*i));
    memcpy(head,"HTOWNS01",8);put(head+8,total);
    if (writeall(head,16) || writeall(out,total)) return 3;
    free(out);free(b);
  }
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def load_transport(root, kind):
    folder = root / ('original-cat4' if kind == 'cat4' else 'original-base270')
    wire = 'packet' if kind == 'cat4' else 'wire'
    old = sys.modules.pop(wire, None)
    sys.path.insert(0, str(folder))
    try:
        result = module(folder/'transport.py', 'original_'+kind)
    finally:
        sys.path.pop(0)
        sys.modules.pop(wire, None)
        if old is not None:
            sys.modules[wire] = old
    return result


class EmptyOwner:
    class OwnerReader:
        def __init__(self, child):
            self.child = child

        def snapshot(self):
            assert self.child.poll() is None
            return dict(pointer=0, length=0, full_sha256=sha(b''), synthetic_control=True)

        def settled_control(self):
            assert self.child.poll() is None

    @staticmethod
    def verify_snapshot(snapshot):
        assert snapshot == dict(pointer=0, length=0, full_sha256=sha(b''), synthetic_control=True)
        return dict(explicit_synthetic_empty_owner=True)

    @staticmethod
    def decode_owner(raw, pointer):
        assert raw == b'' and pointer == 0
        return dict(pointer=0, length=0, full_sha256=sha(b''), synthetic_control=True)

    @staticmethod
    def semantic(snapshot):
        return snapshot.copy()


class Program:
    def __init__(self, opcodes):
        self.commands = [[opcode] + [0]*7 for opcode in opcodes]
        self.blobs, self.extra, self.configs, self.current270_produced = {}, [], {}, {}

    def encode(self):
        size = 32+64*len(self.commands)
        return struct.pack('<8sQQQ', b'HTORCH01', len(self.commands), size, 0) + b''.join(
            struct.pack('<8Q', *row) for row in self.commands)


def original_body(opcodes):
    raw = Program(opcodes).encode()
    return b'HTORCH03'+raw[8:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--binary-root', type=Path, required=True)
    args = ap.parse_args()
    root, out = args.root.resolve(), args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    args.binary_root.mkdir(parents=True, exist_ok=False)
    assert sys.byteorder == 'little'
    producer = root/'repository/tools/current_runtime/successor_image16_v1/full35_packet_process_identity.py'
    observer = module(producer, 'independent_packet_identities')
    before = {str(p):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode & 0o777)
              for p in [producer, producer.with_name('resource_process_identity.py'),
                        root/'original-cat4/transport.py', root/'original-cat4/packet.py',
                        root/'original-base270/transport.py', root/'original-base270/wire.py']}
    source = args.binary_root/'synthetic_packet_server.c'
    binary = args.binary_root/'synthetic_packet_server'
    source.write_text(SERVER)
    cc = shutil.which('cc')
    assert cc is not None
    compile_argv = [cc, '-std=c11', '-O2', '-Wall', '-Wextra', str(source), '-o', str(binary)]
    built = subprocess.run(compile_argv, capture_output=True, timeout=30)
    (out/'compiler.stdout').write_bytes(built.stdout)
    (out/'compiler.stderr').write_bytes(built.stderr)
    save(out/'compiler-terminal.json',dict(argv=compile_argv,returncode=built.returncode,
         stdout_bytes=len(built.stdout),stderr_bytes=len(built.stderr),synthetic_server_not_HIA=True))
    assert built.returncode == 0 and built.stdout == built.stderr == b''
    image = sha(binary.read_bytes())
    bind = lambda path, digest: path.read_bytes() if sha(path.read_bytes()) == digest else None
    successes, negatives = [], []
    proofs, transports = {}, {}
    for kind in ('cat4', 'base270'):
        transport = load_transport(root, kind)
        original = transport.execute if kind == 'cat4' else transport.NativeTransport.execute
        capture = out/(kind+'-capture')
        binding = observer.bind_transport(transport, kind=kind, capture_directory=capture,
                                         binary=binary, expected_image_sha256=image, bind=bind)
        paths = []
        if kind == 'cat4':
            for number, ops in enumerate(([12], [12], [29])):
                directory = out/('cat4-case-%02d'%number)
                reply, snapshot, record = original(original_body(ops), binary, image, directory, EmptyOwner)
                assert record['status'] == 'PASS_ACTUAL_TRANSPORT', record
                paths.append(directory/'transport.json')
        else:
            client = transport.NativeTransport(binary, out/'base270-cases', EmptyOwner, image)
            for number, ops in enumerate(([12], [12], [12, 12, 29])):
                result = client.execute('synthetic-%02d'%number, Program(ops), 7 if ops[-1] == 29 else 0)
                assert result.returncode == 0 and not result.stderr
            paths = sorted((out/'base270-cases').glob('*/transport.json'))
        proof = binding.finish(paths)
        assert observer.same(proof, observer.readback_population(capture, paths, bind))
        assert original is (transport.execute if kind == 'cat4' else transport.NativeTransport.execute)
        assert proof['complete_native_processes'] == 3
        assert proof['complete_original_wire_occurrences'] == (3 if kind == 'cat4' else 4)
        assert len({(r['pid'], r['start_ticks']) for r in proof['expected_native_processes']}) == 3
        assert max(proof['complete_wire_sha256_counts'].values()) >= 2
        save(out/(kind+'-complete-readback.json'), proof)
        proofs[kind], transports[kind] = proof, paths
        successes.append(dict(name=kind+' complete untouched transport, live birth, full readback and duplicate wire count',
             actual_processes=3, frames=proof['complete_original_wire_occurrences']))

    def refuse(name, callback):
        try:
            callback()
        except Exception as error:
            negatives.append(dict(name=name, rejected=True, error_type=type(error).__name__, message=str(error)))
            return
        raise AssertionError('accepted mutation: '+name)

    for kind in ('cat4', 'base270'):
        capture, paths = out/(kind+'-capture'), transports[kind]
        read = lambda: observer.readback_population(capture, paths, bind)
        refuse(kind+' omitted original transport', lambda: observer.readback_population(capture, paths[:-1], bind))
        refuse(kind+' duplicated original transport', lambda: observer.readback_population(capture, paths+[paths[0]], bind))
        other = transports['base270' if kind == 'cat4' else 'cat4'][0]
        refuse(kind+' extra independent original transport', lambda: observer.readback_population(capture, paths+[other], bind))

        def mutate_json(path, name, mutation):
            original_bytes = path.read_bytes()
            value = json.loads(original_bytes)
            mutation(value)
            save(path, value)
            try:
                refuse(kind+' '+name, read)
            finally:
                path.write_bytes(original_bytes)
            assert observer.same(proofs[kind], read())

        process = capture/'processes/000000'
        mutate_json(process/'context.json', 'boolean original index', lambda d:d.update(index=False))
        mutate_json(process/'launch.json', 'boolean real Popen count', lambda d:d.update(real_popen_calls=True))
        mutate_json(process/'launch.json', 'changed live birth tick', lambda d:d['birth'].update(start_ticks=d['birth']['start_ticks']+1))
        mutate_json(process/'terminal.json', 'integer pipe closed flag', lambda d:d.update(original_streams_closed=[1,True,True]))
        mutate_json(process/'proof.json', 'summary-only wire deduplication',
                    lambda d:d['expected_native_process'].update(wire_sha256_counts={}))
        mutate_json(capture/'completion.json', 'omitted captured native', lambda d:d.update(actual_Popen_calls=2))
        mutate_json(capture/'installation.json', 'trace-derived identity flag', lambda d:d.update(identity_from_hardware_trace=True))
        for filename in ('actual.stdin', 'actual.stdout'):
            path = paths[0].parent/filename
            original_bytes = path.read_bytes()
            path.write_bytes(original_bytes[:-1])
            try:
                refuse(kind+' truncated '+filename, read)
            finally:
                path.write_bytes(original_bytes)
            assert observer.same(proofs[kind], read())
        extra = capture/'processes/000003'
        shutil.copytree(process, extra)
        try:
            refuse(kind+' additional process directory', read)
        finally:
            shutil.rmtree(extra)

    # Actual observation failures occur after real Popen; the unchanged original
    # execute still obtains the exact child and performs its own wait/close path.
    for also_fail_recording in (False, True):
        transport = load_transport(root, 'cat4')
        capture = out/('post-popen-failure-%d'%also_fail_recording)
        binding = observer.bind_transport(transport, kind='cat4', capture_directory=capture,
                                         binary=binary, expected_image_sha256=image, bind=bind)
        original_birth, original_dump = observer.BASIS.birth, observer.dump
        def fail_birth(*args, **kwargs):
            raise ValueError('synthetic injected independent birth read failure')
        def fail_dump(path, value):
            if Path(path).name == 'identity-failure.json':
                raise OSError('synthetic injected failure-record write failure')
            return original_dump(path, value)
        observer.BASIS.birth = fail_birth
        if also_fail_recording:
            observer.dump = fail_dump
        directory = out/('post-popen-original-case-%d'%also_fail_recording)
        try:
            reply, snapshot, record = transport.execute(original_body([12]), binary, image, directory, EmptyOwner)
        finally:
            observer.BASIS.birth, observer.dump = original_birth, original_dump
        assert record['status'] == 'PASS_ACTUAL_TRANSPORT', record
        assert len(binding.children) == 1 and binding.children[0]['child'].poll() == 0
        assert all(s.closed for s in (binding.children[0]['child'].stdin,
                                     binding.children[0]['child'].stdout,
                                     binding.children[0]['child'].stderr))
        refuse('post-Popen observation refusal preserves original cleanup; recording_failure=%s'%also_fail_recording,
               lambda:binding.finish([directory/'transport.json']))
        assert transport.subprocess is subprocess
        successes.append(dict(name='original cleanup ownership with failed birth capture',
                              recording_failure=also_fail_recording, actual_processes=1, frames=1))

    for kind in ('cat4', 'base270'):
        transport = load_transport(root, kind)
        anchor = getattr(transport, observer.PINS[kind]['wire_anchor'])
        constants = anchor.__globals__['TENSOR_FIELDS']
        previous = constants[12]
        constants[12] = (7,)
        try:
            refuse(kind+' loaded original wire literal mutation',
                   lambda:observer.pin_transport(transport,kind,None,subprocess))
        finally:
            constants[12] = previous
        execute = transport.execute if kind == 'cat4' else transport.NativeTransport.execute
        original_code = execute.__code__
        execute.__code__ = (lambda:None).__code__
        try:
            refuse(kind+' replaced original execute code',
                   lambda:observer.pin_transport(transport,kind,None,subprocess))
        finally:
            execute.__code__ = original_code
        observer.pin_transport(transport,kind,None,subprocess)

    after = {p:dict(bytes=len(Path(p).read_bytes()),sha256=sha(Path(p).read_bytes()),mode=Path(p).stat().st_mode & 0o777)
             for p in before}
    assert observer.same(before, after)
    result = dict(schema='heptatorch.original35.packet-process-identity-controls.v1',
        status='PASS_SYNTHETIC_PROCESS_IDENTITY_AND_COMPLETE_UNCHANGED_TRANSPORT_CONTROLS',
        actual_processes=8, actual_complete_original_frames=9,
        source_files_before=before, source_files_after=after, complete_original_sources_unchanged=True,
        positives=successes, refusals=negatives, refusal_count=len(negatives),
        synthetic_packet_server=dict(path=str(binary),bytes=binary.stat().st_size,sha256=image,
                                    source_sha256=sha(source.read_bytes())),
        explicit_synthetic_owner=True, HIA_executed=False, Torch_executed=False,
        original_numerical_case_qualified=False, original_Owner_case_qualified=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    save(out/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','actual_processes','actual_complete_original_frames',
                                           'refusal_count','HIA_executed','Torch_executed','original35_qualified')}))


if __name__ == '__main__':
    main()
