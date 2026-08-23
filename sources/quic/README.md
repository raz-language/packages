# quic

Bounded QUIC wire primitives for Raz.

Version 0.1.0 implements RFC 9000 variable integers, version-independent packet-header inspection, and transport-parameter iteration/encoding with caller-owned buffers. Packet protection, TLS 1.3, loss recovery, congestion control, sockets, and connection lifecycle belong to a transport adapter and are intentionally outside this wire-core release.
