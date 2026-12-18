# Exact Python 3.12.16 reference runtime

This package supplies the interpreter required by the existing original35 reference-environment gates. It copies the actual CPython 3.12.16 runtime already executing in the workspace into an independent directory. It does not replace a system interpreter or change any original version gate.

`package.py` inventories and packages the entire selected runtime prefix, including its interpreter, standard library, native standard-library extensions, libraries, headers, manuals, licenses and internal relative links. Installed `site-packages` and generated `__pycache__` directories are explicitly excluded. These exclusions prevent unrelated installed application packages and regenerated caches from becoming part of the independent reference interpreter. Every included regular file is read in full before packing, while packing and after packing; the full population, modes, link targets and source physical identities must remain unchanged.

`deploy.py` accepts the caller-fixed whole archive size/SHA256 and member-manifest SHA256. It verifies XZ integrity and reads every TAR member. It creates only a previously absent independent destination, rejects duplicate or escaping paths and links, preserves every declared mode, and independently rereads the complete deployed population. The actual relocated interpreter must report 3.12.16 and its new prefix under `-I -S -B`, and load the required standard-library C extensions. The entire runtime is reread after that process and must be physically unchanged. Complete requests, streams and terminal records are retained.

## Actual local result

The complete local migration exited 0. The actual isolated interpreter reported `3.12.16 (main, Dec 8 2026, 22:30:23) [Clang 23.1.3]`. The deployed tree contains 4,272 entries: 3,104 regular files totaling 126,502,630 bytes, 119 directories and 1,049 internal relative links. All included entries were checked before and after the actual probe. The immutable archive is 33,196,128 bytes, SHA256 `5635e66b37c5cbc87e06de971ffec4bb6e92feed6a155018039ca9336df4700b`. The full manifest is 1,884,494 bytes, SHA256 `e7aa2de3bf3e5fdb02486a46a45fc1588762c3f088dfa0b7203f6433ddb3f2cc`.

The complete local deployment report is 1,740,456 bytes, SHA256 `c62c14836c2cda14783e88ee7b413295dc2c9ca7367a958015dec9d297f9f9ee`. The archive, full compressed manifest and deployment report, full probe request/streams/terminal and original transport observations are under `reports/python31216_reference_runtime_v1/runtime-package-v1/`.

A direct staged upload to desktop returned `Broken pipe (os error 32)` before publication. Only that uncommitted upload was explicitly aborted. Its original operation identity, offsets and full responses are retained. The complete fixed Git archive supports a fresh immutable download into a separately named destination.

## Remaining reference qualification

This result qualifies the local relocated CPython runtime only. A desktop deployment must still run the same whole-member checks and actual interpreter probe. The two complete independent official Torch installations, all 12,567 immutable wheel members per installation, original seven reference processes, six Generator consumers, 33 source gates and original numerical populations remain required. No Torch numerical work or HIA native program ran in this packaging/probe increment; it grants no original35 or full-PyTorch qualification.

