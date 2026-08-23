# mmap

Owned anonymous virtual-memory mappings for Raz.

Version 0.1.0 provides explicit protection transitions, checked reads and writes, optional page locking, deterministic cleanup, and caller-visible mapping state. It uses the portable Raz runtime page boundary and does not hide file I/O or heap allocation.
