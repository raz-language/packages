# decimal

Checked deterministic fixed-scale decimal arithmetic for Raz.

Version 0.1.0 stores a signed 64-bit coefficient plus an explicit decimal scale, supports normalization, exact rescaling, checked add/subtract, and comparison, and rejects overflow or lossy scale reduction explicitly.

The package intentionally avoids floating-point arithmetic, making it suitable for financial amounts, protocol fields, accounting, and other deterministic applications where binary floating point is inappropriate.
