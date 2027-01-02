import argparse, base64, hashlib, io, json, pathlib, re, struct, time, zipfile, zlib

INDEX_PIN = (13593, '5aaef5fd7a0707691ae8c68d6ca753af0353996bba2c2dd83117409c59ef9d8f')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}

def pairs(rows):
    out = {}
    for key, value in rows:
        need(key not in out, 'duplicate JSON key')
        out[key] = value
    return out

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs)

def check_pin(raw, expected):
    actual = pin(raw)
    for key in ('bytes', 'sha256', 'git_blob_sha'):
        if key in expected:
            need(type(actual[key]) is type(expected[key]) and actual[key] == expected[key], 'whole content pin '+key)
    return actual

def safe_name(name):
    q = pathlib.PurePosixPath(name)
    need(isinstance(name, str) and name and not q.is_absolute() and '\\' not in name and
         all(x not in ('', '.', '..') for x in name.split('/')), 'safe relative member')
    return name

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', required=True, type=pathlib.Path)
    ap.add_argument('--output', required=True, type=pathlib.Path)
    a = ap.parse_args()
    started = time.monotonic()
    raw_index = a.index.read_bytes()
    need((len(raw_index), hashlib.sha256(raw_index).hexdigest()) == INDEX_PIN, 'fixed complete index')
    idx = parse(raw_index)
    a.output.mkdir(parents=True, exist_ok=False)
    complete = bytearray()
    part_rows = []
    for row in idx['parts']:
        path = a.index.parent / safe_name(row['path'])
        raw = path.read_bytes()
        check_pin(raw, row)
        block = parse(raw)
        need(block['schema'] == 'heptatorch.exact-base64-transport.v1', 'transport schema')
        need(type(block['offset']) is int and block['offset'] == len(complete), 'contiguous exact offsets')
        decoded = base64.b64decode(block['base64'], validate=True)
        check_pin(decoded, row['decoded'])
        check_pin(decoded, block['content'])
        complete.extend(decoded)
        need(len(complete) <= 8388608, 'bounded compressed record archive')
        part_rows.append({'path': row['path'], 'content': pin(raw), 'decoded': pin(decoded)})
    archive = bytes(complete)
    check_pin(archive, idx['archive'])
    need(archive == (a.index.parent/'complete-copy-records.zip').read_bytes(), 'exact original whole ZIP')
    need(len(archive) >= 22, 'ZIP end header')
    eocd = struct.unpack('<4s4H2IH', archive[-22:])
    need(eocd[0] == b'PK\x05\x06' and eocd[1:3] == (0,0) and
         eocd[3] == eocd[4] == idx['members'] and eocd[7] == 0 and
         eocd[6]+eocd[5] == len(archive)-22, 'exact EOCD and no trailing bytes')
    bodies = {}
    member_rows = []
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        infos = z.infolist()
        names = [safe_name(info.filename) for info in infos]
        need(len(names) == len(set(names)) == idx['members'] == 13, 'complete distinct member population')
        pos = 0
        total = 0
        for info in infos:
            need(not info.is_dir() and info.header_offset == pos, 'complete ordered local-header coverage')
            fields = struct.unpack_from('<4s5H3I2H', archive, pos)
            need(fields[0] == b'PK\x03\x04' and not (fields[2] & 9), 'ordinary unencrypted ZIP member')
            need(fields[3] == info.compress_type and fields[6] == info.CRC and
                 fields[7] == info.compress_size and fields[8] == info.file_size, 'local and central headers agree')
            n, x = fields[-2:]
            encoded_name = archive[pos+30:pos+30+n]
            need(encoded_name.decode('utf-8' if fields[2] & 2048 else 'cp437') == info.filename, 'exact member name')
            begin = pos+30+n+x
            end = begin+info.compress_size
            need(end <= eocd[6] and info.file_size <= 16777216, 'bounded compressed/decompressed extent')
            packed = archive[begin:end]
            if info.compress_type == zipfile.ZIP_DEFLATED:
                d = zlib.decompressobj(-15)
                raw = d.decompress(packed, info.file_size+1)
                need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw) == info.file_size,
                     'complete raw DEFLATE EOF')
            else:
                need(info.compress_type == zipfile.ZIP_STORED, 'supported stored ZIP member')
                raw = packed
            need(raw == z.read(info) and (zlib.crc32(raw) & 0xffffffff) == info.CRC, 'whole member independent CRC/readback')
            bodies[info.filename] = raw
            member_rows.append({'path': info.filename, 'content': pin(raw), 'crc32': info.CRC,
                                'header_offset': pos, 'compressed_end': end})
            total += len(raw)
            need(total <= 33554432, 'complete record payload bound')
            pos = end
        need(pos == eocd[6] == z.start_dir, 'complete local coverage reaches central directory')
    need(all(name == 'MANIFEST.json' or name.startswith('originals/') for name in bodies), 'exact archive member role prefix')
    bodies = {(name[len('originals/'):] if name.startswith('originals/') else name): raw for name, raw in bodies.items()}
    manifest_raw = bodies['MANIFEST.json']
    check_pin(manifest_raw, idx['manifest'])
    need(manifest_raw == (a.index.parent/'MANIFEST.json').read_bytes(), 'manifest full byte equality')
    manifest = parse(manifest_raw)
    need(set(bodies) == set(manifest['files']) | {'MANIFEST.json'} and manifest['count'] == 12, 'exact manifest population')
    for name, row in manifest['files'].items():
        raw = bodies[name]
        check_pin(raw, row['content'])
        need((zlib.crc32(raw) & 0xffffffff) == row['crc32'], 'original CRC')
        need(pathlib.Path(row['original_path']).read_bytes() == raw, 'captured original still exact')
        out = a.output/'restored'/safe_name(name)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        need(out.read_bytes() == raw, 'new restored record full readback')
    old = parse(bodies['original-site/INSTALLED_SITE_MANIFEST.json'])
    new = parse(bodies['new-local-site/LOCALIZED_SITE_MANIFEST.json'])
    census_raw = bodies['new-local-site/COMPLETE_COPY_CENSUS.json']
    census = parse(census_raw)
    dec = zlib.decompressobj()
    decoded = dec.decompress(bodies['new-local-site/COMPLETE_COPY_CENSUS.json.zlib'], len(census_raw)+1)
    need(decoded == census_raw and dec.eof and not dec.unused_data and not dec.unconsumed_tail, 'complete census zlib inverse')
    need(set(old) == set(new) == set(census['files']) and len(old) == census['count'] == 15400, 'full old/new/census site population')
    total = 0
    for name in sorted(old):
        o, n, c = old[name], new[name], census['files'][name]
        need(type(o['bytes']) is int and o['bytes'] == n['bytes'] == c['content']['bytes'], 'exact per-file length')
        need(o['sha256'] == n['sha256'] == c['content']['sha256'] and
             n['git_blob_sha'] == c['content']['git_blob_sha'], 'full per-file content relation')
        src, dst = c['source_physical_decimal_strings'], c['destination_physical_decimal_strings']
        need(dst == n['physical_decimal_strings'] and len(src) == len(dst) == 6 and
             all(type(v) is str and re.fullmatch(r'0|[1-9][0-9]*', v) for v in src+dst), 'exact decimal-string identities')
        need(src[:2] != dst[:2] and src[2] == dst[2] and int(src[3]) == int(dst[3]) == o['bytes'], 'distinct physical copy and same mode/length')
        need([str(o['physical'][k]) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')] ==
             [src[i] for i in (0,1,3,4,5)], 'source identity from original full raw manifest')
        total += o['bytes']
    need(total == census['bytes'] == 794430212, 'complete site byte count')
    result = {'schema':'heptatorch.fixed-torch215.complete-copy-records.independent-inverse.v1',
              'status':'PASS_COMPLETE_RECORDS_INVERSE_AND15400_CONTENT_IDENTITY_JOINS',
              'index':pin(raw_index),'archive':pin(archive),'parts':part_rows,'members':member_rows,
              'restored_record_files':12,'whole_manifest_and_census_population':15400,
              'site_content_bytes':total,'old_manifest':pin(bodies['original-site/INSTALLED_SITE_MANIFEST.json']),
              'new_manifest':pin(bodies['new-local-site/LOCALIZED_SITE_MANIFEST.json']),
              'full_census':pin(census_raw),'all_original_ns_and_identities_preserved_as_raw_or_decimal_strings':True,
              'site_payload_recreated':False,'site_files_reread_by_this_inverse':False,
              'original_localizer_whole_site_readback_is_separate_evidence':True,
              'Torch_executed':False,'native_executed':False,'source_VM_executed':False,
              'elapsed_seconds':time.monotonic()-started}
    raw = (json.dumps(result, sort_keys=True, indent=2)+'\n').encode()
    (a.output/'REPORT.json').write_bytes(raw)
    print(json.dumps({'status':result['status'],'report':pin(raw),'site_files':15400,'site_bytes':total}))

if __name__ == '__main__':
    main()
