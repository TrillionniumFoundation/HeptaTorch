#!/usr/bin/env python3
"""Create new physical inputs and actually cold-build the unchanged 2831 HIA source."""
import base64, hashlib, importlib.util, json, os, shutil, stat, subprocess, sys, time
from pathlib import Path
BASE=Path("/data/heptatorch-view2831-c10d")
OLD=BASE/"original-cold"
REPO=BASE/"HeptaTorch"
REFERENCE_REPO=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/HeptaTorch")
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
GATE_BASE64="IyEvdXNyL2Jpbi9lbnYgcHl0aG9uMwoiIiJCaW5kIGFuZCBjb21wYXJlIGJvdGggYWN0dWFsIDU0LXVuaXQgY29sZCBidWlsZHMsIGluY2x1ZGluZyBhbGwgZXh0ZXJuYWwgaW5wdXRzLiIiIgppbXBvcnQgYXJncGFyc2UKaW1wb3J0IGhhc2hsaWIKaW1wb3J0IGltcG9ydGxpYi51dGlsCmltcG9ydCBqc29uCmZyb20gcGF0aGxpYiBpbXBvcnQgUGF0aAppbXBvcnQgc3lzCgpTT1VSQ0U9J2I3ZDVmM2Y3OTk2YjY3ODRkMmEwY2VhZWEzZGFhM2UwMDU3MzRlZTY3MmUwYmUwMzNjNjFmZmEzOWQwNWE5NjMnCk5BVElWRT0nYWRjMDI4MzRhYTYwYTU0MDJmYTIzYzJmZGVhNzMzODliNWIxYjBiMWJhYjA0YmMzOThhMGVkOTc1NjdiY2YxNScKUFJPRklMRT1kaWN0KGZ1bmN0aW9ucz0yODMxLHVuaXRzPTU0LHByZWZpeD0naGlhdHlwZWRzZWVkMjgzMScsc291cmNlPVNPVVJDRSxuYXRpdmU9TkFUSVZFLAogICAgICAgICAgICAgbGlua2VyPSc2M2NjYzg0N2Y5ZTBhZTYxZjI2NDI5MjJkODAyM2UzZTc1ZDcxYWU1YTM3ZDY2ZDdhOTk0ZWUwMDk5NDdmYzY4JykKCmRlZiBuZWVkKHZhbHVlLG1lc3NhZ2UpOgogICAgaWYgbm90IHZhbHVlOnJhaXNlIFZhbHVlRXJyb3IobWVzc2FnZSkKCmRlZiBwaW4ocGF0aCk6CiAgICBiPVBhdGgocGF0aCkucmVhZF9ieXRlcygpCiAgICByZXR1cm4gZGljdChieXRlcz1sZW4oYiksc2hhMjU2PWhhc2hsaWIuc2hhMjU2KGIpLmhleGRpZ2VzdCgpKQoKZGVmIGxvYWQocGF0aCxuYW1lKToKICAgIGJlZm9yZT1waW4ocGF0aCkKICAgIHNwZWM9aW1wb3J0bGliLnV0aWwuc3BlY19mcm9tX2ZpbGVfbG9jYXRpb24obmFtZSxwYXRoKQogICAgbW9kdWxlPWltcG9ydGxpYi51dGlsLm1vZHVsZV9mcm9tX3NwZWMoc3BlYyk7c3BlYy5sb2FkZXIuZXhlY19tb2R1bGUobW9kdWxlKQogICAgbmVlZChwaW4ocGF0aCk9PWJlZm9yZSwnY29tcGxldGUgaW1wb3J0ZWQgc291cmNlIHVuY2hhbmdlZCcpCiAgICByZXR1cm4gbW9kdWxlCgpkZWYgdG9wX2JpbmRpbmcocm9vdCk6CiAgICBvcmlnaW5hbD0ocm9vdC8nYnVpbGQuanNvbicpLnJlYWRfYnl0ZXMoKTt0b3A9anNvbi5sb2FkcyhvcmlnaW5hbCkKICAgIG5lZWQodG9wWydzdGF0dXMnXT09J1BBU1NfQ09NUExFVEVfTkFUSVZFX0JVSUxEX09OTFknIGFuZCB0b3BbJ2Z1bmN0aW9ucyddPT0yODMxCiAgICAgICAgIGFuZCB0b3BbJ3VuaXRzJ109PTU0IGFuZCB0b3BbJ25hdGl2ZV9wcm9jZXNzZXMnXT09NTUKICAgICAgICAgYW5kIHRvcFsnb2JqZWN0c19yZXVzZWQnXSBpcyBGYWxzZSBhbmQgdG9wWydhbGxfaW5wdXRzX3VuY2hhbmdlZCddIGlzIFRydWUsCiAgICAgICAgICdlbnRpcmUgYWN0dWFsIDU0LXVuaXQgY29sZCBidWlsZCcpCiAgICBmb3Iga2V5LHBhdGggaW4gWygnc291cmNlJyxyb290LydhZ2dyZWdhdGUuaGVwdGEnKSwoJ25hdGl2ZScscm9vdC8nbmF0aXZlL2hlcHRhdG9yY2gnKSwKICAgICAgICAgICAgICAgICAgICAgKCdzb3VyY2VfYWRtaXNzaW9uJyxyb290Lydzb3VyY2UtYWRtaXNzaW9uLmpzb24nKSwoJ25hdGl2ZV9idWlsZCcscm9vdC8nbmF0aXZlL2J1aWxkLmpzb24nKV06CiAgICAgICAgbmVlZChwaW4ocGF0aCk9PXtrOnRvcFtrZXldW2tdIGZvciBrIGluICgnYnl0ZXMnLCdzaGEyNTYnKX0sJ3dob2xlIHRvcCByZWNlaXB0IGJpbmRpbmc6ICcra2V5KQogICAgYmVmb3JlPWpzb24ubG9hZHMoKHJvb3QvJ2lucHV0cy1iZWZvcmUuanNvbicpLnJlYWRfYnl0ZXMoKSkKICAgIGFmdGVyPWpzb24ubG9hZHMoKHJvb3QvJ2lucHV0cy1hZnRlci5qc29uJykucmVhZF9ieXRlcygpKQogICAgYWN0dWFsPXtwOnBpbihwKSBmb3IgcCBpbiBiZWZvcmV9CiAgICBuZWVkKGxlbihiZWZvcmUpPT0xNCBhbmQgYmVmb3JlPT1hZnRlcj09YWN0dWFsLCdldmVyeSBhY3R1YWwgZXh0ZXJuYWwgaW5wdXQgcmUtcmVhZCcpCiAgICBjb21wb3Nlcj1sb2FkKFBhdGgodG9wWydjb21wb3NlciddWydwYXRoJ10pLCdjb21iaW5lZDI4MzFfcGFpcl9zb3VyY2VfY29tcG9zZXInKQogICAgY29tYmluZWQsYWRtaXNzaW9uPWNvbXBvc2VyLmNvbXBvc2UoUGF0aCh0b3BbJ3BhcmVudCddWydwYXRoJ10pKQogICAgbmVlZChjb21iaW5lZD09KHJvb3QvJ2FnZ3JlZ2F0ZS5oZXB0YScpLnJlYWRfYnl0ZXMoKQogICAgICAgICBhbmQgYWRtaXNzaW9uPT1qc29uLmxvYWRzKChyb290Lydzb3VyY2UtYWRtaXNzaW9uLmpzb24nKS5yZWFkX2J5dGVzKCkpCiAgICAgICAgIGFuZCBhZG1pc3Npb25bJ2NvbXBsZXRlX3BhcmVudF9zb3VyY2VfaW52ZXJzZSddIGlzIFRydWUKICAgICAgICAgYW5kIGFkbWlzc2lvblsnY29tcGxldGVfc2Vjb25kX3BhcmVudF9zb3VyY2VfaW52ZXJzZSddIGlzIFRydWUKICAgICAgICAgYW5kIGFkbWlzc2lvblsnY29tcGxldGVfY29tbW9uX2FuY2VzdG9yX3NvdXJjZV9pbnZlcnNlJ10gaXMgVHJ1ZSwKICAgICAgICAgJ2JvdGggY29tcGxldGUgcGFyZW50IGFuZCBjb21tb24gYW5jZXN0b3Igc291cmNlIGludmVyc2VzJykKICAgIG5lZWQobGVuKHRvcFsncHJvY2Vzc2VzJ10pPT0zLCdhbGwgdGhyZWUgYWN0dWFsIG91dGVyIHByb2Nlc3NlcycpCiAgICBmb3IgcHJvY2VzcyxuYW1lIGluIHppcCh0b3BbJ3Byb2Nlc3NlcyddLCgnY29tcG9zZScsJ3BhcnRpdGlvbicsJ2NvbGQtbmF0aXZlJykpOgogICAgICAgIGRpcmVjdG9yeT1yb290Lydwcm9jZXNzZXMnL25hbWUKICAgICAgICBuZWVkKHByb2Nlc3M9PWpzb24ubG9hZHMoKGRpcmVjdG9yeS8ndGVybWluYWwuanNvbicpLnJlYWRfYnl0ZXMoKSkKICAgICAgICAgICAgIGFuZCBwcm9jZXNzWydleGl0X2NvZGUnXT09MCBhbmQgcHJvY2Vzc1snc3Rkb3V0X0VPRiddIGFuZCBwcm9jZXNzWydzdGRlcnJfRU9GJ10KICAgICAgICAgICAgIGFuZCBwcm9jZXNzWyd0aW1lZF9vdXQnXSBpcyBGYWxzZQogICAgICAgICAgICAgYW5kIHByb2Nlc3NbJ3N0ZG91dCddPT1waW4oZGlyZWN0b3J5LydzdGRvdXQnKQogICAgICAgICAgICAgYW5kIHByb2Nlc3NbJ3N0ZGVyciddPT1waW4oZGlyZWN0b3J5LydzdGRlcnInKSBhbmQgcHJvY2Vzc1snc3RkZXJyJ11bJ2J5dGVzJ109PTAsCiAgICAgICAgICAgICAnYWN0dWFsIG91dGVyIGNoaWxkIGFuZCBib3RoIHdob2xlIHN0cmVhbXM6ICcrbmFtZSkKICAgIG5lZWQoKHJvb3QvJ2J1aWxkLmpzb24nKS5yZWFkX2J5dGVzKCk9PW9yaWdpbmFsLCd3aG9sZSB0b3AgcmVjZWlwdCB1bmNoYW5nZWQnKQogICAgcmV0dXJuIGRpY3QodG9wPXBpbihyb290LydidWlsZC5qc29uJyksaW5wdXRzPWFjdHVhbCxzb3VyY2VfYWRtaXNzaW9uPXBpbihyb290Lydzb3VyY2UtYWRtaXNzaW9uLmpzb24nKSkKCmRlZiBtYWluKCk6CiAgICBwPWFyZ3BhcnNlLkFyZ3VtZW50UGFyc2VyKGFsbG93X2FiYnJldj1GYWxzZSkKICAgIGZvciBuYW1lIGluICgnZmlyc3QnLCdzZWNvbmQnLCdyZWFkZXItcm9vdCcsJ291dHB1dCcpOnAuYWRkX2FyZ3VtZW50KCctLScrbmFtZSx0eXBlPVBhdGgscmVxdWlyZWQ9VHJ1ZSkKICAgIGFyZ3M9cC5wYXJzZV9hcmdzKCkKICAgIG5lZWQoX19kZWJ1Z19fIGFuZCBzeXMuZmxhZ3MuaXNvbGF0ZWQgYW5kIHN5cy5mbGFncy5ub19zaXRlIGFuZCBzeXMuZmxhZ3MuZG9udF93cml0ZV9ieXRlY29kZSwKICAgICAgICAgJ1B5dGhvbiAtSSAtUyAtQiB3aXRoIGFzc2VydGlvbnMgZW5hYmxlZCcpCiAgICBmaXJzdD1hcmdzLmZpcnN0LnJlc29sdmUoc3RyaWN0PVRydWUpO3NlY29uZD1hcmdzLnNlY29uZC5yZXNvbHZlKHN0cmljdD1UcnVlKQogICAgcmVhZGVyPWxvYWQoYXJncy5yZWFkZXJfcm9vdC8ndG9vbHMvY3VycmVudF9ydW50aW1lL2xpbmtlcl9pbWFnZTE2X3YxL2FwcGxpY2F0aW9uX3JlYWRlci5weScsJ3BhaXIyODMxX29yaWdpbmFsX3JlYWRlcicpCiAgICByZWFkZXIuUFJPRklMRVNbJ2NvbWJpbmVkMjgzMSddPVBST0ZJTEUuY29weSgpCiAgICBiZWZvcmU9W3RvcF9iaW5kaW5nKGZpcnN0KSx0b3BfYmluZGluZyhzZWNvbmQpXQogICAgYm91bmRzPVtyZWFkZXIuYmluZChmaXJzdC8nbmF0aXZlJywnY29tYmluZWQyODMxJykscmVhZGVyLmJpbmQoc2Vjb25kLyduYXRpdmUnLCdjb21iaW5lZDI4MzEnKV0KICAgIG9yaWdpbmFsLHByb29mPXJlYWRlci5yZWFkZXIoJ2NvbWJpbmVkMjgzMScpCiAgICBwYWlyPW9yaWdpbmFsLmNoZWNrKGZpcnN0LyduYXRpdmUnLHNlY29uZC8nbmF0aXZlJywyODMxLFBST0ZJTEVbJ3ByZWZpeCddKQogICAgbmVlZChwYWlyWydzdGF0dXMnXT09J1BBU1NfQ09NUExFVEVfTkFUSVZFX0FSVElGQUNUX0JZVEVfSURFTlRJVFknCiAgICAgICAgIGFuZCBwYWlyWydjb21wYXJlZF9maWxlcyddPT0xNjggYW5kIHBhaXJbJ3NoYXJlZF9hcnRpZmFjdF9pbm9kZXNfcmVqZWN0ZWQnXSBpcyBUcnVlLAogICAgICAgICAnYWxsIDE2OCBjb21wbGV0ZSBwaHlzaWNhbCBuYXRpdmUgYXJ0aWZhY3QgcGFpcnMnKQogICAgbmVlZChib3VuZHM9PVtyZWFkZXIuYmluZChmaXJzdC8nbmF0aXZlJywnY29tYmluZWQyODMxJykscmVhZGVyLmJpbmQoc2Vjb25kLyduYXRpdmUnLCdjb21iaW5lZDI4MzEnKV0KICAgICAgICAgYW5kIGJlZm9yZT09W3RvcF9iaW5kaW5nKGZpcnN0KSx0b3BfYmluZGluZyhzZWNvbmQpXSwnYWxsIHNvdXJjZSBhbmQgYXJ0aWZhY3RzIHVuY2hhbmdlZCBhZnRlciBmdWxsIGNvbXBhcmlzb24nKQogICAgcmVwb3J0PWRpY3Qoc3RhdHVzPSdQQVNTX0NPTUJJTkVEMjgzMV9DT01QTEVURV9DT0xEX1BBSVInLHNjaGVtYT0naGVwdGF0b3JjaC5jb21iaW5lZDI4MzEuY29sZC1wYWlyLnYxJywKICAgICAgICAgICAgICAgIHBhaXI9cGFpcixhcnRpZmFjdF9yZWFkZXJfaW52ZXJzZT1wcm9vZix0b3BfYmluZGluZ3M9YmVmb3JlLAogICAgICAgICAgICAgICAgY29tcGxldGVfcGFyZW50X2FuZF9zZWNvbmRfcGFyZW50X3NvdXJjZV9pbnZlcnNlcz1UcnVlLGV4dGVybmFsX2lucHV0c19wZXJfYnVpbGQ9MTQsCiAgICAgICAgICAgICAgICBvdXRlcl9wcm9jZXNzZXNfcGVyX2J1aWxkPTMsYWN0dWFsX25hdGl2ZV9hcnRpZmFjdF9wYWlycz0xNjgsCiAgICAgICAgICAgICAgICBuYXRpdmVfZXhlY3V0ZWQ9RmFsc2UscnVudGltZV9xdWFsaWZpZWQ9RmFsc2UsZnVsbF9weXRvcmNoX3Jld3JpdGVfY29tcGxldGU9RmFsc2UpCiAgICBhcmdzLm91dHB1dC5wYXJlbnQubWtkaXIocGFyZW50cz1UcnVlLGV4aXN0X29rPVRydWUpCiAgICB3aXRoIGFyZ3Mub3V0cHV0Lm9wZW4oJ3gnKSBhcyBzdHJlYW06anNvbi5kdW1wKHJlcG9ydCxzdHJlYW0sc29ydF9rZXlzPVRydWUsaW5kZW50PTIpO3N0cmVhbS53cml0ZSgnXG4nKQogICAgcHJpbnQoanNvbi5kdW1wcyh7azp2IGZvciBrLHYgaW4gcmVwb3J0Lml0ZW1zKCkgaWYgayBub3QgaW4gKCdwYWlyJywnYXJ0aWZhY3RfcmVhZGVyX2ludmVyc2UnLCd0b3BfYmluZGluZ3MnKX0pKQoKaWYgX19uYW1lX189PSdfX21haW5fXyc6bWFpbigpCg=="
def need(ok, message):
    if not ok: raise ValueError(message)
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    with path.open("x") as f:
        json.dump(value,f,sort_keys=True,indent=2)
        f.write("\n")
def copy(source,target,expected=None,mode=None):
    st=source.lstat()
    need(stat.S_ISREG(st.st_mode),"regular exact input")
    before=pin(source)
    if expected is not None: need(before==expected,"whole frozen input")
    if mode is not None: need(stat.S_IMODE(st.st_mode)==mode,"original input mode")
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
        need(pin(target)==before and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(st.st_mode),
             "existing exact producer collision")
    else:
        with target.open("xb") as f: f.write(source.read_bytes())
        os.chmod(target,stat.S_IMODE(st.st_mode))
    need(pin(target)==before==pin(source),"entire independently copied input")
    need((source.stat().st_dev,source.stat().st_ino)!=(target.stat().st_dev,target.stat().st_ino),
         "independent physical copied input")
    return dict(source=str(source),target=str(target),mode=stat.S_IMODE(st.st_mode),**before)
def load(path,name):
    before=pin(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"whole imported source unchanged")
    return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized Python -I -S -B")
    need(shutil.disk_usage(BASE).free>=25*(1<<30),"original 25 GiB free-space floor")
    REPO.mkdir(exist_ok=False)
    originals=sorted(p for p in REFERENCE_REPO.rglob("*") if p.is_file())
    need(len(originals)==115,"complete fixed 115-file source repository")
    rows=[copy(p,REPO/p.relative_to(REFERENCE_REPO)) for p in originals]
    receipt=OLD/"cold-support/actual-inputs.json"
    need(pin(receipt)==dict(bytes=4390,sha256="1e326b6158aa2450e989f63891fb7c2d95bafb3721e881c8ad0b1572b1bb44a6"),
         "whole original 14-input snapshot map")
    actual=json.loads(receipt.read_bytes())
    need(len(actual)==14,"all complete original input snapshots")
    mapping=[
      BASE/"sources/parent2830.hepta",
      REPO/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
      REPO/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
      REPO/"tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
      REPO/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
      REPO/"tools/current_runtime/linker_image16_v1/native-lock.json",
      REPO/"tools/current_runtime/linker_image16_v1/portable.py",
      REPO/"tools/current_runtime/linker_input32_v1/portable.py",
      REPO/"tools/stack_budget/inspect_stack.py",
      REPO/"tools/current_runtime/rankn_strided_sum2831_v1/basis-source-checker.py",
      REPO/"tools/current_runtime/rankn_strided_sum2831_v1/build.py",
      REPO/"tools/current_runtime/rankn_strided_sum2831_v1/compose.py",
      BASE/"toolchain/stack-linker-session",
      BASE/"toolchain/stack-module-compiler"]
    cold_inputs=[]
    for original,target in zip(actual,mapping):
        cold_inputs.append(copy(OLD/original["snapshot"],target,
            {k:original[k] for k in ("bytes","sha256")},original["mode"]))
    reader_paths=["tests/native_extensions_v3/cold_pair.py",
                  "tools/current_runtime/linker_image16_v1/application_reader.py"]
    reader_pins=["4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
                 "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"]
    readers=[]
    for rel,digest in zip(reader_paths,reader_pins):
        old=OLD/"cold-support/original-reader"/rel
        need(pin(old)["sha256"]==digest,"complete original artifact-reader source")
        readers.append(copy(old,REPO/rel))
    gate=base64.b64decode(GATE_BASE64,validate=True)
    need(len(gate)==5434 and hashlib.sha256(gate).hexdigest()=="90e80039bfb1e343c07aa963991b394056ad67a5afaafdae942a30ed41fef52a",
         "exact published 2831 top binder")
    gate_path=REPO/"tests/rankn_strided_sum2831_v1/cold_pair.py"
    gate_path.parent.mkdir(parents=True,exist_ok=True)
    with gate_path.open("xb") as f:f.write(gate)
    os.chmod(gate_path,0o644)
    save(BASE/"new-physical-input-preparation.json",dict(status="PASS_ALL_NEW_PHYSICAL_INPUTS_PREPARED",
         original_reference_sources=rows,cold_inputs=cold_inputs,reader_sources=readers,
         top_binding=dict(path=str(gate_path),**pin(gate_path)),old_numeric_qualification_transferred=False))
    out=BASE/"cold-desktop-v1"
    argv=[sys.executable,"-I","-S","-B",str(mapping[10]),"--parent",str(mapping[0]),
          "--compiler",str(mapping[13]),"--linker-image16",str(mapping[12]),
          "--repo-root",str(REPO),"--output",str(out)]
    process_dir=BASE/"cold-desktop-process-v1";process_dir.mkdir(exist_ok=False)
    save(process_dir/"request.json",dict(argv=argv,cwd=str(REPO),timeout_seconds=1800))
    started=time.monotonic()
    with (process_dir/"stdout").open("xb") as stdout,(process_dir/"stderr").open("xb") as stderr:
        p=subprocess.Popen(argv,cwd=REPO,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr)
        timed_out=False
        try:code=p.wait(timeout=1800)
        except subprocess.TimeoutExpired:
            timed_out=True;p.kill();code=p.wait(timeout=30)
    terminal=dict(argv=argv,exit_code=code,stdout_EOF=True,stderr_EOF=True,timed_out=timed_out,
                  elapsed_seconds=time.monotonic()-started,stdout=pin(process_dir/"stdout"),stderr=pin(process_dir/"stderr"))
    save(process_dir/"terminal.json",terminal)
    need(code==0 and not timed_out and terminal["stderr"]["bytes"]==0,"actual complete new 2831 cold child")
    need(pin(out/"aggregate.hepta")==dict(bytes=9255978,sha256=SOURCE)
         and pin(out/"native/heptatorch")["sha256"]==NATIVE,"exact complete new source and ELF")
    gate=load(gate_path,"desktop2831_original_top_binder")
    app=load(REPO/reader_paths[1],"desktop2831_original_application_reader")
    app.PROFILES["combined2831"]=gate.PROFILE.copy()
    before=gate.top_binding(out)
    native=app.bind(out/"native","combined2831")
    original,inverse=app.reader("combined2831")
    pair=original.check(out/"native",OLD/"cold-a-v1/native",2831,gate.PROFILE["prefix"])
    need(pair["status"]=="PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY"
         and pair["compared_files"]==168 and pair["shared_artifact_inodes_rejected"] is True,
         "every original independently restored artifact compared byte for byte")
    need(gate.top_binding(out)==before and app.bind(out/"native","combined2831")==native,
         "all new source and native inputs unchanged after original complete artifact comparison")
    result=dict(status="PASS_DESKTOP2831_COMPLETE_FRESH_COLD_AND_ORIGINAL_168_ARTIFACT_PAIR",
        source_sha256=SOURCE,native_sha256=NATIVE,functions=2831,units=54,native_processes=55,
        fresh_top_binding=before,fresh_native_binding=native,artifact_reader_inverse=inverse,
        exact_original_artifact_pair=pair,all14_new_external_inputs_rechecked=True,
        restored_original_external_path_custody_transferred=False,
        original_numeric_qualification_transferred=False,native_executed=False,Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    save(BASE/"cold-desktop-complete-readback.json",result)
    print(json.dumps({k:result[k] for k in ("status","source_sha256","native_sha256","functions","units","native_processes")},sort_keys=True),flush=True)
if __name__=="__main__":main()
