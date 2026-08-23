# http3

Bounded HTTP/3 framing primitives for Raz.

Version 0.1.0 implements RFC 9114 frame encoding/iteration, SETTINGS pairs, unidirectional stream-type prefixes, and request/response frame-order validation on top of the `quic` package. QUIC connection lifecycle, TLS, QPACK field compression, and socket I/O remain transport-adapter responsibilities.
