# merkle

Deterministic SHA-256 Merkle trees for Raz.

Version 0.2.0 implements domain-separated leaf and branch hashing, overlap-safe root reduction from contiguous leaf hashes, duplicate-last handling for odd levels, and constant-time proof verification. Tree construction and proof verification use caller-provided workspace and perform no hidden allocation.
