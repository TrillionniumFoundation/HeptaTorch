#!/usr/bin/env python3
"""Read the original complete30186 artifact; execute only the fixed current pure reader.

The retained producer, Torch installation and native bytes are never executed.
Original data are restored only below the exact fresh runner-temp subtree so the
complete frozen pure qualifier can keep every original absolute-path predicate.
"""
import argparse
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARTIFACT = dict(id=16973302069, bytes=468822207,
    sha256="09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17",
    run_id=49742353136, job_id=153233777252,
    head_sha="d982558cb32dcbcfa798c309dfb609915857b70a")
PREFIX = "runner-temp/hia-public-dtype-reference/"
OBSERVER = "tests/public_dtype_reference_v1/observe.py"
OBSERVER_SHA = "40b20cfee741cedff1e1dff71972892e7e0d217ebac302ea61ab4ce07dd5656b"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def dump(path,value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value)+"\n")


def file_identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode),"entire ordinary artifact/member file")
    state,size = hashlib.sha256(),0
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            state.update(block)
            size += len(block)
    after = path.lstat()
    need(size == before.st_size and
         all(getattr(before,key)==getattr(after,key) for key in
             ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")),
         "full file stable through complete stream")
    return dict(bytes=size,sha256=state.hexdigest(),mode=format(stat.S_IMODE(after.st_mode),"04o"))


def bounded(stream,maximum):
    raw = stream.read(maximum+1)
    need(len(raw) <= maximum and stream.read(1) == b"","complete bounded metadata input")
    return raw


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,request,fp,code,msg,headers,newurl):
        return None


def download(directory):
    token = os.environ.get("GH_TOKEN")
    need(type(token) is str and token,"explicit read-only Actions token")
    api = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/" + str(ARTIFACT["id"])
    headers = {"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
               "X-GitHub-Api-Version":"2022-11-28","User-Agent":"HeptaTorch-public-dtype-raw-reference/1"}
    with urllib.request.urlopen(urllib.request.Request(api,headers=headers),timeout=60) as response:
        need(response.status == 200 and response.geturl() == api,"exact artifact metadata endpoint")
        metadata_raw = bounded(response,1<<20)
    metadata = json.loads(metadata_raw)
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:"+ARTIFACT["sha256"] and metadata["expired"] is False
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"]
         and metadata["archive_download_url"] == api+"/zip",
         "exact successful original30186 artifact, run, commit, size and digest")
    (directory / "artifact-metadata.json").write_bytes(metadata_raw)
    opener = urllib.request.build_opener(NoRedirect())
    try:
        opener.open(urllib.request.Request(api+"/zip",headers=headers),timeout=60)
    except urllib.error.HTTPError as error:
        need(error.code in (301,302,303,307,308),"artifact archive returns the authenticated redirect")
        location = error.headers.get("Location","")
        error.close()
    else:
        raise ValueError("artifact archive must provide its ordinary independent storage redirect")
    parsed = urllib.parse.urlsplit(location)
    need(parsed.scheme == "https" and parsed.hostname is not None
         and not parsed.username and not parsed.password
         and (parsed.hostname.endswith(".blob.core.windows.net")
              or parsed.hostname.endswith(".githubusercontent.com")
              or parsed.hostname.endswith(".amazonaws.com")),
         "explicit HTTPS Actions storage host without credential forwarding")
    # The GitHub token is intentionally absent from this independent request.
    temporary = directory / "artifact.zip.part"
    state,size = hashlib.sha256(),0
    with urllib.request.urlopen(urllib.request.Request(location,headers={
            "User-Agent":"HeptaTorch-public-dtype-raw-reference/1"}),timeout=60) as response:
        need(response.status == 200,"complete original ZIP storage response")
        with temporary.open("xb") as stream:
            for block in iter(lambda:response.read(1<<20),b""):
                size += len(block)
                need(size <= ARTIFACT["bytes"],"original ZIP cannot exceed its exact size")
                state.update(block)
                stream.write(block)
    need(size == ARTIFACT["bytes"] and state.hexdigest() == ARTIFACT["sha256"],
         "entire original ZIP bytes and cryptographic digest")
    path = directory / "artifact.zip"
    temporary.replace(path)
    return metadata


class HashReader:
    def __init__(self,stream):
        self.stream,self.digest,self.size = stream,hashlib.sha256(),0
    def read(self,n=-1):
        raw = self.stream.read(n)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def relative(name):
    path = PurePosixPath(name)
    need(type(name) is str and str(path) == name and not path.is_absolute()
         and name and "\0" not in name and all(part not in (".","..") for part in path.parts),
         "canonical complete archive member path")
    return path


def restored_path(name,roots):
    name = relative(name)
    need(name.parts[0] == "runner-temp" and str(name).startswith(PREFIX),
         "only the original fixed runner-temp evidence subtree can be restored")
    result = roots["runner-temp"].joinpath(*name.parts[1:])
    need(result.is_relative_to(roots["runner-temp"] / "hia-public-dtype-reference"),
         "explicit restoration root")
    return result


def current_sources():
    path = ROOT / ".github/workflows/hia-public-dtype-reference.yml"
    text = path.read_text()
    import re
    matches = re.findall(r"^          pins = (\{[^\n]+\})$",text,re.M)
    need(len(matches) == 1,"one complete original reference source map")
    pins = json.loads(matches[0])
    need(len(pins) == 19 and pins[OBSERVER] == OBSERVER_SHA,
         "complete nineteen original producer source pins")
    pins["compatibility/pytorch-official-wheel-members.json"] = \
        "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
    pins[".github/workflows/hia-public-dtype-reference.yml"] = \
        "dd4373f2bfacbe2332e21a99836d528f1f1e1e2998295fac0ecf013069e1caaf"
    pins["tests/public_dtype_reference_v1/workflow-edits.json"] = \
        "072fc95baf60fe9402869c0ed7f5f748c485dd8c2fcb36afb47c3178bc88aded"
    pins[".github/workflows/hia-typed-triangle-version-probe.yml"] = \
        "95a5bad9569508298dedb98cd4cc8c250d52694324e004173ac8dc3338e50f6a"
    facts = {}
    for name,digest in pins.items():
        fact = file_identity(ROOT / name)
        need(fact["sha256"] == digest,"complete original current pure-reader source: "+name)
        facts[name] = fact
    return facts


def metadata(directory):
    value = json.loads((directory / "artifact-metadata.json").read_bytes())
    need(value["id"] == ARTIFACT["id"] and value["size_in_bytes"] == ARTIFACT["bytes"]
         and value["digest"] == "sha256:"+ARTIFACT["sha256"]
         and value["workflow_run"]["id"] == ARTIFACT["run_id"]
         and value["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "retained official original artifact metadata identity")
    return value


def archive(directory,restore=False,check_restored=True):
    directory = Path(directory).resolve(strict=True)
    roots = {"runner-temp":Path(os.environ["RUNNER_TEMP"]).resolve(strict=True),
             "workspace":ROOT.resolve(strict=True)}
    old_root = roots["runner-temp"] / "hia-public-dtype-reference"
    if restore:
        need(not old_root.exists() and not old_root.is_symlink(),
             "fresh exact original evidence subtree before restoration")
    zip_path = directory / "artifact.zip"
    zip_fact = file_identity(zip_path)
    need(zip_fact["bytes"] == ARTIFACT["bytes"] and zip_fact["sha256"] == ARTIFACT["sha256"],
         "entire original successful ZIP rehashed before every archive walk")
    metadata(directory)
    source_facts = current_sources()
    expected_workspace = {"workspace/"+name:fact for name,fact in source_facts.items()}
    workspace_seen,restored,restored_directories = set(),[],[]
    with zipfile.ZipFile(zip_path,"r") as bundle:
        infos = bundle.infolist()
        need(len(infos) == 3 and {row.filename for row in infos} ==
             {"native-evidence.tar","manifest.json","SHA256SUMS"}
             and all(not row.is_dir() and not (row.flag_bits & 1) for row in infos),
             "exact complete original ZIP triplet without duplicate or encrypted members")
        with bundle.open("manifest.json") as stream:
            manifest_raw = bounded(stream,64<<20)
        with bundle.open("SHA256SUMS") as stream:
            sums = bounded(stream,4096)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == []
             and manifest["source_roots"] == {key:str(path) for key,path in roots.items()}
             and manifest["archive"]["path"] == "native-evidence.tar",
             "unchanged original complete archive and exact roots; no path-identity relaxation")
        need(sums == (manifest["archive"]["sha256"]+"  native-evidence.tar\n"+
                      sha(manifest_raw)+"  manifest.json\n").encode("ascii"),
             "complete original manifest and TAR checksum list")
        need(bundle.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP directory records the complete original TAR extent")
        rows = manifest["members"]
        need(type(rows) is list and rows and len({row["path"] for row in rows}) == len(rows),
             "complete original member sequence is nonempty and unique")
        if restore:
            old_root.mkdir(mode=0o755)
        records,regular,total,symlinks,hardlinks,directories = {},0,0,0,0,0
        directory_modes = []
        with bundle.open("native-evidence.tar") as stream:
            reader = HashReader(stream)
            with tarfile.open(fileobj=reader,mode="r|",encoding="utf-8",errors="surrogateescape") as tar:
                for index,member in enumerate(tar):
                    need(index < len(rows),"no member omitted from original manifest")
                    row = rows[index]
                    name = relative(member.name)
                    need(member.name == row["path"] and name.parts[0] in roots
                         and len(name.parts) >= 2 and format(member.mode,"04o") == row["mode"]
                         and member.uid == row["uid"] and member.gid == row["gid"]
                         and member.uname == member.gname == ""
                         and int(Decimal(member.pax_headers["mtime"])*Decimal(1000000000)) == row["mtime_ns"]
                         and set(member.pax_headers) <= {"mtime","path","linkpath"},
                         "complete member order/name/type-independent metadata and exact nanosecond timestamp")
                    retained = member.name.startswith(PREFIX)
                    destination = restored_path(member.name,roots) if retained else None
                    if member.isdir():
                        need(row["kind"] == "directory" and member.size == 0
                             and set(row) == {"path","mode","uid","gid","mtime_ns","kind"},
                             "complete directory record without hidden fields")
                        directories += 1
                        if retained:
                            restored_directories.append(dict(path=str(destination),mode=row["mode"]))
                            if restore:
                                need(destination.parent.is_dir() and not destination.parent.is_symlink(),
                                     "parent directory already admitted before child restoration")
                                destination.mkdir(mode=0o700)
                                directory_modes.append((destination,member.mode))
                            elif check_restored:
                                need(destination.is_dir() and not destination.is_symlink()
                                     and stat.S_IMODE(destination.lstat().st_mode) == member.mode,
                                     "all restored directory modes unchanged")
                    elif member.issym():
                        need(row["kind"] == "symlink" and row["target"] == member.linkname
                             and row["target_sha256"] == sha(os.fsencode(member.linkname))
                             and member.size == 0 and set(row) ==
                             {"path","mode","uid","gid","mtime_ns","kind","target","target_sha256"},
                             "complete original symlink target retained without following it")
                        need(not retained,"original private/evidence restoration has no symlink traversal")
                        symlinks += 1
                    elif member.islnk():
                        target = str(relative(member.linkname))
                        need(row["kind"] == "file" and row["hardlink_to"] == target
                             and member.size == 0 and target in records
                             and records[target]["kind"] == "file"
                             and {key:row[key] for key in ("size","sha256")} ==
                                 {key:records[target][key] for key in ("size","sha256")}
                             and set(row) == {"path","mode","uid","gid","mtime_ns","kind",
                                              "size","sha256","hardlink_to"},
                             "complete original hardlink identity references preceding verified full bytes")
                        need(not retained,"original private/evidence restoration has no hardlinks")
                        hardlinks += 1
                    else:
                        need(member.isreg() and row["kind"] == "file"
                             and row["size"] == member.size and set(row) ==
                             {"path","mode","uid","gid","mtime_ns","kind","size","sha256"},
                             "complete ordinary file record")
                        payload = tar.extractfile(member)
                        need(payload is not None,"entire regular member payload available")
                        state,size = hashlib.sha256(),0
                        output = None
                        if retained and restore:
                            need(destination.parent.is_dir() and not destination.parent.is_symlink(),
                                 "restored file has an admitted directory parent")
                            output = destination.open("xb")
                        try:
                            with payload:
                                for block in iter(lambda:payload.read(1<<20),b""):
                                    state.update(block)
                                    size += len(block)
                                    if output is not None:
                                        output.write(block)
                        finally:
                            if output is not None:
                                output.close()
                        need(size == row["size"] and state.hexdigest() == row["sha256"],
                             "every original file payload hashed from TAR bytes")
                        regular += 1
                        total += size
                        if retained:
                            if restore:
                                destination.chmod(member.mode)
                            fact = {"bytes":size,"sha256":row["sha256"],"mode":row["mode"]}
                            if restore or check_restored:
                                need(file_identity(destination) == fact,
                                     "complete restored file bytes and original mode read back")
                            restored.append(dict(path=str(destination),archive_path=member.name,**fact))
                        if member.name in expected_workspace:
                            fact = expected_workspace[member.name]
                            need(fact == {"bytes":size,"sha256":row["sha256"],"mode":row["mode"]},
                                 "fixed current reader source exactly equals the whole archived producer source")
                            workspace_seen.add(member.name)
                    records[member.name] = row
                need(len(records) == len(rows),"every original TAR member consumed once")
            # tarfile stops at its end-of-archive marker. Read the remainder to
            # bind the complete padding, whole TAR digest and ZIP member CRC.
            for _ in iter(lambda:reader.read(1<<20),b""):
                pass
            need(reader.size == manifest["archive"]["size"]
                 and reader.digest.hexdigest() == manifest["archive"]["sha256"],
                 "complete original TAR bytes including all final padding")
        if restore:
            for path,mode in reversed(directory_modes):
                path.chmod(mode)
        need(workspace_seen == set(expected_workspace),
             "every complete frozen reader/source input exists once in the original archive")
        need(restored and all(Path(row["path"]).is_relative_to(old_root) for row in restored),
             "all restored payloads confined to the exact evidence/private root")
        if restore or check_restored:
            expected_files = {Path(row["path"]) for row in restored}
            actual_files = {path for path in old_root.rglob("*") if path.is_file()}
            need(actual_files == expected_files and not any(path.is_symlink() for path in old_root.rglob("*")),
                 "complete restored file population, no added source, executable or symlink")
            actual_directories = {path for path in old_root.rglob("*") if path.is_dir()}
            need(actual_directories == {Path(row["path"]) for row in restored_directories}
                 and all(format(stat.S_IMODE(Path(row["path"]).lstat().st_mode),"04o") == row["mode"]
                         for row in restored_directories),
                 "all original directories and modes with no added empty directory")
    need(file_identity(zip_path) == zip_fact and current_sources() == source_facts,
         "entire ZIP and all complete current reader sources unchanged after archive readback")
    return dict(artifact=ARTIFACT,zip=zip_fact,manifest_sha256=sha(manifest_raw),
        tar=manifest["archive"],original_members=len(rows),regular_files=regular,
        symlinks=symlinks,hardlinks=hardlinks,directories=directories,
        full_payload_bytes=total,restored_regular_files=len(restored),
        complete_restored_files=restored,complete_restored_directories=restored_directories,
        complete_current_sources=source_facts,
        evidence=str(old_root / "evidence"),retained_code_executed=False,
        entire_archive_and_payloads_read=True,all_modes_verified=True)


def pure(directory,label,proof):
    directory = Path(directory).resolve(strict=True)
    source = (ROOT / OBSERVER).read_bytes()
    need(sha(source) == OBSERVER_SHA,"entire frozen pure original30186 reader")
    spec = importlib.util.spec_from_file_location("public_dtype_original_artifact_reader",ROOT / OBSERVER)
    observer = importlib.util.module_from_spec(spec)
    exec(compile(source,str(ROOT / OBSERVER),"exec",dont_inherit=True,optimize=0),observer.__dict__)
    output = directory / (label+"-original-pure.json")
    need(not output.exists(),"fresh pure-reader evidence output")
    observer.qualify(argparse.Namespace(evidence=Path(proof["evidence"]),output=output))
    result = json.loads(output.read_bytes())
    need(result["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_PUBLIC_DTYPE_OBSERVATION30186"
         and result["cases"] == 30186 and result["plain_mode_restoration_calls"] == 60372
         and result["actual_torch_executed_by_reader"] is False
         and result["native_executed"] is False and result["native_qualified"] is False
         and result["public_frontend_qualified"] is False
         and result["all_complete_inputs_unchanged"] is True,
         "complete original pure qualifier retains every source/process/private predicate")
    import sys
    need("torch" not in sys.modules and (ROOT / OBSERVER).read_bytes() == source,
         "only current frozen pure-reader code executed; no retained producer or Torch execution")
    observed = Path(proof["evidence"]) / "dtype-observation/observed"
    rows_path = observed / "observations.json"
    rows = json.loads(rows_path.read_bytes())
    need(type(rows) is list and len(rows) == 30186
         and file_identity(rows_path)["sha256"] == result["observations"]["sha256"],
         "complete actual original raw30186 records")
    return result,rows


def capture(directory):
    directory = Path(directory).absolute()
    need(directory == directory.resolve(),"canonical new original-artifact output")
    directory.mkdir(parents=True,exist_ok=False)
    download(directory)
    before = archive(directory,check_restored=False)
    after = archive(directory,restore=True)
    need(canonical(before) == canonical(after),
         "complete archive authenticated before restoration and exact second full readback")
    result,rows = pure(directory,"capture",after)
    report = dict(schema="heptatorch.public-dtype.original-reference-capture.v1",
        status="PASS_COMPLETE_ORIGINAL30186_ARTIFACT_AND_PRIVATE_READBACK",
        artifact=ARTIFACT,archive=after,full_original_qualifier=result,
        original_cases=len(rows),plain_mode_restoration_calls=60372,
        actual_Torch_reexecuted=False,retained_code_executed=False,
        native_executed=False,public_frontend_qualified=False,
        expected_native_outputs_generated=False,all_original_payloads_verified=True)
    dump(directory / "capture.json",report)
    print(canonical({key:report[key] for key in
          ("status","original_cases","plain_mode_restoration_calls","actual_Torch_reexecuted")}),flush=True)
    return report


def read(directory,label="final"):
    directory = Path(directory).resolve(strict=True)
    original = json.loads((directory / "capture.json").read_bytes())
    need(original["schema"] == "heptatorch.public-dtype.original-reference-capture.v1"
         and original["status"] == "PASS_COMPLETE_ORIGINAL30186_ARTIFACT_AND_PRIVATE_READBACK"
         and canonical(original["artifact"]) == canonical(ARTIFACT)
         and original["original_cases"] == 30186 and original["plain_mode_restoration_calls"] == 60372
         and original["actual_Torch_reexecuted"] is False
         and original["retained_code_executed"] is False
         and original["all_original_payloads_verified"] is True,
         "complete original reference capture cannot become a fresh-execution claim")
    proof = archive(directory)
    need(canonical(proof) == canonical(original["archive"]),
         "entire original archive and restored complete payload population unchanged after native calls")
    result,rows = pure(directory,label,proof)
    need(canonical(result) == canonical(original["full_original_qualifier"]),
         "all original source, process, private custody and raw predicates re-evaluate identically")
    return original,rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("capture","verify"))
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--label",default="final")
    args = parser.parse_args()
    if args.mode == "capture":
        capture(args.directory)
    else:
        report,rows = read(args.directory,args.label)
        print(canonical(dict(status="PASS_COMPLETE_ORIGINAL30186_ARTIFACT_READBACK",
              original_cases=len(rows),artifact_id=report["artifact"]["id"],
              retained_code_executed=False)),flush=True)


if __name__ == "__main__":
    main()
