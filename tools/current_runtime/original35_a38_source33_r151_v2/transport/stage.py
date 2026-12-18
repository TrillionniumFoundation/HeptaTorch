"""Recover one immutable published overlay with TLS and complete byte identities.

This transport stage neither executes the overlay nor changes a prior candidate.
The destination is created exclusively. Existing matching bytes are read back;
existing different bytes are a hard failure.
"""
import base64
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import ssl
import stat
import urllib.request

HERE = Path(__file__).resolve().parent
COMMIT = "624ef8ed6d90a00ba37a079dbd790e6656d95303"
URL = ("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"
       + COMMIT + "/reports/original35_a38_source33_r151_v2/overlay-package.json.gz.base64")
DESTINATION = Path("/data/heptatorch-original35-a38-source33-r150-v1/overlay-package-r151-v2.json.gz")
PINS = {
    "base64": {"bytes": 2743197, "sha256": "3b974209d89f3f623c0d7a01335adfc989ae1204a06d4147d62f38e448c03efc"},
    "gzip": {"bytes": 2057395, "sha256": "059ec8b171485839a35ee25696e08ec96c08527060fc4d567235379c80d82be8"},
    "package": {"bytes": 6485361, "sha256": "399e178c4e7f8b715368a881fd0987a0535b90fbbb8d811a813ad9920cdd030e"},
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("the immutable transport URL must not redirect")


def regular_read(path, expected):
    need(stat.S_ISREG(path.lstat().st_mode), "existing path must be a regular file")
    raw = path.read_bytes()
    need(pin(raw) == expected, "existing complete file identity differs")
    return raw


def main():
    request_raw = (HERE / "request.json").read_bytes()
    request = json.loads(request_raw)
    need(request == {"schema": "heptatorch.original35.a38-source33-immutable-overlay-transport.r151.v1",
                     "commit": COMMIT, "url": URL, "destination": str(DESTINATION),
                     "pins": PINS, "native_execution": False, "Torch_execution": False,
                     "source33_execution": False}, "complete fixed transport request")
    report = {"request": pin(request_raw), "commit": COMMIT, "url": URL,
              "destination": str(DESTINATION), "native_execution": False,
              "Torch_execution": False, "source33_execution": False,
              "downloaded": False, "destination_created": False}
    try:
        if DESTINATION.exists() or DESTINATION.is_symlink():
            compressed = regular_read(DESTINATION, PINS["gzip"])
        else:
            opener = urllib.request.build_opener(
                NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
            req = urllib.request.Request(URL, headers={"User-Agent": "HeptaTorch-immutable-source-transport"})
            with opener.open(req, timeout=45) as response:
                need(response.status == 200 and response.geturl() == URL,
                     "successful exact immutable HTTPS URL")
                encoded = response.read(PINS["base64"]["bytes"] + 1)
            need(pin(encoded) == PINS["base64"], "entire published base64 file identity")
            compressed = base64.b64decode(encoded.strip(), validate=True)
            need(pin(compressed) == PINS["gzip"], "entire decoded gzip identity")
            with (HERE / "published-overlay.base64").open("xb") as handle:
                handle.write(encoded)
            with (HERE / "downloaded-overlay.json.gz").open("xb") as handle:
                handle.write(compressed)
                handle.flush()
                os.fsync(handle.fileno())
            report["downloaded"] = True
        with gzip.GzipFile(fileobj=io.BytesIO(compressed), mode="rb") as archive:
            package = archive.read(PINS["package"]["bytes"] + 1)
            need(archive.read(1) == b"", "complete gzip stream EOF")
        need(pin(package) == PINS["package"], "entire decompressed package identity")
        if report["downloaded"]:
            try:
                os.link(HERE / "downloaded-overlay.json.gz", DESTINATION)
                report["destination_created"] = True
            except FileExistsError:
                pass
        need(regular_read(DESTINATION, PINS["gzip"]) == compressed,
             "complete destination readback equals downloaded immutable package")
        report.update(status="PASS_COMPLETE_IMMUTABLE_OVERLAY_TRANSPORT", gzip=pin(compressed),
                      package=pin(package), destination_whole_readback=True)
    except BaseException as error:
        report.update(status="FAIL_IMMUTABLE_OVERLAY_TRANSPORT",
                      error={"type": type(error).__name__, "message": str(error)})
        raise
    finally:
        (HERE / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
