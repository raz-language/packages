# uring

Allocation-free io_uring-style operation and queue primitives for Raz runtimes.

Version 0.1.0 provides validated operation descriptors, opaque user-data correlation, bounded submission and completion rings, wraparound behavior, and explicit caller-owned storage. It models the stable queue contract; a platform runtime remains responsible for lowering descriptors into kernel SQEs and entering the Linux ring.
