"""Read the real complete original view pure report and its physical field."""
import hashlib,json,stat
from pathlib import Path
SHA='3e424535d5d498bd03c95fbd4f58f7f587110de3bb5326e43a699a24643d1671'
BYTES=10194655
def need(x,m):
    if not x:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(profile,inputs,native_raw,physical):
    path=Path(profile.config['execution_directory'])/'pure/report.json'
    raw=inputs.bind(path,SHA);need(identity(raw)==dict(bytes=BYTES,sha256=SHA),'entire original mandatory-view pure report')
    saved=json.loads(raw)
    need(saved['schema']=='heptatorch.f64-view.unified2662.complete-raw-replay.v1' and saved['status']=='PASS_COMPLETE_F64_VIEW1124_RAW_REPLAY'
        and saved['numerical_qualified'] is True and saved['native_executed'] is False and saved['Torch_executed'] is False
        and saved['native_report']==identity(native_raw) and saved['physical']==physical,'new complete1124 replay equals the exact original saved physical result')
    need(saved['complete_build_after']==profile.complete and saved['complete_files_rechecked']==len(saved['inputs']),'same complete paired build and saved pure input population')
    for name,pin in saved['inputs'].items():
        if name not in inputs.records:
            body=inputs.bind(name,pin['sha256']);need(identity(body)=={k:pin[k] for k in ('bytes','sha256')} and stat.S_IMODE(Path(name).stat().st_mode)==pin['mode'],'additional complete saved pure input')
        need(inputs.records[name]==pin,'all original pure records equal actual current inputs')
    return raw
