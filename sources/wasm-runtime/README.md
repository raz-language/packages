# wasm-runtime

Bounded WebAssembly core execution primitives for Raz.

Version 0.1.0 locates defined function bodies in core modules and executes parameter-free i32/i64 numeric bodies with caller-owned locals and operand stacks. It supports constants, locals, drop, zero tests, and wrapping arithmetic/bitwise operations with explicit traps and type checks. Imports, calls, structured control flow, linear memory, tables, references, floating point, SIMD, exceptions, and WASI remain future runtime layers and return unsupported errors rather than being approximated.
