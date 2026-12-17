#!/usr/bin/env python3
"""Build an independent finite-test reference prefix from pinned original bytes.

This is not the complete17467 private-environment admission or Generator gate.
The complete original range and member decoders are imported unchanged.
"""
import gzip,hashlib,importlib.util,json,os,stat,sys,time,traceback,zipfile,zlib
from pathlib import Path
BASE=Path(__file__).resolve().parent
FIXED=BASE/'producer-originals/source/fixed_torch_ci_v2'
spec=importlib.util.spec_from_file_location('selected_reference_original_restore',FIXED/'restore.py')
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
c=original.common;need=c.need;P=original.PINS
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated reference materializer')
    out=BASE/'selected-reference-v2';out.mkdir(exist_ok=False)
    producer_inputs=c.source_manifest(FIXED,'39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46')
    producer_inputs[str(Path(__file__).resolve())]=c.identity(Path(__file__).resolve())
    started=time.monotonic();parts={};artifacts=[];extracted={}
    for a in P['artifacts']:
        src=BASE/'official-inputs'/(str(a['id'])+'.zip')
        need(c.simple(c.identity(src))==c.simple(a),'complete official Library ZIP fixed bytes')
        producer_inputs[str(src)]=c.identity(src)
        target=out/'official-extracted'/str(a['id'])
        members=original.unzip_complete(src,target)
        artifacts.append(dict(artifact=a,members=members));extracted[a['id']]=target
        if a['kind']=='part':
            need({r['name']for r in members}=={a['member'],P['split_manifest_member']},'all and only original part and manifest')
            path=target/a['member']
            need(c.simple(c.identity(path))==dict(bytes=a['member_bytes'],sha256=a['member_sha256']),'entire original part')
            parts[a['index']]=path
    records=extracted[16999585935]
    split_raw=c.read(records/P['split_manifest_member']);split=json.loads(split_raw)
    need(split['status']=='PASS_ALL_ORIGINAL_ZIP_BYTES_PRESERVED' and split['original_bytes']==P['original']['bytes']
         and split['original_sha256']==P['original']['sha256'] and split['joined_full_sha256_verified'] is True,
         'complete recorded original archive lineage')
    for a in P['artifacts']:
        if a['kind']=='part':
            need(c.read(extracted[a['id']]/P['split_manifest_member'])==split_raw,'same entire split manifest')
            need(split['parts'][a['index']]==dict(filename=a['member'],bytes=a['member_bytes'],sha256=a['member_sha256']),'entire raw part lineage')
    ledger=records/P['ledger']['member'];need(c.simple(c.identity(ledger))==c.simple(P['ledger']),'whole original member ledger')
    rows={};last=-1
    with gzip.open(ledger,'rb') as stream:
        for line in stream:
            row=json.loads(line);c.safe(row['name'].rstrip('/'))
            need(row['name']not in rows and row['header_offset']>last,'entire unique ordered member ledger')
            rows[row['name']]=row;last=row['header_offset']
    need(len(rows)==P['ledger']['members'] and sum(r['bytes']for r in rows.values())==split['full_original_member_readback']['complete_expanded_bytes'],'whole original ledger population')
    marker=P['private']['member_prefix'];private={n[len(marker):]:r for n,r in rows.items()if n.startswith(marker)and not r['directory']}
    need(len(private)==17467 and sum(r['bytes']for r in private.values())==1143467578,'entire original private file census used for selection')
    prefix=out/'prefix';prefix.mkdir()
    ranges=original.OriginalRanges(parts);wheel_name=P['wheel']['file'];wheel_path=prefix/wheel_name
    proofs={wheel_name:original.extract_original(ranges,private[wheel_name],wheel_path)}
    need(c.simple(c.identity(wheel_path))==c.simple(P['wheel']),'whole fixed official Torch wheel')
    selected={wheel_name};supplied_all={wheel_name};omitted=[];wheel_checks=[]
    with zipfile.ZipFile(wheel_path)as wheel:
        members=wheel.infolist();files=[m for m in members if not m.is_dir()]
        need(len(members)==13337 and len(files)==12568 and len({m.filename for m in members})==len(members),'whole official wheel membership')
        for member in files:
            c.safe(member.filename)
            if member.filename==P['wheel']['record_member']:
                # The actual installer RECORD is separately restored from original CI.
                raw=wheel.read(member);wheel_checks.append(dict(name=member.filename,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),installed=False));continue
            relative='lib/python3.12/site-packages/'+member.filename
            wanted=private[relative];supplied_all.add(relative)
            select=not member.filename.startswith('torch/include/')
            target=prefix/relative
            if select:target.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();size=crc=0
            output=target.open('xb')if select else None
            try:
                with wheel.open(member)as stream:
                    while block:=stream.read(1<<20):
                        h.update(block);size+=len(block);crc=zlib.crc32(block,crc)
                        if output is not None:output.write(block)
            finally:
                if output is not None:output.close()
            need(size==member.file_size==wanted['bytes']and h.hexdigest()==wanted['sha256']and crc&0xffffffff==member.CRC,'every complete wheel member including omitted headers')
            wheel_checks.append(dict(name=member.filename,bytes=size,sha256=h.hexdigest(),crc32='%08x'%member.CRC,installed=select))
            if select:
                target.chmod((wanted['external_attr']>>16)&0o7777)
                need(c.simple(c.identity(target))==c.simple(wanted),'whole installed selected official member reread')
                selected.add(relative)
            else:omitted.append(relative)
    rest=sorted(set(private)-supplied_all)
    need(len(rest)==4899,'complete original non-wheel dependency population')
    for name in rest:
        proofs[name]=original.extract_original(ranges,private[name],prefix/c.safe(name));selected.add(name)
    actual=c.physical_files(prefix);need(set(actual)==selected,'all and only explicitly selected runtime and dependency files')
    installed={}
    for name,path in actual.items():
        observed=c.identity(path);wanted=private[name]
        need(c.simple(observed)==c.simple(wanted)and observed['mode']==((wanted['external_attr']>>16)&0o7777)and observed['nlink']==1,'entire selected installation stable exact bytes and mode')
        installed[name]=observed
    c.unchanged(producer_inputs)
    for name,data in [('installed-selected-files.json',installed),('original-member-proofs.json',proofs),('whole-wheel-checks.json',wheel_checks),('official-artifact-proofs.json',artifacts),('source-inputs.json',producer_inputs)]:c.save(out/name,data)
    report=dict(status='PASS_INDEPENDENT_SELECTED_REFERENCE_MATERIALIZATION',
        prefix=str(prefix),python=str(prefix/'bin/python3.12'),actual_process=dict(pid=os.getpid(),argv=sys.orig_argv),
        files=len(installed),logical_bytes=sum(r['bytes']for r in installed.values()),omitted_original_files=omitted,
        complete_original_range_decoders_unchanged=True,every_official_wheel_member_checked=True,
        producer_and_official_archives_unchanged=True,elapsed_seconds=time.monotonic()-started,
        complete_fixed_private_environment_verified=False,complete_original96_gate_replaced=False,
        Generator_gate_executed=False,Torch_executed=False,native_executed=False,
        qualification='Independent finite-test prefix; only collector three-loaded-member checks may be claimed after actual execution.')
    c.save(out/'materialization.json',report)
    print(json.dumps({k:v for k,v in report.items()if k!='omitted_original_files'}),flush=True)
if __name__=='__main__':
    try:main()
    except BaseException:
        p=BASE/'selected-reference-v2';p.mkdir(exist_ok=True)
        (p/'failure.json').write_text(json.dumps(dict(status='FAIL_SELECTED_REFERENCE_MATERIALIZATION',traceback=traceback.format_exc()),indent=2)+'\n')
        raise
