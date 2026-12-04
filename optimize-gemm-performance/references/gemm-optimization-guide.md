# GEMM Optimization Guide

## Contents

- Contract and notation
- Performance model
- Optimization ladder
- Micro-kernel design
- Five-loop nest and packing
- Block-size selection
- Multithreading
- Validation and benchmarking
- Diagnosis
- Review checklist

## Contract and notation

Optimize for the exact operation the caller needs:

```text
C := alpha * A * B + beta * C
```

`A` is `M x K`, `B` is `K x N`, and `C` is `M x N`. Fix the storage convention before writing
any kernel. This guide uses the BLAS/LAFF column-major convention:

```c
#define A(i, p) A[(p) * ldA + (i)]
#define B(p, j) B[(j) * ldB + (p)]
#define C(i, j) C[(j) * ldC + (i)]
```

with `ldA >= M`, `ldB >= K`, and `ldC >= M`. Leading dimensions may be larger than the
logical dimensions, so never assume that a column is tightly packed against the next one.

If the caller uses row-major storage, choose one explicit strategy:

- Compute `C^T = alpha*B^T*A^T + beta*C^T` with a column-major kernel, swapping the roles of
  `A` and `B` and swapping `M` and `N`. Forward `alpha` and `beta` unchanged. After the swap,
  the original B is the logical left operand and the original A is the logical right operand;
  the streamed operand is the logical left operand and the broadcast operand is the logical
  right operand. Choose `MR`/`NR` for the swapped orientation and re-check edge handling.
- Write the corresponding row-major kernel. Keep one convention in the micro-kernel rather
  than mixing indexing macros.
- Transpose once into a packed buffer when the extra memory and copy are justified.

Do not silently reinterpret row-major pointers as column-major.

### Transpose flags and packing

The packing formulas later in this guide assume `op(A) = A` and `op(B) = B`. If the API
supports transpose flags, the packed micro-kernel still wants canonical `M x K` and `K x N`
operands. Read the source with the indices swapped:

| Caller case | Packed A source | Packed B source |
|---|---|---|
| `NoTrans` A, `NoTrans` B | `A(i, p)` | `B(p, j)` |
| `TransA` | `A(p, i)` | `B(p, j)` |
| `TransB` | `A(i, p)` | `B(j, p)` |
| `TransA`, `TransB` | `A(p, i)` | `B(j, p)` |

Here `i`, `j`, and `p` index the logical `op(A)`, `op(B)`, and the shared dimension. For
example, with `TransA`, the A packing loop reads `A(pc + p, ic + panel*MR + i)` instead of
`A(ic + panel*MR + i, pc + p)`; with `TransB`, the B loop reads
`B(jc + panel*NR + j, pc + p)` instead of `B(pc + p, jc + panel*NR + j)`. Use the caller's
actual dimensions and leading dimensions; the source strides differ from the no-transpose
case. Negative strides require an explicit copy or index remap before packing. Do not feed a
transposed operand to a packing routine that assumes the no-transpose layout.

### Index and allocation types

The pseudocode sometimes uses `int` for readability. Production code should use `size_t`,
`int64_t`, or `ptrdiff_t` for dimensions, leading dimensions, offsets, allocation sizes, and
FLOP counts. Check `MC*KC*sizeof(T)`, `M*K`, and `2*M*N*K` for overflow before using them; a
32-bit `int` overflows around 2^31 elements and much earlier when multiplied by `sizeof(T)`.

Handle the scalar edge cases before tuning:

- `beta == 0`: do not read `C`; initialize accumulators to zero.
- `beta == 1`: load `C` directly.
- Other `beta`: scale `C` on load, or make a separate pass if that is cheaper for the shape.
- `alpha == 0`: the result is `beta * C`; skip the product entirely.
- `alpha == 1`: fold nothing; the packed A elements can be used directly.
- Other `alpha`: either fold `alpha` into A during packing or scale `C` after accumulation.
  Folding changes floating-point rounding relative to applying `alpha` after the product.
  Document the intended semantics and test with a tolerance.
- `K == 0` (or a zero-length `kc` block): the result is `beta * C`, even when `alpha != 0`.
  The outer routine must still apply `beta` (zero C when `beta == 0`); do not return early
  without scaling C. A micro-kernel with `kc == 0` should also skip the rank-1 loop and apply
  `beta`.

For strict BLAS-reference behavior, apply `alpha` after the product and `beta` on the C load.
Folding `alpha` into packed A is usually faster and is acceptable when the caller permits
reassociation. Do not change the contract silently.

## Performance model

Count useful floating-point work as:

```text
FLOPs = 2 * M * N * K
GFLOPS = FLOPs / (elapsed_seconds * 1e9)
```

The nominal compute ceiling is:

```text
peak_GFLOPS = cores * clock_GHz * vector_lanes * fma_units_per_core * 2
```

The factor of two is one multiply and one add per FMA. `vector_lanes` is the number of
elements of the working type in a SIMD register. `fma_units_per_core` and the sustainable
clock vary by microarchitecture, power limit, and instruction mix. Treat the formula as a
starting ceiling, not a promise:

- Measure a simple FMA loop or use the vendor's documented peak for the target SKU.
- Record whether turbo, AVX-512 frequency licensing, or power capping is active.
- Compare against a tuned library on the same machine. A library result is a more useful
  baseline than a theoretical number that no real kernel can reach.

Arithmetic intensity explains the optimization target:

- A micro-tile of `MR x NR` accumulating over `K` performs `2*MR*NR*K` FLOPs while moving
  roughly `(MR + NR)*K` elements, or `(MR + NR)*K*sizeof(T)` bytes, from cache to registers.
  Its intensity is approximately `2*MR*NR / ((MR + NR) * sizeof(T))` FLOPs per byte. Larger
  tiles improve this ratio until registers spill.
- A whole GEMM has a minimum data footprint of roughly `(M*K + K*N + M*N)*sizeof(T)` bytes.
  With ideal reuse, that is the DRAM traffic; without it, A and B are fetched repeatedly.
  Large square matrices therefore become compute-bound; small or skinny matrices are often
  memory-bound or dominated by packing and C traffic.
- The roofline limit is `min(peak_compute, peak_bandwidth * intensity)`. If the measured
  GFLOPS is near the bandwidth limit, a faster micro-kernel will not help.

### Type scope

The formulas and register budgets in this guide assume real floating-point types (`float`,
`double`). Complex types double the element storage and register footprint and need a
different micro-kernel and FLOP accounting; half, bf16, and int8 need different accumulation
types, packing, and peak formulas. Do not reuse FP32/FP64 tile sizes or the `2*M*N*K` FLOP
count blindly.

## Optimization ladder

Follow the progression in *LAFF-On Programming for High Performance*. Each stage should be
correct and measured before adding the next one.

### Stage 0: scalar reference and loop orderings

Write the naive triple loop and all six loop orderings. For column-major C, the `JPI`
ordering (outer `j`, middle `p`, inner `i`) updates one column of C at a time and usually
outperforms the other naive orderings. `PJI` (outer `p`, middle `j`, inner `i`) also accesses
contiguous columns and is often second best. The inner loop should march contiguously down a
column of C and A, not stride across columns.

The lesson is not that one ordering is universally optimal. It is that memory layout and
reuse determine performance before any SIMD or blocking is involved.

### Stage 1: cache blocking

Partition C into `MC x NC` blocks and the shared dimension into `KC` panels. The goal is to
keep the active block of A and panel of B in the intended cache levels while C is streamed
and reused at the micro-tile level.

A simple cost model is:

- A block: `MC * KC * sizeof(T)` bytes, intended for private L2.
- B panel: `KC * NC * sizeof(T)` bytes, intended for shared L3.
- B micro-panel: `KC * NR * sizeof(T)` bytes, intended for L1.
- C micro-tile: `MR * NR` elements in registers during the micro-kernel.

These are targets, not hard requirements. Cache replacement, associativity, prefetchers, and
the C traffic all affect the real working set. Measure before and after each blocking change.

### Stage 2: register blocking

Keep an `MR x NR` micro-tile of C in vector registers and update it with a sequence of rank-1
updates over the `KC` dimension. The micro-kernel is the unit of computation; cache blocking
and packing exist to feed it at register speed. See [Micro-kernel design](#micro-kernel-design).

### Stage 3: packing

Copy the active A block and B panel into contiguous temporary buffers with the layout the
micro-kernel wants. Packing removes strides, improves cache-line utilization, enables
predictable prefetching, and avoids TLB and cache-conflict pathologies from large leading
dimensions. See [Five-loop nest and packing](#five-loop-nest-and-packing).

### Stage 4: multithreading

Partition a loop that updates disjoint regions of C. Keep packing buffers private when the
parallel loop causes each thread to pack its own A block, and synchronize whenever a shared
panel is rewritten. See [Multithreading](#multithreading).

### Stage 5: platform tuning

After the structure is sound, consider alignment, software prefetch, huge pages,
non-temporal stores for C when C is large and not reused soon, ISA dispatch, and specialized
small-size kernels. Measure each change; these are second-order compared with a correct
micro-kernel, packing, and blocking.

### Shape specialization

- Small fixed sizes: use a direct kernel or a compile-time-specialized unrolled kernel and
  skip packing when its overhead dominates.
- Batched GEMM: reuse packing buffers across the batch and keep the micro-kernel unchanged.
- Strided or transposed inputs: pack into the canonical layout; do not add stride logic to the
  inner loop.
- Skinny shapes such as `M == 1` or `N == 1`: the operation is closer to GEMV. Use a different
  kernel rather than forcing the full GEMM nest.

## Micro-kernel design

The micro-kernel computes:

```text
C_micro := C_micro + A_micro * B_micro
```

where `A_micro` is `MR x KC`, `B_micro` is `KC x NR`, and `C_micro` is `MR x NR`.

### Register budget

Let `W` be the number of elements per SIMD vector, `N_regs` the number of architectural
vector registers, and `MR` a multiple of `W`. In a column-major C layout, one vector holds
`W` consecutive rows of a C column. The register demand is:

```text
C accumulators: (MR / W) * NR
A vectors:      MR / W
B broadcasts:   1 (or 2 with software pipelining)
```

Keep the total below `N_regs` with headroom for addresses and temporaries:

```text
(MR / W) * NR + (MR / W) + 1 <= N_regs - headroom
```

For a row-major C kernel, swap the roles: make `NR` a multiple of `W`, vectorize along C
columns, and budget `MR * (NR / W)` accumulators plus `NR / W` B vectors and `MR` A broadcasts.

Starting points for common ISAs:

| ISA | Type | Vector registers | Lanes | Starting `MR x NR` | C regs | A regs | B regs |
|---|---|---:|---:|---|---:|---:|---:|
| AVX2 | double | 16 | 4 | `8 x 6` or `12 x 4` | 12 | 2 or 3 | 1 |
| AVX2 | float | 16 | 8 | `16 x 6` or `24 x 4` | 12 | 2 or 3 | 1 |
| AVX-512 | double | 32 | 8 | `24 x 8` or `16 x 14` | 24 or 28 | 3 or 2 | 1 |
| AVX-512 | float | 32 | 16 | `48 x 8` or `32 x 14` | 24 or 28 | 3 or 2 | 1 |
| AArch64 NEON | double | 32 | 2 | `8 x 6` | 24 | 4 | 1 |
| AArch64 NEON | float | 32 | 4 | `16 x 6` or `8 x 12` | 24 | 4 or 2 | 1 |

These are starting points. Compilers reserve registers, calling conventions vary, and some
microarchitectures have different vector widths or FMA port counts. Verify the generated
assembly for spills; a nominally fitting tile can still spill.

Prefer the tile with a little headroom. For AVX2 double, `8 x 6` uses 15 of 16 registers and
leaves one spare; `12 x 4` uses all 16 before address temporaries. The book uses both, but
`8 x 6` is the safer default for a first implementation.

### Rank-1 update pattern

A compact AVX2 double pattern for `8 x 6`:

```c
/* Include <stdint.h> (C) or <cstdint> (C++) for int64_t in production code. */
/* c0j and c1j (j = 0..5) are 12 vector accumulators:
   two 4-row vectors times six columns. */
__m256d c00 = load_C(0, 0); /* or zero when beta == 0 */
__m256d c01 = load_C(0, 1);
__m256d c10 = load_C(1, 0);
__m256d c11 = load_C(1, 1);
/* ... c02..c05 and c12..c15 for the remaining columns ... */

/* Use int64_t or size_t for p, kc, and offsets in production. */
for (int64_t p = 0; p < kc; ++p) {
    const double *ap = &At[p * MR];
    const double *bp = &Bt[p * NR];

    __m256d a0 = _mm256_loadu_pd(ap + 0);
    __m256d a1 = _mm256_loadu_pd(ap + 4);

    __m256d b0 = _mm256_broadcast_sd(bp + 0);
    c00 = _mm256_fmadd_pd(a0, b0, c00);
    c10 = _mm256_fmadd_pd(a1, b0, c10);

    __m256d b1 = _mm256_broadcast_sd(bp + 1);
    c01 = _mm256_fmadd_pd(a0, b1, c01);
    c11 = _mm256_fmadd_pd(a1, b1, c11);

    /* Repeat for columns 2..5. */
}
/* Store c00..c05 and c10..c15 to C. */
```

The exact variable names and unrolling are less important than the invariants:

- Load the C micro-tile once before the `p` loop and store it once after the `p` loop. Never
  reload and rewrite C on every `p` iteration.
- Each `C` accumulator is updated by one FMA per `p`. The accumulators are independent
  dependency chains. If the FMA latency is `L` cycles and the core issues `T` FMAs per cycle,
  keep at least `L * T` independent chains in flight. With 12 accumulators, a 4-cycle latency,
  and two FMA ports, the micro-kernel has enough parallelism.
- Load each A vector once per `p` and reuse it across all `NR` columns.
- Broadcast each B scalar once per `p` and reuse it across all `MR / W` A vectors.
- Keep the inner loop free of branches, bounds checks, and function calls.

### Initialization, alpha, and beta

The micro-kernel should expose one clear policy:

- `beta == 0`: zero the accumulators and skip the C load.
- `beta == 1`: load C into the accumulators.
- Other `beta`: multiply C by `beta` while loading.
- If `alpha` is folded into packed A, the accumulators start from `beta*C` and accumulate
  `alpha*A*B`. If `alpha` is applied later, scale the accumulators or C on output.
- If `alpha == 0`, bypass the kernel and scale C by `beta` directly.
- If `kc == 0`, skip the `p` loop, apply `beta` to C, and store.

Apply `beta` exactly once. If the kernel accumulates across multiple `pc` blocks in C, the
first block should load C as `beta*C` (zeroing without reading C when `beta == 0`), and later
blocks should use `beta == 1`. Alternatively, scale the C block by `beta` once before the
`pc` loop (zero it when `beta == 0`) and use `beta == 1` in every block. Never apply `beta`
twice, and document which convention the caller sees.

### Fringe micro-tiles

`M` and `N` need not be multiples of `MR` and `NR`. The simplest robust scheme:

1. Zero-pad the packed A and B micro-panels to full `MR` and `NR`.
2. Run the full micro-kernel into a local `MR x NR` tile. Initialize valid elements to
   `beta*C` (or zero when `beta == 0`); initialize invalid elements to zero.
3. Copy only the valid `mr_rem x nr_rem` elements back to C. Do not apply `beta` twice.

This keeps the micro-kernel branch-free and prevents out-of-bounds writes. Alternatives are
masked loads and stores on AVX-512 or a separate partial kernel. A scalar fringe loop is
acceptable only when the fringe cost is negligible for the target shapes.

### Assembly and compiler checks

- Compile with optimization enabled and an appropriate target flag; record the exact flags.
- Inspect the micro-kernel assembly for `vfmadd` (x86) or `fmla` (AArch64), not separate
  multiply and add instructions.
- Look for stack loads and stores inside the `p` loop. They usually indicate register
  spilling or an overly large `MR x NR`.
- Check that the compiler did not turn the C load or store into a per-`p` memory operation.
- If the compiler auto-vectorizes a scalar micro-kernel poorly, write explicit intrinsics or
  use a portable SIMD abstraction with a fixed target contract.

### Build configuration

- Build the tuned kernel with optimization and the target ISA enabled, for example
  `-O3 -march=native -mfma -fopenmp` for GCC or Clang on x86. Record the exact flags.
- Do not ship `-march=native` in a binary that must run on other machines. Use runtime
  dispatch or a conservative baseline plus specialized kernels when portability matters.
- Mark non-overlapping pointers `restrict` (`__restrict__`) only when the API contract
  guarantees it. A false promise is undefined behavior.
- `-ffast-math` and similar flags may enable reassociation and change NaN/Inf behavior. Do not
  enable them silently or use them to mask a numerical mismatch.
- Check that the compiler emits FMA instructions and that the micro-kernel loop is not spilled
  after every flag or source change. Re-run correctness and performance tests.

## Five-loop nest and packing

The BLIS/LAFF five-loop nest, the modern formulation of the GotoBLAS approach, partitions the
problem so that each level of the memory hierarchy sees a reusable block:

```text
for jc in 0 .. N step NC:                 # Loop 5: C/B column panels
  for pc in 0 .. K step KC:               # Loop 4: A column panels, B row panels
    pack B[pc:pc+kc, jc:jc+nc] -> Bt      # Bt is kc x nc, L3-resident
    for ic in 0 .. M step MC:             # Loop 3: A row blocks, C row panels
      pack A[ic:ic+mc, pc:pc+kc] -> At    # At is mc x kc, L2-resident
      for jr in 0 .. nc step NR:          # Loop 2: B micro-panels, L1-resident
        for ir in 0 .. mc step MR:        # Loop 1: A micro-panels, streamed
          micro_kernel(kc, At + ir*kc, Bt + jr*kc, C + ...)
```

Use `kc = min(KC, K - pc)`, `mc = min(MC, M - ic)`, `nc = min(NC, N - jc)`, and analogous
remaining sizes for the micro-panels. Never let a remainder write outside the logical matrix.

### Packed layouts

The formulas below are for the no-transpose case. Pack A into a sequence of `MR x KC`
micro-panels. Within one panel, store columns of `MR` contiguous elements:

```text
At[panel * MR * kc + p * MR + i] = A(ic + panel * MR + i, pc + p)
```

For the micro-kernel, the A pointer for micro-panel `ir` is `At + ir * kc`; because `ir`
steps by `MR`, this is the same as `(ir / MR) * MR * kc`.

Pack B into a sequence of `KC x NR` micro-panels. Within one panel, store rows of `NR`
contiguous elements:

```text
Bt[panel * kc * NR + p * NR + j] = B(pc + p, jc + panel * NR + j)
```

For the micro-kernel, the B pointer for micro-panel `jr` is `Bt + jr * kc`; because `jr`
steps by `NR`, this is the same as `(jr / NR) * kc * NR`.

Why this layout:

- The micro-kernel reads `MR` consecutive A values for each `p`, which map to one or more
  full SIMD vectors.
- It reads `NR` consecutive B values for each `p`, which are broadcast one after another.
- Both streams are contiguous across `p`, so hardware prefetchers can follow them.
- Zero-padding the fringe micro-panels keeps the inner loop branch-free.

### Packing rules

- Allocate `At` and `Bt` once outside the loops, or once per thread. Never allocate inside the
  micro-kernel or the `p` loop.
- Align packing buffers to a cache line (64 bytes on most x86 and AArch64 systems). Use
  aligned loads when the layout guarantees alignment; otherwise use unaligned loads.
- Pack with the leading dimensions of the source, not with the logical dimensions.
- Zero-fill any rows or columns beyond `mc`, `kc`, or `nc` in a panel.
- If `alpha` is folded into A, multiply during packing. This costs one multiply per packed
  element and removes a later pass over C.
- If the source A block has a large stride, packing also converts it to the micro-kernel's
  preferred layout. Do not assume the source is contiguous.
- Keep packing cost visible. For small matrices, packing may cost more than it saves; use a
  direct kernel for small or shape-specialized cases.
- Reuse workspace across calls when the API permits. Allocating and freeing `At`/`Bt` on every
  call can dominate small and medium sizes. Document ownership, alignment, thread safety, and
  whether the caller or the library manages the buffers.

### Amortization

The loop order determines how often each packed buffer is rebuilt:

- `Bt` is packed once per `(jc, pc)` and reused for every `ic` block.
- `At` is packed once per `(jc, pc, ic)` and reused for every `jr` and `ir` micro-panel.
- The B micro-panel is read from `Bt` for every `ir` and is intended to stay in L1.
- The A micro-panel is streamed from L2 for every `jr` and is reused across `NR` columns.

If `M` is small, there are few `ic` blocks and B packing is amortized poorly. If `N` is small,
there are few `jr` iterations and A packing is amortized poorly. Consider specializing those
shapes instead of forcing the full nest.

## Block-size selection

The following starting points assume a conventional private-L2, shared-L3 topology. Adjust
for the actual cache sizes, associativity, and core count.

| Example target | `MR x NR` | `KC` | `MC` | `NC` |
|---|---|---:|---:|---:|
| AVX2 double, 32 KB L1, 256 KB L2, 8 MB L3 | `8 x 6` | 256 | 72-96 | 2016-3024 |
| AVX-512 double, 32 KB L1, 1 MB L2, 32 MB L3 | `24 x 8` | 128-256 | 192-384 | 8192-12288 |
| AArch64 NEON double, 32 KB L1, 512 KB L2, 4 MB L3 | `8 x 6` | 256 | 96-176 | 1008-1536 |

The `MC` and `NC` columns are independent starting ranges, not a Cartesian product. Halving
`KC` roughly doubles the affordable `MC` for the same L2 budget. For the B panel, choose `KC`
first, then set `NC` so `KC * NC * sizeof(T)` reaches the intended L3 fraction. The listed
`NC` range assumes the upper end of the `KC` range; halving `KC` requires roughly doubling
`NC` for the same L3 fraction.

Rules of thumb:

- Make `MC` a multiple of `MR` and `NC` a multiple of `NR` when possible, so most micro-tiles
  are full. Still handle the final remainders correctly.
- Choose `KC` so the B micro-panel (`KC * NR * sizeof(T)`) plus the A vectors and C
  accumulators fit comfortably in L1, typically at most half of L1d.
- Choose `MC` so `MC * KC * sizeof(T)` occupies roughly 50-75% of private L2, leaving room for
  C traffic and the B stream.
- Choose `NC` so `KC * NC * sizeof(T)` occupies roughly 50-80% of shared L3. Do not fill the
  cache completely; replacement pressure and C traffic need room.
- Avoid block sizes that are exact powers of two when they map poorly onto cache sets. A
  small non-power-of-two offset or padding can remove conflict misses.
- On a multi-CCX or multi-socket machine, the shared-L3 assumption may be false. Measure
  locality and consider per-CCX B panels or NUMA-aware allocation.
- Treat the table as a search starting point. Sweep `KC`, `MC`, and `NC` independently and
  keep the combination that maximizes measured GFLOPS across the target size range.

Worked example for AVX2 double, `MR=8`, `NR=6`, `KC=256`:

- B micro-panel: `256 * 6 * 8 = 12 KB`, which fits in a 32 KB L1 with room for A vectors.
- A block at `MC=96`: `96 * 256 * 8 = 192 KB`, which is 75% of a 256 KB L2.
- B panel at `NC=2016`: `256 * 2016 * 8 = 4.13 MB`, which is about 52% of an 8 MB L3.

These are plausible starting values, not universal constants. The book's reference laptop used
`MC=72` and `NC=2016` with an `8 x 6` micro-kernel; the smaller `MC` leaves more L2 headroom.

## Multithreading

Parallelize a loop that partitions C so that threads write disjoint tiles. The loops around
the micro-kernel, from outermost to innermost, are `JC` (Loop 5), `PC` (Loop 4), `IC` (Loop 3),
`JR` (Loop 2), and `IR` (Loop 1).

### Candidate loops

- `IC` (Loop 3): partitions C rows and A blocks. Each thread packs its own A block into
  private L2 and shares the B panel in L3. This is a strong default when `M` provides enough
  `MC` blocks to keep all threads busy.
- `JR` (Loop 2): partitions C columns and B micro-panels. All threads share the same A block,
  so each core loads the same A data into its private L2, duplicating it. The granularity is
  usually good because `NC / NR` is large. This works well when `N` is large relative to the
  thread count.
- `JC` (Loop 5): partitions C column panels. It can work for small thread counts, but each
  thread may need its own B panel and A packing, and `N / NC` can be too small for many
  threads.
- `PC` (Loop 4): this is a reduction over K. Every iteration contributes to the same C.
  Parallelizing it requires per-thread partial C buffers and a final reduction, or atomic
  accumulation with a large performance penalty. Avoid it by default.
- `IR` (Loop 1): the per-micro-kernel work is too small. Fork/join overhead and load
  imbalance dominate. Do not parallelize this loop.

### Parallelizing IC with private A buffers

```c
#pragma omp parallel
{
    T *At = alloc_aligned((size_t)MC * KC * sizeof(T));

    for (int64_t jc = 0; jc < N; jc += NC) {
        for (int64_t pc = 0; pc < K; pc += KC) {
            #pragma omp single
            pack_B(...);              /* implicit barrier: Bt is ready */

            #pragma omp for schedule(static)
            for (int64_t ic = 0; ic < M; ic += MC) {
                pack_A(... At ...);   /* private buffer */
                for (int64_t jr = 0; jr < nc; jr += NR) {
                    for (int64_t ir = 0; ir < mc; ir += MR) {
                        micro_kernel(...);
                    }
                }
            }                             /* implicit barrier: all threads done */
        }
    }
    free(At);
}
```

Invariants:

- All threads execute the `jc` and `pc` loops in the same order and encounter the same
  worksharing constructs. The `single` and `for` constructs must be reached by every thread.
- `single` has an implicit barrier at the end, so `Bt` is fully packed before any thread reads
  it. The `for` has an implicit barrier at the end, so no thread starts packing the next `Bt`
  while another thread is still using the current one.
- Each thread has its own `At`. Sharing one `At` buffer across threads is a race, even if each
  thread writes different rows, because the packing loop can overwrite data another thread is
  still reading.
- If `M / MC` is smaller than the thread count, increase parallelism by splitting `JR` inside
  `IC` or by switching to the `JR` parallel loop. Do not assume every thread gets work.
- If `M / MC` is not divisible by the thread count, `schedule(static)` creates imbalance.
  Consider distributing the remainder explicitly or using `schedule(dynamic, 1)`, but measure
  the locality cost of dynamic scheduling.

### Parallelizing JR with a shared A block

```c
#pragma omp parallel
{
    for (int64_t jc = 0; jc < N; jc += NC) {
        for (int64_t pc = 0; pc < K; pc += KC) {
            #pragma omp single
            pack_B(...);

            for (int64_t ic = 0; ic < M; ic += MC) {
                #pragma omp single
                pack_A(...);          /* shared read-only At */

                #pragma omp for schedule(static)
                for (int64_t jr = 0; jr < nc; jr += NR) {
                    for (int64_t ir = 0; ir < mc; ir += MR) {
                        micro_kernel(...);
                    }
                }
            }
        }
    }
}
```

This avoids private A packing but duplicates A in each core's private L2. Measure both
strategies. On chips with large shared L3 and expensive memory bandwidth, `JR` can be better;
on chips with private L2 and enough `M` parallelism, `IC` usually uses the cache hierarchy
more efficiently.

### Threading rules

- Use one parallel region around the outer loops, or at least avoid entering a parallel region
  per micro-kernel. Fork/join overhead is large relative to a micro-kernel.
- Pin threads to physical cores. On Linux, start with `OMP_PROC_BIND=close` and
  `OMP_PLACES=cores`; try `spread` for bandwidth-bound shapes. Avoid SMT siblings for
  compute-bound GEMM unless measurements show a benefit.
- Check for false sharing between per-thread buffers or accumulators. Pad to a cache line and
  keep C tile ownership disjoint.
- On NUMA systems, use first-touch initialization or interleave A/B according to the access
  pattern. A thread should consume data allocated on its local node when possible.
- Report GFLOPS per thread and aggregate GFLOPS. Good aggregate scaling can hide poor
  per-thread efficiency; compare both.
- Verify correctness at 1, 2, 4, and all available threads. A race may not appear at one
  thread count or one matrix size.

The examples use C/C++ intrinsics and OpenMP. In Rust, use a portable SIMD crate such as
`wide` or `pulp`, or `core::simd` on a toolchain that supports `portable_simd`, together with
Rayon or a similar thread pool; the register, packing, and loop-structure guidance is
unchanged.

## Validation and benchmarking

### Correctness oracle

Start with a scalar triple-loop reference. For each optimized variant, compare:

```text
max_abs(C_opt - C_ref) <= tol * scale
scale = abs(alpha) * K * max_abs(A) * max_abs(B) + abs(beta) * max_abs(C)
```

or use a relative Frobenius-norm check. `tol` must account for the accumulation order, FMA,
and the element type; a value based on machine epsilon and `sqrt(K)` or `K` is typical. Do not
use exact equality when FMA or reassociation is enabled.

Use the original input C for `max_abs(C)`, before the call overwrites it. When `beta == 0`,
omit the `C` term from `scale` and compare against a reference that also ignores C. The
sentinel test below checks that the result is independent of C's contents; use a memory
checker to verify that C is not read.

Test at least:

- `M`, `N`, or `K` equal to 0 when the API permits it, and 1, 2, 3, 7, 8, 9, 15, 16, 17, 31,
  32, 33, and prime sizes.
- Sizes just below, at, and above `MR`, `NR`, `MC`, `NC`, and `KC` boundaries.
- Non-tight leading dimensions: `ldA > M`, `ldB > K`, `ldC > M`.
- `alpha` and `beta` in `{0, 1, -1, 0.5, 2}` and at least one arbitrary value.
- `K == 0` with `beta` in `{0, 1, other}`; expected `C = beta*C` (zero when `beta == 0`).
- `beta == 0` with two different sentinel patterns; expect identical results (a correctness
  check, not proof of no-read).
- Random inputs, values with mixed magnitudes, and any documented NaN/Inf policy.
- Multiple thread counts and repeated randomized runs to expose races. Use ThreadSanitizer
  for small configurations where it is compatible with the OpenMP runtime.

If `beta == 0`, initialize C with two different sentinel patterns and confirm the results are
identical. The sentinel comparison alone cannot prove that C was not read; use Valgrind or
MemorySanitizer with uninitialized C storage when you need that evidence. If `alpha == 0`,
verify the product is skipped or at least produces the correct result.

### Benchmark methodology

- Warm up, run enough iterations to dominate timer noise, and report the median of repeated
  samples plus the spread. Do not report a single run.
- Time only the GEMM call. Exclude input generation, output validation, and one-time buffer
  allocation unless you explicitly report end-to-end time. If workspace is allocated per call,
  report both kernel-only and end-to-end time; small and medium sizes can be dominated by
  allocation.
- Prevent dead-code elimination by consuming the result after the timed region, for example by
  checksumming C and printing or returning the checksum.
- Pin threads and record `OMP_NUM_THREADS`, `OMP_PROC_BIND`, and `OMP_PLACES`.
- Record the CPU model, core count, cache sizes, compiler version, optimization flags, ISA
  flags, governor, and turbo state.
- Sweep small cache-resident sizes, medium sizes around L2/L3 capacity, and large
  memory-bound sizes. Include rectangular shapes such as `1 x N`, `M x 1`, small `K`, and
  large `K`.
- Compare against a tuned library on the same machine. Report both GFLOPS and percentage of
  the measured peak; a raw speedup over the naive baseline is not enough.
- Re-run correctness after every tuning change. A faster wrong kernel is not an optimization.

Useful Linux commands:

```bash
lscpu
perf stat -r 5 -e cycles,instructions,cache-references,cache-misses,\
L1-dcache-load-misses,LLC-load-misses,dTLB-load-misses -- ./bench
perf record -g -- ./bench
perf report
```

Event names and permissions vary by CPU and kernel. Confirm with `perf list` before relying on
a counter.

## Diagnosis

| Symptom | Likely cause | Next check |
|---|---|---|
| Very low GFLOPS, flat across sizes | Scalar inner loop, no FMA, no register blocking | Inspect assembly for `vfmadd`/`fmla`; confirm optimization and target flags; check `MR x NR` |
| Good small-size performance, collapse at larger sizes | Missing packing or cache blocking; TLB and cache misses | Add packing and `MC`/`NC`/`KC`; check `ldA`/`ldB`/`ldC` strides; measure cache and TLB misses |
| Performance sensitive to matrix size | Block sizes not tuned; L2/L3 conflict misses; C traffic | Sweep `MC`, `NC`, `KC`; pad buffers; check associativity and C read/write traffic |
| Sharp drop at powers of two | Cache set conflicts or 4K aliasing | Pad leading dimensions or packing buffers; offset allocations; compare nearby sizes |
| Micro-kernel fast alone, slow in full GEMM | Packing overhead, poor amortization, or wrong loop order | Measure packing cost separately; check `M`/`N` block counts; adjust loop order |
| Good single-thread, poor scaling | Memory bandwidth, shared L3 contention, load imbalance, false sharing, frequency throttling | Scale threads one at a time; inspect LLC misses and bandwidth; check scheduling and private buffers |
| Wrong results only with threads | Shared `At` buffer, missing barrier, or `PC` race | Use private A buffers; add/verify barriers; never parallelize `PC` without reduction |
| Illegal write or crash on edge sizes | Fringe micro-tile writes past C | Zero-pad panels; accumulate into a local tile; copy only valid elements |
| Numerical mismatch versus reference | FMA, reassociation, or `alpha`/`beta` handling | Compare with scaled tolerance; test `alpha`/`beta` edges; try applying alpha after the product |
| No speedup over a tuned library | Library already uses a better micro-kernel, blocking, or threading | Check whether the goal is education, portability, or a specialized shape; avoid claiming a win without a fair baseline |

## Review checklist

- [ ] Contract and storage order documented
- [ ] Scalar reference and randomized/edge tests pass
- [ ] `alpha`/`beta` semantics, including `K == 0` and `beta == 0`, are correct
- [ ] Non-tight leading dimensions and transpose flags tested
- [ ] Micro-kernel `MR x NR` fits the register file; no spills; FMA present
- [ ] C micro-tile loaded once and stored once per `KC` block
- [ ] Packing handles fringes with zero padding and no out-of-bounds writes
- [ ] Packing buffers are allocated once, aligned, and private when required
- [ ] Workspace ownership, lifetime, and alignment documented
- [ ] Five-loop order amortizes packing
- [ ] Block sizes are tuned on the target machine
- [ ] Parallel loop partitions C; reduction loop is not raced
- [ ] Shared B panels are synchronized; private A buffers are used where needed
- [ ] Benchmarked across size regimes and thread counts
- [ ] Measured peak and library baseline reported
- [ ] No fabricated speedup claims

## Source

The progression and five-loop/packing structure follow *LAFF-On Programming for High
Performance* by Robert van de Geijn, Margaret Myers, and Devangi Parikh (UT Austin FLAME
group), <https://www.cs.utexas.edu/~flame/laff/pfhp/LAFF-On-PfHP.pdf>. This guide adapts the
methodology into an implementation and review workflow; it does not reproduce the book.
