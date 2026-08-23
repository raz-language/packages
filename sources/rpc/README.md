# rpc

Transport-neutral bounded RPC framing for Raz.

Version 0.1.0 defines a compact checksummed binary wire format with zero-copy streaming decode, request/response/notification/error kinds, caller-owned pending-request tables with deadline expiry, and deterministic capped retry policy. The package does not prescribe TCP, QUIC, or an event loop.
