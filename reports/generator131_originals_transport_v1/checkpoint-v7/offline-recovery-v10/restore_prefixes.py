#!/usr/bin/env python3
"""Recover only the previously committed original131 byte prefixes from Git.

No remote access, decompression of either incomplete archive, numerical execution,
or continuation of a prior native job occurs here. All old response bytes, errors,
immutable file versions and byte offsets remain part of the input evidence.
"""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import traceback

BUNDLE_BYTES = 34584886
BUNDLE_SHA = 'f1f137cfd61fcb797cd5f30f1bcfaa6faf14e41b670246ec15973ff13a1ea604'
TEXT_MANIFEST_SHA = 'c0093e251469d6399e542d281e26a0689d3301093c3ff0786ec9833585e9b7b5'
BASE = 'reports/generator131_originals_transport_v1/'

def need(value, why):
    if not value:
        raise RuntimeError(why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def decode(text):
    raw = base64.b64decode(text, validate=True)
    need(base64.b64encode(raw).decode('ascii') == text, 'canonical full base64')
    return raw

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(0o600)
    need(path.read_bytes() == raw, 'whole saved file readback')

def parsed_response(value):
    if value.get('structuredContent') is not None:
        return value['structuredContent']
    need(len(value['content']) == 1 and value['content'][0]['type'] == 'text',
         'complete single original response')
    return json.loads(value['content'][0]['text'])

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--bundle', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.original131.old-prefix-reconstruction.v1',
                  status='INCOMPLETE', numerical_execution=False,
                  new_remote_read=False, complete_archives_qualified=False,
                  input_files=[], stages=[], retained_tool_errors=[])
    try:
        raw_bundle = Path(args.bundle).read_bytes()
        need(len(raw_bundle) == BUNDLE_BYTES and pin(raw_bundle)['sha256'] == BUNDLE_SHA,
             'complete declared recovery bundle')
        bundle = json.loads(raw_bundle)
        data = {}
        for row in bundle['files']:
            raw = decode(row['data_base64'])
            need(row['path'] not in data and pin(raw) == {k:row[k] for k in ('bytes','sha256','git_sha')},
                 'every whole fixed Git input')
            data[row['path']] = raw
            report['input_files'].append(dict(path=row['path'], **pin(raw)))
        need(len(data) == 165, 'all 165 original Git files')
        def get(name):
            return data[BASE + name]
        manifest_raw = gzip.decompress(get('checkpoint-v5/text-manifest.json.gz'))
        need(pin(manifest_raw)['sha256'] == TEXT_MANIFEST_SHA, 'entire original text manifest')
        manifest = json.loads(manifest_raw)
        need(manifest == bundle['fixed_text_manifest'], 'full fixed manifest object identity')
        shards = {row['path']:row for row in manifest['shards']}
        by_index = {(row['tag'],row['index']):row for row in shards.values()}
        need(len(shards) == len(manifest['shards']) == len(by_index), 'unique original shard population')
        prefixes = {}
        checkpoint = json.loads(get('checkpoint-v5/checkpoint.json'))
        for tag, meta in checkpoint['archives'].items():
            initial = get('checkpoint-v4/'+tag+'-prefix-00000000-00524288.bin')
            need(len(initial) == 524288 and pin(initial)['sha256'] == meta['original_prefix_sha256'],
                 'entire original first eight binary chunks')
            for item in meta['archive']['chunks']:
                chunk = initial[item['offset']:item['offset']+item['bytes']]
                need(len(chunk) == item['bytes'] and pin(chunk)['sha256'] == item['sha256'],
                     'each original binary chunk')
            full = bytearray(initial)
            for item in meta['pieces']:
                part = get('checkpoint-v5/'+item['path'])
                need(item['offset'] == len(full) and len(part) == item['bytes']
                     and pin(part)['sha256'] == item['sha256']
                     and pin(part)['git_sha'] == item['git_sha1'], 'complete contiguous v5 piece')
                full.extend(part)
            need(len(full) == meta['verified_prefix_bytes']
                 and pin(full)['sha256'] == meta['verified_prefix_sha256'], 'entire v5 prefix')
            for index in range(meta['next_text_shard']):
                row = by_index[tag,index]
                piece = bytes(full[row['offset']:row['offset']+row['raw_bytes']])
                need(len(piece) == row['raw_bytes'] and pin(piece)['sha256'] == row['raw_sha256'],
                     'all v5 raw shard spans')
                text = base64.b64encode(piece)
                need(len(text) == row['text_bytes'] and pin(text)['sha256'] == row['text_sha256'],
                     'all v5 original text spans')
            prefixes[tag] = full
        templates = json.loads(gzip.decompress(get('checkpoint-v5/lossless-original-response-templates.json.gz')))
        need(len(templates) == checkpoint['original_transport_receipts'], 'entire v5 raw response population')
        for name, item in templates.items():
            restored = decode(item['template_base64'])
            for replacement in item['replacements']:
                span = bytes(prefixes[replacement['tag']][replacement['offset']:replacement['offset']+replacement['raw_bytes']])
                text = base64.b64encode(span)
                need(len(span) == replacement['raw_bytes'] and pin(span)['sha256'] == replacement['raw_sha256']
                     and len(text) == replacement['text_bytes'] and pin(text)['sha256'] == replacement['text_sha256'],
                     'whole original response substitution span')
                marker = replacement['marker'].encode('ascii')
                need(restored.count(marker) == 1, 'exact one original response marker')
                restored = restored.replace(marker, text, 1)
            old_pin = item['original']
            need(pin(restored) == dict(bytes=old_pin['bytes'],sha256=old_pin['sha256'],git_sha=old_pin['git_sha1']),
                 'every byte of the original v5 response')
            save(out/'restored-v5-original-responses'/name, restored)
        report['v5_complete_original_responses'] = len(templates)
        for stage, state in [('v6',bundle['v6_state']),('v7',bundle['current_state'])]:
            accepted = errors = 0
            for receipt in state['receipts']:
                raw = data[receipt['path']]
                if receipt['path'].endswith('.gz'):
                    raw = gzip.decompress(raw)
                    need(len(raw) == receipt['returned_tool_json_bytes']
                         and pin(raw)['sha256'] == receipt['returned_tool_json_sha256'],
                         'whole decompressed original response')
                outer = json.loads(raw)
                if receipt['tool_error']:
                    need(outer.get('isError') is True, 'preserved real tool error')
                    report['retained_tool_errors'].append(dict(path=receipt['path'], **pin(raw)))
                    errors += 1
                    continue
                need(outer.get('isError') is not True, 'successful response cannot be a tool error')
                response = parsed_response(outer)
                tag = receipt['tag']
                if receipt.get('transport_kind') == 'original_archive_binary_read':
                    archive = state['prefixes'][tag]['archive']
                    need(response['path'] == archive['path'] and response['version'] == archive['version']
                         and response['size'] == archive['bytes'] and response['offset'] == len(prefixes[tag]),
                         'original binary source, version, size and next offset')
                    piece = decode(response['data_base64'])
                    row = by_index[tag,receipt['index']]
                    need(len(piece) == row['raw_bytes'] and pin(piece)['sha256'] == row['raw_sha256'] == response['chunk_sha256']
                         and response['next_offset'] == response['offset']+len(piece)
                         and response['eof'] == (response['next_offset'] == archive['bytes']),
                         'entire bounded binary response')
                    prefixes[tag].extend(piece)
                    accepted += 1
                else:
                    need(response['truncated'] is False and response['encoding'] == 'utf-8'
                         and 1 <= len(response['files']) <= 4, 'complete bounded original UTF8 response')
                    seen = set()
                    for item in response['files']:
                        need(item['path'] not in seen and item['path'] in shards, 'unique known complete shard')
                        seen.add(item['path'])
                        row = shards[item['path']]
                        text = item['text'].encode('ascii')
                        need(row['tag'] == tag and row['offset'] == len(prefixes[tag])
                             and item['eof'] is True and item['version'] == row['text_version']
                             and len(text) == item['size'] == row['text_bytes']
                             and pin(text)['sha256'] == item['sha256'] == row['text_sha256'],
                             'whole fixed next original text shard and immutable version')
                        piece = decode(item['text'])
                        need(len(piece) == row['raw_bytes'] and pin(piece)['sha256'] == row['raw_sha256'],
                             'whole decoded original span')
                        prefixes[tag].extend(piece)
                        accepted += 1
            for tag, meta in state['prefixes'].items():
                need(len(prefixes[tag]) == meta['durable_prefix_bytes']
                     and pin(prefixes[tag])['sha256'] == meta['durable_prefix_sha256'],
                     'complete prior committed prefix after '+stage)
            report['stages'].append(dict(stage=stage,receipts=len(state['receipts']),accepted_spans=accepted,
                error_receipts=errors,prefixes={tag:pin(value) for tag,value in prefixes.items()}))
        report['prefixes'] = {}
        for tag, raw in prefixes.items():
            path = out/(tag+'.partial')
            save(path, bytes(raw))
            report['prefixes'][tag] = dict(path=str(path),**pin(raw),
                original_archive=bundle['current_state']['prefixes'][tag]['archive'])
        report['source_commit'] = bundle['source_commit']
        report['bundle'] = dict(path=args.bundle,**pin(raw_bundle))
        report['status'] = 'PASS_COMPLETE_COMMITTED_PREFIXES_AND_ALL_ORIGINAL_RESPONSE_BYTES'
    except BaseException:
        report['status'] = 'FAIL_PREFIX_RECOVERY_NO_REMOTE_OR_NUMERICAL_REEXECUTION'
        report['error'] = traceback.format_exc()
        raise
    finally:
        save(out/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
        print(json.dumps({k:report.get(k) for k in ['status','source_commit','stages']},sort_keys=True),flush=True)

if __name__ == '__main__':
    main()
