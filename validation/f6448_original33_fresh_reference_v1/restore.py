"""Restore all whole fresh original33 reference evidence and verify its scope."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
MANIFEST_SHA='b72cf9c43276ec193dbd7f923254fe4ae666d03efdd795aeec50d5fd484610d6'
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def restore(source,output):
    source=Path(source).resolve(strict=True);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=(source/'manifest.json').read_bytes();need(identity(raw)['sha256']==MANIFEST_SHA,'complete immutable manifest');manifest=json.loads(raw)
    need(manifest['schema']=='heptatorch.original33.fresh-reference.complete-archive.v1' and manifest['files']==197,'entire new reference file population')
    packed=(source/'complete.tar.xz').read_bytes();need(identity(packed)==manifest['archive'],'whole compressed archive identity')
    decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(packed,max_length=manifest['payload_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete XZ stream and physical EOF');seen=set()
    with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as archive:
        for member in archive:
            name=PurePosixPath(member.name);need(member.isfile() and not name.is_absolute() and '..' not in name.parts and str(name)==member.name and member.name not in seen and member.name in manifest['inventory'],'every ordinary unique named archive member')
            raw=archive.extractfile(member).read();pin=manifest['inventory'][member.name]
            need(dict(**identity(raw),mode=member.mode)==pin and member.size==len(raw),'all original member bytes and modes')
            path=output.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw)
            path.chmod(member.mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==member.mode,'whole actual restored bytes and mode');seen.add(member.name)
    need(seen==set(manifest['inventory']) and len(seen)==197,'no omitted or extra fresh reference files')
    collector=json.loads((output/'actual-v1/report.json').read_bytes());reference=json.loads((output/'actual-v1/reference/report.json').read_bytes());pure=json.loads((output/'pure-v1/report.json').read_bytes())
    need(collector['status']=='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY' and pure['status']=='PASS_COMPLETE_FRESH_ORIGINAL33_REFERENCE_RAW_READBACK','actual collection and independent complete pure readback')
    need(reference['status']=='OBSERVED' and reference['torch_executed'] and not reference['native_executed'] and len(reference['groups'])==33 and len(reference['boundary_cases'])==12 and not reference['failures'],'all actual original33+12 observations')
    need(pure['numerical_groups']==33 and pure['boundary_cases']==12 and pure['input_values']==1798174 and pure['complete_evidence_files']==194 and pure['complete_bound_inputs']==17809,'whole original pure scope')
    need(not collector['historical_reference_modified'] and not collector['historical_argv_or_Python_entity_inferred'] and not pure['historical_missing_argv_or_Python_reconstructed'],'historical evidence gap not rewritten')
    need(pure['new_reference_external_actual_process_custody'] and not pure['new_reference_report_has_embedded_PID_or_argv'] and not pure['original_Reference_code_modified'],'explicit new external custody with unchanged original Reference code')
    return dict(status='PASS_ALL197_COMPLETE_FRESH_REFERENCE_FILES_RESTORED',files=197,payload_bytes=manifest['payload_bytes'],archive=manifest['archive'],reference_report=identity((output/'actual-v1/reference/report.json').read_bytes()),pure_report=identity((output/'pure-v1/report.json').read_bytes()),original_groups=33,original_boundary_cases=12,original_values=1798174,all_modes_and_bytes_restored=True,native_qualification_claimed=False,historical_gap_reconstructed=False,full_project_status='HOLD')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=restore(a.source,a.output);print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
