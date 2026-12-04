---
name: optimize-gemm-performance
description: Implement and optimize dense CPU matrix-matrix multiplication (GEMM, C := alpha A B + beta C) with the FLAME/BLIS (GotoBLAS) methodology. Use when building or tuning SIMD micro-kernels, register or cache blocking, data packing, loop ordering, or multithreaded GEMM in C, C++, Rust, or similar systems languages, or when GEMM throughput is far below the machine's measured peak.
---

# Optimize GEMM Performance

Build a correct, measured GEMM from a reference implementation toward a cache-aware,
register-blocked, packed, multithreaded kernel. Follow the LAFF-On PfHP/BLIS progression:
establish the model, optimize the micro-kernel, then feed it with packed panels.

Prefer an existing tuned BLAS for production general-purpose GEMM unless there is a concrete
reason to implement one: education, a missing platform, a specialized shape, or a library
integration constraint. State the reason before replacing a library.

## Workflow

1. Fix the contract: storage order and leading dimensions, transpose flags, `alpha`/`beta`
   semantics, element type, edge sizes, numerical tolerance, target ISA, and thread budget.
2. Build a scalar reference and a benchmark harness before optimizing. Verify every variant
   against the reference, including prime dimensions, non-tight leading dimensions, transpose
   flags, and `K == 0`/`alpha`/`beta` edge cases.
3. Compute the machine's measured peak and the library baseline (BLIS, OpenBLAS, MKL, or
   vendor BLAS). Measure GFLOPS as `2*M*N*K / elapsed_seconds / 1e9` for real floating-point
   types; complex, half, bf16, and int8 need different FLOP accounting.
4. Choose the smallest implementation that meets the need:
   - fixed, tiny, or shape-specialized sizes: a direct unblocked or register-blocked kernel
   - general dense sizes: the BLIS five-loop nest with packing
   - batched or strided cases: adjust packing and loop structure rather than forcing GEMM
5. Add cache blocking (`MC`, `NC`, `KC`) so the active A block and B panel fit the target
   caches, then design an `MR x NR` micro-kernel that keeps the C micro-tile in registers and
   streams A and B. Size it from the ISA register file; verify FMA and no spills in assembly.
6. Add packing. Pack A into `MR`-row column panels and B into `NR`-column row panels;
   zero-pad fringes and keep the micro-kernel branch-free.
7. Parallelize a loop that partitions C (normally the `IC` or `JR` loop around the
   micro-kernel). Do not parallelize the `PC` reduction over shared C without per-thread
   accumulation and a reduction. When parallelizing `IC`, give each thread its own A packing
   buffer; when parallelizing `JR`, pack the shared A block once and synchronize.
8. Tune block sizes empirically on the target machine. Re-run correctness, then measure
   across small, cache-resident, and memory-bound sizes and across thread counts.

Read [references/gemm-optimization-guide.md](references/gemm-optimization-guide.md) before
choosing micro-kernel dimensions, block sizes, packing layouts, or a parallelization strategy.

## Correctness and Numerical Guardrails

- Preserve the exact `C := alpha*A*B + beta*C` contract, including `K == 0` behavior that
  returns `beta*C`, `beta == 0` behavior that must not read uninitialized C, and `alpha == 0`
  behavior that can skip the product.
- Treat FMA and loop reordering as numerically different from the scalar reference. Test with
  a tolerance scaled by `K` and the input magnitudes, not exact equality.
- Do not assume dimensions are multiples of `MR`, `NR`, `MC`, `NC`, or `KC`.
- Never write past the valid rows or columns of C when processing a fringe micro-tile.
- Check allocation and index arithmetic for overflow. Keep leading dimensions and element
  counts in a wide enough integer type.
- Do not claim a speedup without repeated before-and-after measurements on the same machine,
  compiler, flags, and thread count.

## Output

Report:

1. contract, target machine, ISA, compiler flags, and thread count
2. reference and benchmark methodology, including measured peak and library baseline
3. chosen structure: micro-kernel dimensions, block sizes, packing layout, parallel loop
4. correctness evidence across edge, randomized, and multithreaded cases
5. GFLOPS and percentage of measured peak by size regime
6. remaining bottleneck and the next controlled tuning experiment
