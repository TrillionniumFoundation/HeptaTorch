# Independent-prefix pip refusal, retained before explicit-target recovery

The first independent prefix copy completed. All 17482 copied file bytes and
modes matched their shared original files, with distinct physical file identities;
the shared prefix was re-read unchanged. The relocated interpreter ran correctly
with every sys.path entry inside its own prefix.

The actual pip command then exited 1 with the copied Debian externally-managed
environment marker. Its entire 1024-byte stderr, empty stdout, exact request,
exit receipt and authoritative outer job failure are retained here. The old
rebuild report's actual_pip_executed=false field was assigned only after success;
the actual child receipt is authoritative and says started=true, exit_code=1.
Neither that old report nor its failed process is rewritten.

The independent sysconfig inspection also found that --prefix would select a
local/dist-packages directory outside the active site-packages location. The new
recovery therefore uses a fresh explicit --target directory and the fixed
official URL, hashes, --no-deps, --no-compile and a genuine pip --report. It
validates the complete installed file population and an exact one-to-one mapping
to the isolated copied prefix. All unrelated Python, Torch and support files
must retain their complete physical identities. The old shared prefix is never
installed into.

The frozen custody reader has exactly one support requirement: NumPy 2.3.5 from
the pinned official URL/filename with its exact SHA256 and requested=true. All
Torch provenance, immutable wheel, mapped CPU code, interpreter and original
eleven checks remain required and unchanged. No local URL or matching-hash
exception is introduced.

At this commit the explicit-target recovery job is only launched. The original
F64 numerical/Owner gate has run zero native sessions and is still unqualified.
