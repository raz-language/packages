# rlp

Canonical Recursive Length Prefix encoding for Raz.

Version 0.1.0 provides a transactional bounded writer and zero-allocation reader with nested-list entry. The decoder rejects truncated values, leading-zero length fields, long forms below 56 bytes, and non-canonical single-byte strings.
