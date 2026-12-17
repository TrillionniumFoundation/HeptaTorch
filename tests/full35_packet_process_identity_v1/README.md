# Independent identities for the original cat4 and base270 packet launchers

`full35_packet_process_identity.py` adds the independent process identities and
complete wire population needed by the family-word observation join. It does
not qualify the original cat4 or base270 numerical populations by itself.

## Integration

Load the exact original transport module before any child starts. The helper
validates every loaded original function and class method against its complete
fixed source, plus the complete original packet reader and its literal globals.
Call:

```python
binding = identity.bind_transport(
    actual_transport_module,
    kind="cat4",  # or "base270"
    capture_directory=new_directory,
    binary=actual_image,
    expected_image_sha256=qualified_image_sha256,
    bind=complete_source_custody_reader,
)
```

Execute the unchanged suite using its original imported `execute` alias or
`NativeTransport` class. Then pass the complete independently obtained original
`transport.json` path population to `binding.finish(paths)`. The parent and final
reader call `identity.readback_population(capture_directory, paths, bind)` and
compare the full returned value with strict JSON types. On an unsuccessful
original suite, call `binding.abort(error)` and retain its failure directory.

Only that module's `subprocess` global is temporarily proxied. Each real Popen
call receives the original arguments. The proxy immediately reads the child’s
live `/proc/<pid>/stat` and returns the same Popen object. It restores the original
module binding before qualification. An observation failure after Popen returns
is deferred until the original function has received its child and executed its
own cleanup. A failure while recording that error also prevents qualification.

The full readback reopens the original transport, every actual request and
response byte, each original per-frame file, live birth record and original
terminal. It executes the original pure packet parser, checks the original
base270 inverse patches and refuses missing, extra or duplicated process and
transport paths. Duplicate request bodies retain their full occurrence counts.
The returned `expected_native_processes` contains independent PID, birth tick,
actual image, exit and wire multiplicities; none is copied from a hardware trace.

All original numerical, Owner, rollback, frame-size and timeout assertions remain
in the original functions. This helper does not replay or replace them. It keeps
the entire original resource identity basis fixed at 20,616 bytes, SHA256
`e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b`.

## Controls completed in this revision

The actual controls used a small explicitly synthetic C packet server and an
explicitly synthetic empty Owner. Eight real operating-system children produced
nine complete original transport frames. Two successful populations used each
unchanged original transport; two extra children verified that observation and
failure-recording errors preserve original cleanup ownership. Thirty-two
negative controls rejected altered loaded code or globals, lost or additional
processes, changed births, truncated streams, invalid JSON types and incomplete
wire populations. Repeated wire hashes were counted with their multiplicity.

No HIA or Torch process was executed by these controls. No original numerical
case, original Owner case or complete original35 qualification is claimed.

`process_controls.py` consumes a fresh staging root with `original-cat4/` and
`original-base270/` from the included complete fixed basis files, and the two
identity helpers under `repository/tools/current_runtime/successor_image16_v1/`.
Run it with `--root STAGING --output NEW_OUTPUT --binary-root NEW_EXECUTABLE_DIR`.
The output directory must be new; the executable directory must permit execution.

The complete original source binding report, actual control report and original
tool terminal are preserved alongside a full archive of all control bytes.
