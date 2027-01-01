"""Pinned owner assignment for the Fern worker. Preserve earlier pilot and delivery records."""
from .records import Refused, key

# These goals are part of immutable project plans and can appear in the journal.
# Extend with a new plan version for changes after deployment.
STAGES = (
    ("Direct WebAssembly from Fern",
     "Build a working WebAssembly binary emitter in Fern. Start with the existing checked "
     "tree, integer expressions, parameters and function calls. Run unfamiliar programs "
     "with different inputs in a WebAssembly runtime. Reject invalid units and unsupported "
     "constructs without leaving an old result. Document the first supported subset."),
    ("Direct ARM64 from Fern",
     "Add an ARM64 machine code emitter in Fern for the same checked programs. Produce "
     "a Mach-O artifact with a working call boundary and exercise it natively on the Mac. "
     "Test different argument values, nested calls, stack alignment and return values. "
     "Compare with the directly emitted WebAssembly."),
    ("Direct x86-64 from Fern",
     "Cross-compile the same subset on the Mac to x86-64 machine code and Linux ELF in "
     "Fern. Verify call conventions, layout, return values and errors. Inspect the "
     "bytes, run the code with an independent local runner and preserve a Linux replay "
     "artifact. Report translation separately from execution on native x86-64 hardware."),
    ("Control flow on all three targets",
     "Extend all three direct emitters with branches, loops, short-circuit evaluation and "
     "signed 32-bit arithmetic. Check wrapping and division traps. A counter starting at "
     "one and incrementing by two must reach eleven. For ten, preserve nontermination "
     "under bounded observation or reject with a clear diagnostic. Never return nine."),
    ("Memory and complete Fern programs",
     "Finish the core language on all three targets. Cover banks, bounds checks, shared "
     "storage, recursion, multiple source files and diagnostics. Demonstrate an unseen "
     "correct change, a cross-module unit error, a bounds trap and recovery. Compare "
     "complete programs and identical game simulation inputs with independent expectations."),
    ("A direct compiler that rebuilds itself",
     "Build the compiler from its Fern sources using the direct backend. Take the seed "
     "and previous toolchain out of reach, rebuild twice and compare the generations. "
     "Use the result on unseen valid and invalid clients for all three targets. Preserve "
     "a reproducible standalone compiler and record every remaining build dependency."),
    ("Ship the direct toolchain to games",
     "Deliver a self-contained direct game kit. Build Signal Garden and Tidekeepers from "
     "identical game sources for all three targets. Compare state, frames, error behavior "
     "and performance against the saved results. Include the Mac and browser displays and "
     "Linux replay. Check cold builds, failed builds and clean rebuilds independently."),
)

RULES = """
Owner priority for the dedicated Fern agent. Implement the current direct compiler
stage now in product/direct/ as real .fern source. The objective is a backend
written entirely in Fern targeting ARM64 macOS, x86-64 Linux and browser WebAssembly.
Share the checked Fern front end and compile for each target locally without the
target device. Keep accepting earlier direct clients as coverage expands.
Fern must perform every code-generation decision, instruction encoding, relocation
and binary layout. Emit actual machine code and Wasm bytes directly. No generated C,
C++, Clang, LLVM, Zig, assembler, external code generator, host-written emitters,
prebuilt program templates or fallback to the old backend. No C or Clang dependency
even for the direct build's bootstrap. An explicitly documented interpreter may
execute Fern source to get started, but cannot select, encode or package instructions.
Host glue may only transport bytes, launch results or expose OS/browser interfaces.
Document any system linking or signing required for native execution separately.
Keep the original toolchain and games intact as historical controls. Legacy tests
or comparisons must remain separate from the direct path and cannot satisfy it.
Exercise clean builds without access to C compilers or legacy output, record actual
tools and artifact formats, verify execution, reject malformed and unsupported inputs,
and test stale-output recovery. Never claim unrun hardware. No remote access.
The full roadmap follows. Only the assigned stage is due this turn.
"""
REVIEW = """
Independently inspect the Fern backend source and the whole direct build path.
From a clean copy exercise new sources and changed inputs, test an invalid case and
recovery, and verify actual binary format and behavior with the old compiler and C
tools excluded. Check for disguised host code generation. Record the commands, tools,
target evidence, limitations and negative control in findings. Return milestone PASS
only for a substantive change in direct/*.fern and verified behavior for the specific
stage. A missing required test of this stage is BLOCKED, never an unrelated block.
"""


def goal(number, first):
    if type(first) is not int or first < 7 or type(number) is not int or number < first:
        raise Refused("Invalid direct backend boundary")
    index = number - first
    if index >= len(STAGES):
        raise Refused("Unknown direct backend stage")
    title, text = STAGES[index]
    return dict(number=number, title=title, goal=text, direct_start=first,
                contract=key([STAGES, RULES, REVIEW]))


def instruction(review):
    roadmap = "\n".join(f"{i}. {title}" for i, (title, _) in enumerate(STAGES, 1))
    return RULES + roadmap + "\n" + (REVIEW if review else "")


def changed(before, after):
    from .milestones import source_delta
    return source_delta(before, {p: data for p, data in after.items()
                                 if p.startswith("direct/") and p.endswith(".fern")})
