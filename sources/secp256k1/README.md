# secp256k1

Strict secp256k1 key and signature wire validation for Raz.

Version 0.1.0 validates private-scalar bounds, SEC 1 compressed/uncompressed and x-only public-key encodings, strict DER ECDSA signatures, scalar ranges, and low-S normalization policy. It does not implement secret-dependent curve arithmetic, signing, recovery, or verification; those operations require an audited constant-time arithmetic backend.
