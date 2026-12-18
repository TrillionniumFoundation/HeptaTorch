# Finite source census correction and original execution checkpoint

The original job `1a28b2ead95-774e-669b` has an authoritative succeeded / exit 0
terminal. It records 447 stdout bytes and zero stderr bytes, complete and
durable, without a timeout or truncation. Its complete reports and streams
have not yet been returned by the later SSH reads in this checkpoint. The
352.799-second creation-to-terminal-publication span is not a measured bind
CPU time. The original execution, input tree, and output were not changed or
restarted.

An independent review found an additional census boundary in its 9,597-byte
wrapper: filtering a recursive listing into files and directories can ignore
an extra FIFO or socket. The 6,313-byte source-only deployment copier similarly
filters special files and also ignores an unlisted empty directory. Every
declared file still receives the original full-byte, exact-mode, link-count
and physical-identity reads; this is an extra-entry rejection gap. No extra
special file was observed in the actual desktop input tree.

Two separate, undeployed source candidates add explicit ordinary-file or
directory checks and exact nested directory population. Each has a complete
one-span inverse to its observed original. Their fixed runtime source,
original supervisor, budgets, reference comparison, and original reader
remain unchanged. These candidates retain the original output constants as
source comparison artifacts; they are not new execution requests.

The first finite test attempted a filesystem socket and received the local
environment's PermissionError. Its source, exit 1, complete empty stdout and
670-byte stderr remain intact. No privilege change or alternate host was used.
The next finite test executed six cases successfully, retaining an actual
FIFO counterexample and explicitly marking sockets as type-predicate-only
coverage. A second independent check then extracted and evaluated the actual
four census expressions from the two originals and two candidates. All seven
filesystem cases passed, including the actual FIFO and empty-directory
counterexamples, missing and extra ordinary files, a symlink, and restoration.

No candidate copier or complete binding was run by these controls. They do
not confer pair, profile, compiler, native, Torch or numerical qualification.
