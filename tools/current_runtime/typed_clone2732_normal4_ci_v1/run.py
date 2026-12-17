#!/usr/bin/env python3
"""Run the pinned complete 2732 normal4 archive replay on an independent CI runner."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import platform
import signal
import stat
import subprocess
import sys
import tarfile
import time
import traceback

EXPECTED = json.loads(r'''{"archive-index.json":{"bytes":1575659,"sha256":"54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416","blob":"5ee405a5289d92a54b8e803fcaf2fd045fae15eb"},"child-readback-evidence-index.json":{"bytes":4424,"sha256":"886d742af66d22e52fb3087a866938e6c066710ee34f807a92efea792828f17f","blob":"ec263b5fdf7b11e080abe257cf832bc4bd9f7c26"},"child-readback-evidence.tar.xz.base64":{"bytes":89912,"sha256":"c16a22a9fefdfe4503b624a3b08b245bdfdf9530b3179756708832b57a62e701","blob":"33322275d98dd1b6b14561c71e7627b5c4503161"},"complete-originals.tar.xz.base64-part000":{"bytes":524288,"sha256":"b5e39b8a5363ee3718ae0a78d8289c5ed2aa540997c82e043849dddd21756d1f","blob":"7bf926e4164e0a275a3859267870bbe25d090208"},"complete-originals.tar.xz.base64-part001":{"bytes":524288,"sha256":"d73c719125fe5ba451e154524f649fd122755bf56f99a3594f12639c88a8f410","blob":"00421e23ac1880277b4e8f81cad9fe376e4c54ad"},"complete-originals.tar.xz.base64-part002":{"bytes":524288,"sha256":"577a7584e987ac2229fdaba8aea9b718ac096de8349bde57ead01c5a2fa401ea","blob":"134f48044eb42da2bd8ad8865a55856995f03586"},"complete-originals.tar.xz.base64-part003":{"bytes":524288,"sha256":"cf4dfdd95177b3fcb02744175384eb176226408c30a706be6f58812c22f7f912","blob":"f92ffc71dc552ad882f8bd73e52a6337a6a5acdc"},"complete-originals.tar.xz.base64-part004":{"bytes":524288,"sha256":"5fe3150bc720915ebbea9a8a77288eb4f786a96c0a9a9faec8284265ad8ebced","blob":"f3b2c8d1c2d9298fc9a52e218ab18b1a3f641080"},"complete-originals.tar.xz.base64-part005":{"bytes":524288,"sha256":"f4b97cdcdaa0e0b4e076400bd56b56b7c34c5962d89647e2bb8ce97b35e86f5b","blob":"1e40bf690ae0b709e30747e04ec7f2f3623f6fd4"},"complete-originals.tar.xz.base64-part006":{"bytes":524288,"sha256":"98aee99996e406e4b890031a1a4a0ae8e5003cc7a096d8b9d52d070c1b710b03","blob":"b3013df900f01b97ed6a92b764a548eef714dd43"},"complete-originals.tar.xz.base64-part007":{"bytes":524288,"sha256":"c9198a9f702e2801c2cdfaa91d131c697e39b20f4b6cf8eafa74aaa5275777ad","blob":"8be5f0c66655492569379f9cb89178800bb9b878"},"complete-originals.tar.xz.base64-part008":{"bytes":524288,"sha256":"16340eae79694b242d38dff31b0237f391aad230723312535611c93509de6157","blob":"8d1222f6d65995e2d7e3d912e1482e915bd77bbc"},"complete-originals.tar.xz.base64-part009":{"bytes":524288,"sha256":"1af4885c73254a58a2545d7d3744db2c7b6cf196d9c5a6342e4138fe3cfaa06c","blob":"a3b6b7513dd0d5cd0db7242dc0aa1c3de8618afa"},"complete-originals.tar.xz.base64-part010":{"bytes":524288,"sha256":"abfc35a35a91b912d9bb36cc2d1afcc8fd959e6d6b908301634bb61383e30005","blob":"10409dfd1324043d075cac650d38927fb3fcb8bd"},"complete-originals.tar.xz.base64-part011":{"bytes":524288,"sha256":"9a373f6e85b2973eddd533e55e3d0156aa87b38dadfaa067e9577eaaf555b62c","blob":"74180752591b67e4ed11c0e6af0a9d4fa72dda75"},"complete-originals.tar.xz.base64-part012":{"bytes":524288,"sha256":"df2dc6fcd25e2fc7f4c4d2aae5dcad074774bfe4f5896f7e9b0722f599bb46d1","blob":"64e49ae4d039b49144638e3554485efc1c67f6f0"},"complete-originals.tar.xz.base64-part013":{"bytes":524288,"sha256":"4abbb55ca337aeb832706c55cacaf3e98ae604ac883704188a71eabed345dbb3","blob":"b63f38b59128dd2a4330afcf1f1d6c9fd2c1a0d3"},"complete-originals.tar.xz.base64-part014":{"bytes":524288,"sha256":"de0b7747d77d02bcdda5b538ad023a6f4bc0ccdddeef5e33e1ed527f28c904f5","blob":"2e0bd2c092d5ae6b03b9cb4158f2170114b5cc8f"},"complete-originals.tar.xz.base64-part015":{"bytes":524288,"sha256":"c676d85d2fe4fe76c803f020a49349d04ca879125e312f0952003f9e47a9ca4e","blob":"8c33af9e2168eae5856df86863f3befbbc1ab017"},"complete-originals.tar.xz.base64-part016":{"bytes":524288,"sha256":"9df753e2d412a6d2c51b32625746c0ba50f7168087b9c8112ce0a0d57d1c6f64","blob":"62575bb00f0f33a930475722cf782fa296312bf3"},"complete-originals.tar.xz.base64-part017":{"bytes":524288,"sha256":"ac01fae017a9564b54639032c9a8c164ef233bea51566250d4c1c844cb97e718","blob":"bd3177f35209ff66645a19c5196a3f2c4ad1741d"},"complete-originals.tar.xz.base64-part018":{"bytes":524288,"sha256":"5278472921203b081f5a04281fb82ca5c24a281f0106182d66db8c2293a7f273","blob":"f0e9206f8cc5b719048773b7becbbe27eaf77fc4"},"complete-originals.tar.xz.base64-part019":{"bytes":524288,"sha256":"e2a1640dd8c211db5b33fc1a94d43df9bec94f0be2bf7fb12a0b376002d03067","blob":"38b63bb83f66da321e10f04491a4a261b2fd8ad5"},"complete-originals.tar.xz.base64-part020":{"bytes":524288,"sha256":"374b632cbe882eac739838d01c7dc1610fce865bea29d44c10f23f97a815a1b9","blob":"b323608d8bb42df65030c58d27175f973221b58f"},"complete-originals.tar.xz.base64-part021":{"bytes":524288,"sha256":"32b580ea4654718de655fffe1a0c64ffa267192283d8df51fd52f2cac49a5e71","blob":"2a6a46680e0aac16d4e1186e58fce27d4344ab80"},"complete-originals.tar.xz.base64-part022":{"bytes":524288,"sha256":"7c34e10a2cec63a320f21a775a1d3d6f867da09563d71fedc34617118698caf5","blob":"7fcc1e71ad90bfd8678f28d8c03519812f38675e"},"complete-originals.tar.xz.base64-part023":{"bytes":524288,"sha256":"e234ed2d5b200b612939fccf7b0ae00d28758ecbb694a5f2695ed88f5d25bb05","blob":"c071d5bee2853f68a1dfa2f7d54bde483ece50fa"},"complete-originals.tar.xz.base64-part024":{"bytes":524288,"sha256":"b51b78ccbc19a89870f58d4a2a060c1b501b8acd2c8bf2a60a1d69a9b93bb42e","blob":"9de849a25232153a57a5cbd97fbaa810b83ab64f"},"complete-originals.tar.xz.base64-part025":{"bytes":524288,"sha256":"35c8b8e4cac2e2a76f4b18af79c622e98267f867374bac7e87f004c8caf5be84","blob":"41a0fd5306122c8ec1194ab635ff3b06c82c1999"},"complete-originals.tar.xz.base64-part026":{"bytes":524288,"sha256":"759e1633b40be2391d39e6d2c92a3f6dbe90c73d8ee5a9f33af07666607c60af","blob":"e4115ec92b96d2a09bbdccd26fe93aba8cc2d640"},"complete-originals.tar.xz.base64-part027":{"bytes":136920,"sha256":"351ee5a6504e1601cfcf88066492ad5bef46097725d724a30a32aac2e1e54153","blob":"38ca824c92954366cdafdb6941954349bb9d37dd"},"prepare.py":{"bytes":4249,"sha256":"eb62434e202c5f3314e95c1ccdc97509de5b9f5a419f9c773ed723a66e4e6926","blob":"cf36daac62ab6527f23abaa2782879693060cddc"},"README.md":{"bytes":2615,"sha256":"8433fffad762a1b185f5e072530822f30adb1672b1554693e9015d675d446953","blob":"c6945d99cb60babd7a33dc8f0e0c65f34a781828"},"restore.py":{"bytes":12445,"sha256":"833e3c069e20c363f32ede9163a650df2a0a014d3c88498beaec3977eb854948","blob":"1e978fd350b3ef63a3aac59363fc3f857868545d"}}''')
EXPECTED_SOURCE = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
EXPECTED_NATIVE = "db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def save(path, value):
    with path.open("xb") as stream:
        stream.write(encoded(value))
        stream.flush()
        os.fsync(stream.fileno())

def whole(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary input file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
                            value.st_size, value.st_mtime_ns, value.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "stable complete input")
    return raw

def snapshot(package):
    result = {}
    for name, expected in sorted(EXPECTED.items()):
        raw = whole(package / name)
        identity = pin(raw)
        identity["blob"] = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        need(identity == expected, "complete pinned Git file: " + name)
        result[name] = identity
    return result

def original_child_supplement(package):
    index = json.loads(whole(package / "child-readback-evidence-index.json"))
    body = whole(package / "child-readback-evidence.tar.xz.base64")
    need(pin(body) == index["encoded"], "complete child supplement encoding")
    compressed = base64.b64decode(body, validate=True)
    need(pin(compressed) == index["archive"], "complete original child XZ")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(compressed, max_length=index["tar"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and pin(raw) == index["tar"],
         "complete child supplement XZ/TAR")
    documents = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        members = archive.getmembers()
        need(len(members) == len(index["files"]) == 21, "all 21 child evidence files")
        need(len({item.name for item in members}) == 21
             and {item.name for item in members} == set(index["files"]), "exact unique supplement members")
        for item in members:
            relative = PurePosixPath(item.name)
            need(not relative.is_absolute() and ".." not in relative.parts
                 and str(relative) == item.name and item.isfile()
                 and not item.issym() and not item.islnk(), "ordinary bounded supplement member")
            row = index["files"][item.name]
            need(item.size == row["bytes"] and item.mode == row["mode"], "supplement original size/mode")
            content = archive.extractfile(item).read()
            need(pin(content) == {key: row[key] for key in ("bytes", "sha256")}, "whole original child member")
            documents[item.name] = content
        need(not any(raw[archive.offset:]), "complete canonical TAR zero tail")
    terminal = json.loads(documents["readback-v1-terminal.json"])
    need(terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"],
         "original independent restoration actually exited zero with dual EOF")
    need(terminal["stdout"] == pin(documents["readback-v1.stdout"])
         and terminal["stderr"] == pin(documents["readback-v1.stderr"])
         and terminal["stderr"]["bytes"] == 0, "whole original child terminal/stream joins")
    original = json.loads(documents["readback-v1/report.json"])
    need(original["status"] == "PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE",
         "preserved original independent replay status")
    return dict(files=21, complete_all_original_bytes=True,
                full_original_terminal=pin(documents["readback-v1-terminal.json"]),
                full_original_report=pin(documents["readback-v1/report.json"]),
                treated_as_new_CI_execution=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated Python with no site or bytecode")
    need(sys.version_info[:2] == (3, 12), "fixed Python language family")
    need(platform.system() == "Linux" and platform.machine() == "x86_64", "independent Linux x86_64 runner")
    package = args.package.resolve(strict=True)
    output = args.output.absolute()
    need(not output.is_relative_to(package) and not package.is_relative_to(output), "separate new output")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.typed-clone2732.normal4.independent-CI.v1",
                  status="FAIL_INCOMPLETE", commit=os.environ.get("GITHUB_SHA"),
                  run_id=os.environ.get("GITHUB_RUN_ID"), run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
                  platform=platform.platform(), python=sys.version, source_sha256=EXPECTED_SOURCE,
                  native_sha256=EXPECTED_NATIVE, historical_capture_replayed=True,
                  new_native_tensor_execution=False, Torch_executed=False,
                  desktop48_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    try:
        before = snapshot(package)
        save(output / "all-Git-inputs-before.json", before)
        result["original_child_supplement"] = original_child_supplement(package)
        argv = [sys.executable, "-I", "-S", "-B", str(package / "restore.py"),
                "--package", str(package), "--output", str(output / "restored")]
        save(output / "request.json", dict(argv=argv, cwd=str(package), timeout_seconds=900))
        start = time.monotonic()
        process = subprocess.Popen(argv, cwd=package, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        timed_out = False
        terminated = []
        try:
            stdout, stderr = process.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            timed_out = True
            terminated.append(process.pid)
            os.killpg(process.pid, signal.SIGTERM)
            try:
                stdout, stderr = process.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate(timeout=10)
        (output / "restore.stdout").write_bytes(stdout)
        (output / "restore.stderr").write_bytes(stderr)
        terminal = dict(argv=argv, pid=process.pid, exit_code=process.returncode,
                        elapsed_seconds=time.monotonic() - start, stdout_EOF=True, stderr_EOF=True,
                        stdout=pin(stdout), stderr=pin(stderr), timed_out=timed_out,
                        terminated_owned_process_groups=terminated)
        save(output / "terminal.json", terminal)
        result["terminal"] = terminal
        need(process.returncode == 0 and not timed_out and not terminated and not stderr,
             "actual independent restore/pure exit zero, dual EOF, empty stderr")
        report_raw = whole(output / "restored/report.json")
        report = json.loads(report_raw)
        wanted = dict(status="PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE",
                      complete_original_files=2293, complete_original_bytes=505889723,
                      unique_content_members=644, complete_original_modes=True,
                      source=EXPECTED_SOURCE, native=EXPECTED_NATIVE,
                      cases=4, frames=56, owners=64, logical_owner_bytes=44737536,
                      all_four_prior_setup_failures_preserved=True,
                      all_current_HIA_source_inverses_regenerated=True,
                      independently_replayed_originals=True, old_host_path_reads=0,
                      native_executed=False, Torch_executed=False, child_processes_started=0,
                      desktop48_qualification_transferred=False)
        for key, value in wanted.items():
            need(report[key] == value, "complete original replay result: " + key)
        after = snapshot(package)
        save(output / "all-Git-inputs-after.json", after)
        need(after == before, "all complete 34 Git input files unchanged")
        result.update(status="PASS_INDEPENDENT_CI_ALL2293_ORIGINALS_AND_NORMAL4_PURE",
                      full_restoration_report=pin(report_raw), complete_Git_files=len(before),
                      complete_original_files=2293, complete_original_bytes=505889723,
                      cases=4, frames=56, owners=64, logical_owner_bytes=44737536,
                      all_original_source_HIA_inverses_reproduced=True,
                      all_actual_original_failure_records_preserved=True,
                      all_complete_Git_inputs_unchanged=True)
    except BaseException as error:
        result.update(status="FAIL_INDEPENDENT_CI_NORMAL4_ARCHIVE_REPLAY",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    save(output / "ci-report.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_INDEPENDENT_CI_ALL2293_ORIGINALS_AND_NORMAL4_PURE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
