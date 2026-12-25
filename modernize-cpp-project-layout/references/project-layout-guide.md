# C++ Project Layout Guide

This guide expands the decision process behind `modernize-cpp-project-layout`. It describes
defaults and trade-offs, not a single mandatory repository template.

## Goals and Non-Goals

Goals:

- make the public API boundary obvious from the filesystem and include directives;
- group implementation by responsibility and expected change;
- keep applications thin and tests independent consumers;
- make the build graph explicit and preserve existing target/preset compatibility;
- allow future extraction into more libraries without changing public includes.

Non-goals:

- forcing every project into the same folder names;
- splitting one small library into multiple targets;
- redesigning APIs, runtime dependencies, external SDK boundaries, or test strategy;
- reorganizing third-party/vendored repositories;
- hiding behavior changes inside a mechanical move.

## Reference Layout Template

Placeholders such as `<project>`, `<domain>`, and `<lib>` must be replaced with the project's
actual vocabulary. Omit sections the project does not need.

```text
<repo>/
├── CMakeLists.txt                # project setup, options, subdirectories
├── CMakePresets.json              # optional, existing presets preserved
├── cmake/
│   └── Dependencies.cmake        # third-party discovery/fetch configuration
├── include/
│   └── <project>/
│       ├── <public_header>.hpp
│       ├── detail/                 # optional transitively included headers
│       │   └── <detail_header>.hpp
│       └── <subdomain>/
│           └── <public_header>.hpp
├── src/
│   ├── CMakeLists.txt            # library target(s)
│   ├── <domain>/
│   │   ├── <impl>.cpp            # or .cu / module implementation
│   │   └── <internal_header>.hpp  # only if internal headers stay private
│   └── backends/ or adapters/    # optional concrete implementations
├── apps/
│   ├── CMakeLists.txt
│   └── <app>.cpp
├── tests/
│   ├── CMakeLists.txt
│   ├── unit/
│   ├── integration/
│   └── benchmark/                # optional/opt-in
├── deploy/ or scripts/ or tools/ # operational/support code, if present
├── README.md
└── .gitignore
```

Notes on the template:

- `include/<project>/` is the public tree in separated placement. The public include root is
  `include/`, so consumers write `#include <project/header.hpp>`.
- Pitchfork accepts either separated (`include/` + `src/`) or merged (`src/<project>/` headers
  beside sources, private headers in `detail/`) placement per library. Keep an existing merged
  tree if its public boundary is clear instead of forcing a split.
- Headers transitively included by public headers (`.inl`, `.tpp`, `-inl.h`, `detail/`) belong in
  `include/<project>/detail/` so installed consumers can resolve them, even though they are not
  part of the user-facing API contract.
- Internal headers may remain next to `.cpp` files in `src/<domain>/`. Only the public tree should
  normally be exported to consumers.
- CUDA implementation units (`.cu`) and private `.cuh` headers sit with their domain in
  `src/<domain>/`; public `.cuh` headers follow the public header boundary in
  `include/<project>/`. C++20 module interface units (`.cppm`/`.ixx`) follow the same
  public/internal contract; public modules need explicit export/install handling.
- `src/<domain>/` groups files by responsibility or reason to change. Domain names should come
  from the codebase (`geometry`, `render`, `models`, `backends`, `core`, `transport`, `storage`),
  not from generic layer labels with no ownership.
- `apps/` is this skill's convention, not part of Pitchfork's specification. Use `apps/` for
  user-facing programs and `tools/` for developer utilities when the distinction matters; do not
  create both if the distinction is artificial.
- `tests/` matches the verification levels actually present. Do not add benchmark or integration
  directories merely to mirror another repository. Make tests and examples opt-out via a CMake
  option, and disable tests automatically when the project is embedded as a subproject.

## Header Visibility Decision Matrix

| Header use | Default location | Include style | Notes |
| --- | --- | --- | --- |
| Installed/public API or consumed by downstream code | `include/<project>/...` | `<project>/...` | The target exports `include/` as `PUBLIC`/`INTERFACE` using `BUILD_INTERFACE` (and `INSTALL_INTERFACE` when installed) |
| Merged-placement library (existing or chosen per library) | `src/<project>/...` with public beside implementation and private in `detail/` | `<project>/...` from the `src/` include root | Do not mix separated and merged placement in one library; keep private headers out of exported usage requirements |
| Used only by the library's own implementation | `src/<domain>/` | relative quote include or private `src/` include root | Do not export `src/` as `PUBLIC` |
| Needed by tests but not external consumers | Prefer testing through the public API; otherwise add an explicit test seam | Public header if it is a stable contract; private test include root if internal | For white-box tests, link a private internal object/static target with `PRIVATE` `src/` include path; do not promote internals into `include/` to satisfy tests. With `-fvisibility=hidden`/DLL exports, exporting internals requires approval |
| Header-only library or interface target | `include/<project>/...` | `<project>/...` | Use an `INTERFACE` target and exported include root; no dummy `.cpp` |
| Transitively included implementation header (`.inl`, `.tpp`, `-inl.h`) | `include/<project>/detail/...` | `<project>/detail/...` | Installed with the public header even though not user-facing API |
| C++20 module interface unit (`.cppm`/`.ixx`) | Public if exported to consumers (`include/<project>/...` or documented module interface dir); otherwise `src/<domain>/` | module/import paths per project toolchain | Configure `CXX_MODULES` file sets and toolchain support with `engineer-modern-cmake`; verify with the project compiler |
| CUDA header (`.cuh`) | Public in `include/<project>/...`; private beside `.cu` in `src/<domain>/` | Same as C++ headers | Keep device/host includes self-contained; verify with the project CUDA preset/toolchain |
| Legacy public include path during migration | Thin forwarding header at the old path | Includes new `<project>/...` header | Keep for a deprecation period when downstream consumers exist; remove only with approval |
| Generated public header | build directory, exposed with `$<BUILD_INTERFACE:...>` | `<project>/...` | Do not commit generated headers to `include/` |
| Vendored/third-party header | isolated third-party directory or external package | as required by that library | Never edit upstream layout as part of an internal refactor |

Include conventions (self-containment and ordering rules live in `SKILL.md` Design Rules):

- In a `.cpp`, include its own header first where the project style does (this exposes missing
  includes in the header).
- Use angle-bracket project includes for public headers: `#include <project/config.hpp>`.
- Use quoted includes for co-located private headers when that is the project's established style;
  alternatively add `src/` as `PRIVATE` include directory and use unambiguous paths that do not
  collide with public `include/<project>/` names.
- Do not add `include/<project>` to the include path if the convention is
  `#include <project/header.hpp>`; add `include/` instead. Otherwise include directives become
  inconsistent and collision detection is weaker.
- Do not rewrite traditional `#ifndef` header guards unless a guard collision requires it; guard
  churn obscures the mechanical layout change.

## Partitioning by Responsibility

Use these heuristics in order:

1. **Consumer contract:** Is it part of the API consumers see? Put public headers in the public
   tree and keep implementation exceptions private.
2. **Reason to change:** Do files change for the same reason or depend on the same SDK/domain
   concept? Keep them together. Separate modules that change independently.
3. **Dependency direction:** Draw the allowed dependency arrows. Typical shape:

   ```text
   apps/tests (composition root wires interfaces to adapters)
       │
       ▼
   orchestration/core ──► domain/models ──► backend interfaces (ports)
       │                                        ▲
       ├──► geometry / render / shared utilities│ implements
       ▼                                        │
   backend adapters / concrete backends ────────┘ ──► third-party libraries
   ```

   The exact nodes are project-specific; the important properties are acyclicity and explicit
   direction. Concrete backend adapters depend on backend interfaces and their SDKs — never the
   reverse — and adapters should not depend on unrelated backends. This keeps domain models and
   orchestration independent of concrete implementations.
4. **Granularity:** A folder should contain related code, not a single file with a wrapper folder
   unless the folder is an intentional component boundary. Avoid turning `utils/` into a dumping
   ground; shared code needs an owning domain or stays small in `core/`.
5. **Future extraction:** The directory tree should make a later library split possible, but do
   not create multiple targets until a real consumer, lifecycle, ABI, or dependency boundary
   exists.

## Build Configuration Boundaries

Keep the build graph explicit and target-based:

- Root `CMakeLists.txt`: minimum version, project declaration, language standard, options,
  dependency include, conditional `enable_testing()`, and `add_subdirectory()` calls.
- `cmake/Dependencies.cmake`: package discovery, `FetchContent`, or dependency helper modules.
  This keeps root orchestration readable.
- `src/CMakeLists.txt`: library sources, target definitions, backend-conditional sources, public
  include paths, private warning options, and dependency usage requirements.
- `apps/CMakeLists.txt`: executable targets linking the library target; do not duplicate library
  source lists.
- `tests/CMakeLists.txt`: test/benchmark targets linking production targets, `add_test()` entries,
  and aggregate targets such as `run_tests`, included only when tests are enabled.

Useful generic shape (adapt names to the project; target usage-requirement rules live in
`SKILL.md` Design Rules):

```cmake
add_library(<lib> STATIC ${sources})
add_library(<project>::<lib> ALIAS <lib>)

target_compile_options(<lib> PRIVATE ${PROJECT_WARNING_FLAGS})
target_include_directories(<lib> PUBLIC
    "$<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>"
)
# Add INSTALL_INTERFACE:include if the project installs/exports headers.
target_include_directories(<lib> SYSTEM PUBLIC ${THIRD_PARTY_INCLUDE_DIRS})
target_link_libraries(<lib> PUBLIC OpenCV::OpenCV Threads::Threads ...)

# Optional with CMake 3.24+: declare public headers for install and verification.
target_sources(<lib> PUBLIC FILE_SET HEADERS
    BASE_DIRS "${PROJECT_SOURCE_DIR}/include"
    FILES "${PROJECT_SOURCE_DIR}/include/<project>/<header>.hpp"
)

if(USE_BACKEND_A)
    target_sources(<lib> PRIVATE backends/backend_a.cpp)
    target_compile_definitions(<lib> PUBLIC USE_BACKEND_A)
    target_link_libraries(<lib> PUBLIC BackendA::BackendA)
endif()
```

Layout-specific build details:

- **Embedded subprojects:** provide a switch for tests and examples and default them off when the
  project is embedded. With CMake 3.21+:
  ```cmake
  option(<PROJECT>_BUILD_TESTS "Build tests and examples" ON)
  if(PROJECT_IS_TOP_LEVEL AND <PROJECT>_BUILD_TESTS)
    enable_testing()
    add_subdirectory(tests)
  endif()
  ```
- **Stable artifact paths:** moving target definitions into `src/`, `apps/`, or `tests/` changes
  default output directories. Compare against the baseline and, where callers depend on old paths,
  set `RUNTIME_OUTPUT_DIRECTORY`, `LIBRARY_OUTPUT_DIRECTORY`, and `ARCHIVE_OUTPUT_DIRECTORY` on
  affected targets (for example `set_target_properties(<app> PROPERTIES
  RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}")`).
- **Self-contained headers:** with CMake 3.24+ and `FILE_SET HEADERS`, configure with
  `-DCMAKE_VERIFY_INTERFACE_HEADER_SETS=ON`; otherwise compile a small include-only check per public
  header.
- **Modules and CUDA:** declare `CXX_MODULES` file sets and CUDA language settings explicitly on
  the owning target; verify with the project compiler/toolchain and coordinate with
  `engineer-modern-cmake`.

## Migration Mapping Template

Baseline the untouched tree first (configure, build, test; record targets, `ctest -N`, artifact
paths, install manifest, and existing failures), then record the plan before editing:

| Old path | New path | Role | Visibility | Reason |
| --- | --- | --- | --- | --- |
| `src/thing.hpp` | `include/<project>/thing.hpp` | Public API | Public | Header is included by apps/consumers |
| `src/thing.hpp` old include spelling | `include/thing.hpp` forwarding to `<project>/thing.hpp` | Compatibility shim | Public legacy | Preserve downstream include path during deprecation |
| `src/thing.cpp` | `src/<domain>/thing.cpp` | Implementation | Private | Owned by `<domain>` responsibility |
| `src/internal_helper.hpp` | `src/<domain>/internal_helper.hpp` | Internal header | Private | Only used by library implementation |
| `src/kernel.cu` | `src/<domain>/kernel.cu` | Implementation | Private | Follows domain ownership; private `.cuh` stays beside it |
| `src/main.cpp` | `apps/<app>.cpp` | Executable entry point | App | Separates CLI wiring from library |
| `src/app.cpp` | `apps/<app>.cpp` | Executable entry point | App | Preserve target name `<app>` |
| `tests/test_x.cpp` | `tests/unit/test_x.cpp` | Unit test | Test | Mirrors existing verification category |
| `CMakeLists.txt` dependency block | `cmake/Dependencies.cmake` | Build config | Build | Isolates dependency setup from target graph |

For each move, note whether the target name, preset, option, artifact path, or public include
contract changes. If any of those would change, stop and obtain explicit approval or provide a
compatibility alias or forwarding header. Land moves, include updates, and the CMake edits needed
to configure in one buildable commit by default; split out a pure-move commit only if Git fails
to detect a rename and history attribution matters.

## Tooling and Documentation Checklist

Search for path assumptions before and after moving:

- formatter scripts/globs (`.clang-format`, CI format jobs);
- linter filters (`.clang-tidy` `HeaderFilterRegex`) and pre-commit hooks (`cppcheck -I include`);
- test discovery and CI commands that assume a cwd or binary path;
- container files (`Dockerfile*`, `docker-compose*`), CI configs (`.github/`,
  `azure-pipelines*`, `.gitlab-ci.yml`), `Makefile*`, and `conanfile*`/package manifests;
- README architecture sections, AGENTS/contributor instructions, developer scripts;
- specs, changelogs, or design docs that reference active source paths (historical records may
  intentionally stay unchanged unless the repository says to update them);
- packaging/install manifests, CMake exports, and source distributions;
- `.gitignore` entries for build directories, generated models, fixtures, or binaries.

Verification search examples:

```bash
git grep -nE '(src|include|apps|tests|test|lib)/[A-Za-z0-9_./-]+\.(hpp|hxx|h|cpp|cxx|cc|cu|cuh|inl|tpp|ipp|cppm|ixx)|#include "' || true
git grep -nE 'HeaderFilterRegex|pre-commit|clang-format|clang-tidy' || true
git diff --check
```

Also verify no private absolute paths, usernames, hostnames, or credentials were introduced into
tracked files.

## Validation Command Examples

The checklist lives in `SKILL.md`; this sequence shows concrete evidence to capture:

```bash
# 1. Baseline before editing: save outputs for later comparison.
cmake --preset <preset> -B <baseline-build>
cmake --build <baseline-build>
ctest --test-dir <baseline-build> -N > baseline-ctest.txt
ctest --test-dir <baseline-build> --output-on-failure

# 2. After migration: clean configure, strict build, tests, and header checks.
cmake --preset <preset> -B <new-build> -DCMAKE_VERIFY_INTERFACE_HEADER_SETS=ON
cmake --build <new-build>
ctest --test-dir <new-build> -N > new-ctest.txt
ctest --test-dir <new-build> --output-on-failure

# 3. Install layout and rename evidence when applicable.
cmake --install <new-build> --prefix <tmp-dir>
git diff --staged -M --summary --stat
```

Compare baseline and new target lists, artifact paths, installed file lists, and failures; a moved
binary (for example `build/app` becoming `build/apps/app`) or newly failing header check is a
regression unless explicitly approved. `CMAKE_VERIFY_INTERFACE_HEADER_SETS` requires CMake 3.24+
and `FILE_SET HEADERS`; otherwise compile each public header alone in a smoke test. Also test
selectable backends/options locally, and report unavailable GPU/SDK/network checks as unvalidated.
If a formatter/pre-commit hook is configured, verify its output is limited to intentional changes.

## Common Failure Modes

| Failure | Symptom | Prevention |
| --- | --- | --- |
| Missing baseline | Pre-existing test failures or broken configure are blamed on the migration | Configure, build, and test the untouched tree and record known failures/artifacts first |
| Blind header move | Internal details become public API and install/export surface grows | Classify headers by consumer contract first |
| Public include-root mistake | `#include <project/header.hpp>` fails or requires `include/project` in the path | Export `include/`, not `include/<project>/` |
| Leaking private tree | Consumers compile because `src/` is in `PUBLIC` include dirs | Keep `src/` `PRIVATE`; test private seam explicitly |
| Promoting internals for tests | White-box tests only compile by expanding the public API | Link a private internal object/static target; pause if symbol visibility blocks linking |
| Broken downstream includes | Existing consumers using old include paths stop compiling after public headers move | Keep forwarding headers at old paths during deprecation or require approval for the break |
| Moved build artifacts | Scripts/Dockerfiles/CI cannot find `build/app` because it moved to `build/apps/app` | Compare baseline artifact paths; set `*_OUTPUT_DIRECTORY` properties where callers depend on them |
| Non-self-contained header | Public header only compiles when included after another header | Verify with `CMAKE_VERIFY_INTERFACE_HEADER_SETS=ON` on CMake 3.24+ or compile each header alone |
| Embedded test failure | Consumers embedding the project unexpectedly build/run tests | Provide a tests/examples option and disable them by default when built as a subproject |
| Broken install tree | Installed headers land in `include/<project>/<project>/` or `detail/`/`.inl`/`.tpp` files are missing | Use `INSTALL_INTERFACE:include`; install transitively included headers; verify with `cmake --install` |
| Undetected rename | `git mv` plus rewritten small file appears as delete/add in history | Combine moves with buildable include/CMake edits by default; split a pure move only if rename detection fails |
| CMake rewrite drift | Target names, presets, or option behavior change silently | Record compatibility contract before editing; diff generated target names |
| Stale build confusion | Old `.o` files or cached paths hide missing include updates | Reconfigure cleanly and build from scratch |
| Test cwd regression | Integration tests fail to find `data/` or model files | Set `WORKING_DIRECTORY` in CTest or resolve fixtures from a defined base |
| Formatter noise | Huge diff hides the real layout change | Move/layout change separate from formatting; inspect diff by file |
| Premature fragmentation | Many tiny libraries and folders with no consumers | Keep one library and minimal folders until boundaries are proven |
| Tooling mismatch | clang-tidy/pre-commit/CI/Docker still scan old paths | Update filters/include flags/commands and run grep checks |
