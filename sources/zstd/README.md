# zstd

Bounded Zstandard frame support for Raz.

Version 0.1.0 parses RFC 8878 frame headers, emits valid single-segment frames with raw blocks, and decodes raw and RLE blocks using caller-owned buffers. Entropy-coded compressed blocks and dictionaries return explicit unsupported errors rather than silently accepting partial data.
