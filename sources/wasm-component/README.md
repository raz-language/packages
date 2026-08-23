# wasm-component

Allocation-free WebAssembly Component Model binary inspection for Raz.

Version 0.1.0 discriminates core modules from component binaries, decodes canonical unsigned LEB128 values, iterates bounded sections, and validates UTF-8 names. It is a structural binary reader rather than a component linker, Canonical ABI implementation, or runtime.
