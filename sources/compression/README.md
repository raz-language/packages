# compression

Stable package-level compression APIs for Raz.

Version 0.1.0 exposes independent LZ4 block compression/decompression through caller-owned buffers while reusing the optimized standard-library implementation. The package boundary lets applications depend on compression explicitly without coupling manifests to low-level `std::compress` module layout.

## Design rules

- No hidden output allocation.
- Compression state is reusable across blocks.
- Decompression validates malformed/truncated blocks and output capacity.
- The package API is stable independently of the internal stdlib layout.
