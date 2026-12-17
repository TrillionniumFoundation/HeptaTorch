# Common2778 original process-mode restoration v5

The original P8 process supervisor is an unchanged 9,586-byte file with SHA256 36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523 and observed mode 0600. The prior v4 restoration preserved all 93 source files but refused the supervisor because its unspecified mode defaulted to 0644. The full refusal stream remains here.

This successor explicitly pins the observed 0600 supervisor mode and uses fresh source/output roots. The entire v4 script is recovered by the three declared changes. All original numerical, Owner, installation and resource rules remain unchanged. This source derivation does not claim that the plan or any numerical gate has run.
