#!/usr/bin/env python3
"""Download the one completed original33 artifact without exposing redirect credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request

REPO = "TrillionniumFoundation/HeptaTorch"
RUN = 50133186540
HEAD = "ac8354c5f7e848a76d9569a592f9f87504d23ded"
ARTIFACT = 17156012152
SIZE = 431847313
SHA = "25eb643790375d4a5285fc247fdc623727e40658bf0d59a44a5f86f28afe420c"
API = "https://api.github.com/repos/" + REPO


def need(ok, message):
    if not ok:
        raise ValueError("fixed original33 artifact: " + message)


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        need(parsed.scheme == "https" and not parsed.username and not parsed.password,
             "only TLS redirects without URL credentials")
        redirected = super().redirect_request(request, fp, code, message, headers, newurl)
        if urllib.parse.urlparse(request.full_url).netloc != parsed.netloc:
            redirected.remove_header("Authorization")
        return redirected


def download(output, token):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "Python -I -S -B")
    output = output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh physical download directory")
    output.mkdir(parents=True)
    opener = urllib.request.build_opener(Redirect())
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "HeptaTorch-original-F64-complete-consumer/1"}
    if token:
        headers["Authorization"] = "Bearer " + token

    def api(path, name):
        request = urllib.request.Request(API + path, headers=headers)
        with opener.open(request, timeout=60) as response:
            need(response.status == 200, "complete original GitHub API response")
            raw = response.read(4 * (1 << 20) + 1)
        need(len(raw) <= 4 * (1 << 20), "bounded complete authority document")
        value = json.loads(raw)
        (output / name).write_bytes(raw)
        return value

    run = api("/actions/runs/" + str(RUN), "original-run.json")
    need(run["id"] == RUN and run["run_attempt"] == 1 and run["head_sha"] == HEAD
         and run["status"] == "completed" and run["conclusion"] == "success"
         and run["repository"]["full_name"] == REPO,
         "the unchanged completed original33 run and commit")
    artifacts = api("/actions/runs/" + str(RUN) + "/artifacts?per_page=100", "original-artifacts.json")
    need(artifacts["total_count"] == len(artifacts["artifacts"]), "whole artifact population")
    selected = [r for r in artifacts["artifacts"] if r["id"] == ARTIFACT]
    need(len(selected) == 1, "one exact original artifact")
    row = selected[0]
    need(row["name"] == "original33-complete-originals-50133186540-1"
         and row["size_in_bytes"] == SIZE and row["digest"] == "sha256:" + SHA
         and row["expired"] is False and row["workflow_run"]["id"] == RUN
         and row["workflow_run"]["head_sha"] == HEAD,
         "the original full archive identity and live retention")
    url = API + "/actions/artifacts/" + str(ARTIFACT) + "/zip"
    need(row["archive_download_url"] == url, "the exact original artifact endpoint")
    request = urllib.request.Request(url, headers=headers)
    destination = output / "original33-complete-originals.zip"
    digest, size = hashlib.sha256(), 0
    with opener.open(request, timeout=60) as response, destination.open("xb") as target:
        need(response.status == 200, "complete original ZIP response")
        advertised = response.headers.get("Content-Length")
        if advertised is not None:
            need(int(advertised) == SIZE, "complete advertised artifact size")
        while block := response.read(1 << 20):
            size += len(block)
            need(size <= SIZE, "no extra artifact bytes")
            digest.update(block)
            target.write(block)
        final_host = urllib.parse.urlparse(response.geturl()).hostname
    need(size == SIZE and digest.hexdigest() == SHA, "every original ZIP byte")
    destination.chmod(0o644)
    with destination.open("rb") as stream:
        need(hashlib.file_digest(stream, "sha256").hexdigest() == SHA, "complete saved ZIP readback")
    result = dict(status="PASS_EXACT_COMPLETED_ORIGINAL33_ARTIFACT_DOWNLOAD", run_id=RUN,
        run_attempt=1, commit=HEAD, artifact_id=ARTIFACT, bytes=size, sha256=SHA,
        final_response_host=final_host, saved_file=destination.name,
        authorization_or_signed_redirect_retained=False, numerical_qualification_transferred=False)
    save(output / "report.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    download(args.output, os.environ.pop("HEPTATORCH_ARTIFACT_TOKEN", ""))
