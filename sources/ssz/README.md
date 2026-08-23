# ssz

SimpleSerialize primitives and tree hashing for Raz.

Version 0.1.0 includes canonical little-endian boolean/integer readers and writers, bounded raw-byte operations, SSZ chunk merkleization with explicit limits, zero-padding to the next power of two, and list-length mixing. All operations use caller-owned memory.
