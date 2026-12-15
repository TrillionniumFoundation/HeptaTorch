#!/usr/bin/env python3
"""Explicit full-module derivation of independent main2296 SOURCE and two42 cold gates."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import pprint
import re

ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
CTX=json.loads((ROOT/'context.json').read_text())
OLD='tools/ci/typed_saved_adleaf60001_cold_v1'
NEW='tools/ci/typed_saved_adleaf60001_main2296_cold_v1'
PRODUCT='tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1'
MASTER=json.loads((ROOT/'cold-master.json').read_text())
INVERSES={}

def identity(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

def literal(t,name):
    tree=ast.parse(t)
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(name)

def function_spans(t):
    nodes=[n for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    lines=t.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in nodes}

def replace_all(t,a,b,count=None):
    observed=t.count(a)
    if count is not None:assert observed==count,(a,observed,count)
    else:assert observed>0,a
    return t.replace(a,b)

def save_derived(name,t,before):
    path=REPO/NEW/name;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_text()==t,str(path)
    else:path.write_text(t)
    lines=list(difflib.ndiff(before.splitlines(keepends=True),t.splitlines(keepends=True)))
    assert ''.join(difflib.restore(lines,1))==before and ''.join(difflib.restore(lines,2))==t
    oldf,newf=function_spans(before),function_spans(t)
    INVERSES[name]=dict(before=before,after=t,before_pin=identity(before),after_pin=identity(t),
       full_ndiff=lines,unchanged_functions=[n for n in oldf if n in newf and oldf[n]==newf[n]],
       changed_functions=[n for n in oldf if n in newf and oldf[n]!=newf[n]],
       added_functions=[n for n in newf if n not in oldf])
    return identity(t)

RECOVERY=r'''def assemble_archive(repository, admit):
    """Bind all original carrier parts and reconstruct the exact original xz bytes."""
    encoded_parts, offset = [], 0
    for row in ARCHIVE_PARTS:
        need(row['offset'] == offset, 'original contiguous carrier offsets')
        raw = admit(repository / row['path'], FIXED[row['path']])
        encoded_parts.append(raw)
        offset += len(raw)
    encoded = b''.join(encoded_parts)
    need(pin(encoded) == ENCODED_PIN, 'whole original encoded archive')
    raw = base64.b64decode(encoded, validate=True)
    need(pin(raw) == ARCHIVE_PIN, 'whole original compressed archive')
    return raw


def recover_tools(archive_raw, output):
    """Read the complete fixed archive and materialize only two exact original tools."""
    need(pin(archive_raw) == ARCHIVE_PIN, 'whole original archive before any decompression')
    manifest_raw, _ = read(HERE / 'original-cold-member-manifest.json', MANIFEST_PIN)
    manifest = json.loads(manifest_raw)
    expected_members = manifest['members']
    need(manifest['files'] == ARCHIVE_MEMBERS
         and manifest['bytes'] == ARCHIVE_TOTAL_PAYLOAD_BYTES
         and len(expected_members) == ARCHIVE_MEMBERS
         and {k: manifest['archive'][k] for k in ARCHIVE_PIN} == ARCHIVE_PIN,
         'independently fixed complete original member manifest')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=ARCHIVE_DECODER_MEMORY)
    tar_raw = decoder.decompress(archive_raw, max_length=ARCHIVE_DECOMPRESSED_LIMIT + 1)
    need(len(tar_raw) <= ARCHIVE_DECOMPRESSED_LIMIT and decoder.eof
         and not decoder.unused_data, 'hard total decompression cap before tar header parsing and one full xz stream')
    rows, names, selected, selected_rows, total = [], set(), {}, {}, 0
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            need(member.isfile() and not member.issym() and not member.islnk()
                 and not path.is_absolute() and '..' not in path.parts
                 and str(path) == member.name and member.name not in names
                 and member.name in expected_members and len(rows) < ARCHIVE_MEMBERS,
                 ('one fixed ordinary archive member', member.name))
            expected = expected_members[member.name]
            need(member.size == expected['bytes'] and member.mode == expected['mode']
                 and 0 <= member.size <= ARCHIVE_TOTAL_PAYLOAD_BYTES - total,
                 ('complete fixed size and mode before member read', member.name))
            names.add(member.name)
            selected_name = TOOL_MEMBERS.get(member.name)
            chunks = [] if selected_name is not None else None
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0')
            count=0
            stream=archive.extractfile(member)
            need(stream is not None, 'ordinary complete member stream')
            with stream:
                while True:
                    chunk=stream.read(1 << 20)
                    if not chunk:break
                    count+=len(chunk)
                    need(count<=member.size, 'fixed member byte boundary')
                    h.update(chunk);g.update(chunk)
                    if chunks is not None:chunks.append(chunk)
            row=dict(name=member.name,bytes=count,sha256=h.hexdigest(),
                     git_blob_sha1=g.hexdigest(),mode=member.mode)
            need(count==member.size and all(row[k]==expected[k]
                 for k in ('bytes','sha256','git_blob_sha1','mode')),
                 ('entire original member through EOF',member.name))
            rows.append(row);total+=count
            if selected_name is not None:
                need(selected_name not in selected, 'one exact selected tool path')
                selected[selected_name]=b''.join(chunks)
                need(all(pin(selected[selected_name])[k]==TOOL_PINS[selected_name][k]
                         for k in ('bytes','sha256')), 'complete selected compiler/linker')
                selected_rows[selected_name]=row
        tail=tar_raw[archive.offset:]
        need(not tail.strip(b'\0'), 'all original tar suffix padding is zero')
    need(names==set(expected_members) and len(rows)==ARCHIVE_MEMBERS
         and total==ARCHIVE_TOTAL_PAYLOAD_BYTES and set(selected)==set(TOOL_PINS),
         'entire original213-member inventory and both selected tools')
    tools_directory=output/'tools';tools_directory.mkdir(exist_ok=False)
    tool_records={}
    for name,raw in selected.items():
        tool_records[name]=write_new(tools_directory/name,raw,0o500)
    manifest_record=write_new(output/'original-archive-member-manifest.json',manifest_raw)
    census_record=dump_new(output/'archive-census.json',dict(archive=ARCHIVE_PIN,
        decompressed_bytes=len(tar_raw),member_count=len(rows),payload_bytes=total,members=rows))
    proof=dict(schema='heptatorch.main2296.pinned-tool-discovery.v1',
        archive=ARCHIVE_PIN,original_carrier_parts=ARCHIVE_PARTS,
        complete_members=len(rows),complete_payload_bytes=total,
        decompressed_bytes=len(tar_raw),decompression_limit=ARCHIVE_DECOMPRESSED_LIMIT,
        decoder_memory_limit=ARCHIVE_DECODER_MEMORY,
        matched_tool_members=selected_rows,selected_tool_records=tool_records,
        external_fixed_member_manifest=True,archive_manifest_output=manifest_record,
        historical_member_physical_metadata_is_not_current_output_metadata=True,
        member_census=census_record,every_member_completely_read=True,
        written_executables=sorted(tool_records),historical_heptatorch_extracted=False,
        historical_heptatorch_executed=False,toolchain_bootstrapped=False)
    proof_record=dump_new(output/'toolchain-discovery.json',proof)
    return tool_records,proof,proof_record


'''

old=(ROOT/'parent-files'/OLD/'build.py').read_text()
old_funcs=function_spans(old)
imports=old[old.index('import argparse'):old.index('HERE = ')]
imports=imports.replace('import argparse\n','import argparse\nimport base64\nimport lzma\n')
constants=dict(PARENT=NEW+'/fixed-parent2275.hepta',PARENT_PIN=CTX['constants']['pp'],
    CANDIDATE=PRODUCT+'/aggregate.hepta',CANDIDATE_PIN=CTX['constants']['cp'],
    CHANGED=CTX['constants']['changed'],SOURCE_CONTRACT=NEW+'/source-contract.json',
    SOURCE_INVERSE=NEW+'/whole-inverse.json',PARTITION_PREDICTION=NEW+'/expected-partition.json',
    SAVED_INVERSE=PRODUCT+'/whole-inverse.json',SAVED_FORMAT=CTX['constants']['format'],
    FIXED_MAIN=CTX['constants']['format']['main'],PRODUCT=PRODUCT,COMPOSER=PRODUCT+'/compose.py',
    INDEPENDENT_SAVED='tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta',
    HEADER_REBINDING=json.loads((REPO/NEW/'source-contract.json').read_text())['exact_header_rebindings'],
    EXTERNALS=literal(old,'EXTERNALS'),FIXED=CTX['fixed'],ARCHIVE_PIN=MASTER['archive'],
    ENCODED_PIN=MASTER['encoded'],ARCHIVE_PARTS=CTX['parts'],
    MANIFEST_PIN=CTX['file_pins'][NEW+'/original-cold-member-manifest.json'],
    ARCHIVE_MEMBERS=213,ARCHIVE_TOTAL_PAYLOAD_BYTES=70763569,
    ARCHIVE_DECOMPRESSED_LIMIT=128<<20,ARCHIVE_DECODER_MEMORY=64<<20,
    TOOL_MEMBERS={'own-cold-v1/native/toolchain/stack-module-compiler':'stack-module-compiler',
                  'own-cold-v1/native/toolchain/stack-linker-session':'generator-session-linker-image16'},
    TOOL_PINS={'stack-module-compiler':dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
               'generator-session-linker-image16':dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')},
    PROFILE='saved_adleaf60001_main2296_v1',MANIFEST_NAME='saved-adleaf60001-main7fbd-weight2296',
    PROCESS_LIMITS=dict(address_space_bytes=1536<<20,cpu_seconds_per_process=900,
                       individual_file_bytes=64<<20,minimum_available_bytes=512<<20,image_bytes=16<<20),
    BACKEND_LIMITS=dict(source_bytes=1048576,object_bytes=1048576,functions=256,
        blocks=2560,blocks_per_function=256,instructions=8192,parameters=16,results=3,
        objects=64,link_bytes=33554432,image_bytes=16777216,stack_path_bytes=8384512,
        stack_bytes=8388608,stack_reserve_bytes=4096),
    FIXED_BASE=literal(old,'FIXED_BASE'),ARTIFACT_READER=NEW+'/artifacts42.py')
header='#!/usr/bin/env python3\n\"\"\"Independent fixed-main2296 SOURCE and complete42-unit cold build.\n\nThe2275 parent is independently fixed;2271 whole bodies remain unchanged.\nAll132 artifacts and both full tool streams are bound; no resulting ELF execution.\n\"\"\"\n'+imports
header+='HERE = Path(__file__).resolve().parent\n'
for name,value in constants.items():
    header+=name+' = '+pprint.pformat(value,sort_dicts=True,width=110)+'\n'
header+='\n'

def translated(t):
    t=t.replace(OLD,NEW).replace('typed_saved_adleaf60001_v1','saved_adleaf60001_main2296_v1')
    t=t.replace('heptatorch.typed-saved-adleaf60001.','heptatorch.typed-saved-adleaf60001-main2296.')
    values={'2136':'2296','23371':'24620','92811':'99869','2111':'2271',
            '39':'42','37':'40','40':'43','123':'132','80':'86'}
    t=re.sub(r'\b(?:'+ '|'.join(values)+r')\b',lambda m:values[m[0]],t)
    for a,b in [('new2136','new2296'),('derived2136','derived2296'),('complete2136','complete2296'),
                ('all123','all132'),('original123','original132'),('actual123','actual132'),
                ('full-original123','full-original132'),('all39','all42'),('full39','full42'),
                ('own39','own42'),('complete39','complete42')]:t=t.replace(a,b)
    return t

generic=old[old.index('def need('):old.index('def verify_source(')]
verify=(ROOT/'verify-source-template.py').read_text().rstrip()+'\n\n'
bind=old[old.index('def bind_process('):old.index('def validate_new_build(')]
validate=old[old.index('def validate_new_build('):old.index('def main(')]
validate=replace_all(validate,"report['profile'] == PROFILE","report['profile'] == MANIFEST_NAME",1)
validate=replace_all(validate,"manifest['name'] == PROFILE","manifest['name'] == MANIFEST_NAME",1)
validate=replace_all(validate,"generator-session-linker32","generator-session-linker-image16")
validate=replace_all(validate,"str(repository / 'tools/current_runtime/linker_input32_v1/portable.py'),",
    "str(repository / 'tools/current_runtime/linker_input32_v1/portable.py'),\n        str(repository / 'tools/current_runtime/linker_image16_v1/portable.py'),\n        str(repository / 'tools/current_runtime/linker_image16_v1/native-lock.json'),",1)
validate=replace_all(validate,'len(expected_inputs) == 45','len(expected_inputs) == 50',1)
validate=replace_all(validate,'complete 45-input','complete 50-input',1)
validate=translated(validate)
needle="    stack = report['stack']\n"
replacement="""    image16 = load_pinned(repository / 'tools/current_runtime/linker_image16_v1/portable.py',
        FIXED['tools/current_runtime/linker_image16_v1/portable.py'], 'main2296_complete_image16_builder_inverse')
    _, image16_proof, lock_raw = image16.derive()
    need(report['linker_image16_derivation'] == image16_proof
         and pin(lock_raw) == FIXED['tools/current_runtime/linker_image16_v1/native-lock.json'],
         'complete fixed main image16 wrapper inverse and original lock')
    stack = report['stack']
"""
validate=replace_all(validate,needle,replacement,1)
main=old[old.index('def main('):]
main=replace_all(main,"archive_raw = admit(repository / ARCHIVE, ARCHIVE_PIN)","archive_raw = assemble_archive(repository, admit)",1)
main=replace_all(main,"archive_proof['embedded_manifest_output']","archive_proof['archive_manifest_output']",1)
main=replace_all(main,"'--name', PROFILE, '--prefix', PROFILE","'--name', MANIFEST_NAME, '--prefix', PROFILE",1)
main=replace_all(main,"manifest['name'] == PROFILE","manifest['name'] == MANIFEST_NAME",1)
main=replace_all(main,"repository / 'tools/current_runtime/linker_input32_v1/portable.py'","repository / 'tools/current_runtime/linker_image16_v1/portable.py'",1)
main=replace_all(main,'generator-session-linker32','generator-session-linker-image16',1)
main=translated(main)
build=header+generic+verify+RECOVERY+bind+validate+main
build_pin=save_derived('build.py',build,old)
new_functions=function_spans(build)
assert all(old_funcs[n]==new_functions[n] for n in ['need','pin','signature','read','canonical_file','write_new','json_bytes','dump_new','load_pinned','bind_process'])

old_source=(ROOT/'parent-files'/OLD/'source.py').read_text()
source=old_source
source=replace_all(source,'len(output_records) == 42','len(output_records) == 45',1)
source=replace_all(source,"'--name', build.PROFILE, '--prefix', build.PROFILE","'--name', build.MANIFEST_NAME, '--prefix', build.PROFILE",1)
source=translated(source)
source=re.sub(r'^BUILD_PIN = .*$', 'BUILD_PIN = '+repr(build_pin),source,flags=re.M)
source=source.replace('and38 planned source units','and42 planned source units').replace('and38 bodies','and42 bodies')
source_pin=save_derived('source.py',source,old_source)

old_pair=(ROOT/'parent-files'/OLD/'pair.py').read_text()
pair=old_pair
pair=replace_all(pair,"'--name', build.PROFILE, '--prefix', build.PROFILE","'--name', build.MANIFEST_NAME, '--prefix', build.PROFILE",1)
pair=replace_all(pair,'observe(repository / build.ARCHIVE, build.ARCHIVE_PIN)',
    'build.assemble_archive(repository, lambda path, expected: observe(path, expected)[0])',1)
pair=replace_all(pair,'repository / BUILD, repository / build.PARENT, repository / build.CANDIDATE,\n                repository / build.ARCHIVE}',
    'repository / BUILD, repository / build.PARENT, repository / build.CANDIDATE}',1)
for a,b in [('len(source_input_paths) == 47','len(source_input_paths) == 49'),
            ('all47 explicit','all49 explicit'),('len(source_generated) == 45','len(source_generated) == 48'),
            ('all45 generated','all48 generated'),("len(source_report['complete_output_inventory']) == 48","len(source_report['complete_output_inventory']) == 51"),
            ('all48 pre-report','all51 pre-report'),('len(input_paths) == 89','len(input_paths) == 93'),
            ('all89 independently','all93 independently'),('embedded-archive-member-manifest.json','original-archive-member-manifest.json'),
            ('generator-session-linker32','generator-session-linker-image16'),
            ('tools/current_runtime/linker_input32_v1/portable.py','tools/current_runtime/linker_image16_v1/portable.py')]:
    pair=replace_all(pair,a,b)
pair=translated(pair)
pair=re.sub(r'^BUILD_PIN = .*$', 'BUILD_PIN = '+repr(build_pin),pair,flags=re.M)
pair=re.sub(r'^SOURCE_PIN = .*$', 'SOURCE_PIN = '+repr(source_pin),pair,flags=re.M)
pair_pin=save_derived('pair.py',pair,old_pair)
for name,body in [('source.py',source),('pair.py',pair)]:
    oldbody=(ROOT/'parent-files'/OLD/name).read_text()
    assert all(function_spans(oldbody)[n]==function_spans(body)[n] for n in ['need','pin','signature','read','canonical_file','write_new','json_bytes','dump_new','load_pinned'])
out=ROOT/'generated-module-inverses.json'
payload=json.dumps(dict(schema='heptatorch.main2296.formal-module-derivation.v1',modules=INVERSES,
    fixed_counts=CTX['counts'],future_stages={k:None for k in ['SOURCE','cold_first','cold_second','pair','ELF','native20','official20','comparison']}),sort_keys=True,indent=2)+'\n'
if out.exists():assert out.read_text()==payload
else:out.write_text(payload)
print(json.dumps(dict(status='PASS_SOURCE_GENERATION_ONLY',build=build_pin,source=source_pin,pair=pair_pin,
    inverse=identity(payload),counts=CTX['counts'],unchanged_generic_helpers=10),sort_keys=True))

