# Complete original and failed-candidate object/link diagnosis

The actual diagnostic completely read all 128 objects and their 128 source files, restored and reread all 207 original archive members, and recomputed both complete stack graphs. The complete 10,599,437-byte result is retained losslessly in the gzip/base64 envelope; both gzip CRC/ISIZE and whole SHA-256 were checked independently after transport.

The original 16,777,216-byte native image was reconstructed exactly. Only inter-object alignment 16 reproduced all original bytes. Under that observed layout, the first R54 candidate had 16,781,505 text bytes, a final text end at 16,786,018, and a projected 16,789,504-byte image: 12,288 bytes over the unchanged 16 MiB limit. This diagnoses the previous linker failure and motivated the three subsequent compact metadata loops. This diagnostic did not execute the compiler, linker, or native program and does not qualify that failed candidate.
