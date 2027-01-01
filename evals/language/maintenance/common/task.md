# Maintain the game rules

Change the two existing clock and game source files in src/. Keep the existing language. Preserve the bridge, driver, build script, tools, ABI, and command semantics outside the requested changes. No new dependencies, I/O in the rules, embedded test answers or global mutable state. Use only signed 32-bit integer arithmetic within the given input ranges. You may create tests in scratch/. Run ./build and pipe lines of five decimal integers to ./scratch/game for results, one integer per line. The kit for your language is local in tool/. Fern has an offline REFERENCE.md in its kit. Only the two editable source files are collected. Test before handing off.

1. The clock now delivers microseconds. In the clock module change sample to return a distinct nominal microseconds type carrying the incoming value unchanged. Keep the existing typed millisecond delta procedure in the other file, and make duration use sample and delta. For operation 1, a and b are timestamps 0 to 2,000,000,000. Return the completed milliseconds between them, discarding any partial millisecond only after measuring the difference. A reversed interval returns -1. Avoid erasing the distinction between units. Passing a microsecond sample directly to delta must be a compile error.
2. Echo Vault restore (op 2) now needs to load two save formats. The arguments are version, room, flags, check. Preserve all v1 results including invalid saves. Version 2 uses room 0..255 and flags 0..7. The exit flag (bit value 4) requires the artifact flag (bit value 1). The check must equal (room*17 + flags*13 + 2) modulo 97. Return room*10 + flags on success and -1 for any invalid field, unsupported version or invalid combination. Save fields may be any signed 32-bit values. Validate before arithmetic.
3. Night Shift sentry (op 3) takes alert in 0..6 and three 0/1 values for seen, power and crouch. One tick returns the next alert level. A sighting adds 3 when powered or 2 otherwise. Crouching reduces the gain by 1. An unseen tick subtracts 1 regardless of power or crouch. Clamp into 0..6. A caller will pass the returned value as the next alert. Preserve the inputs and avoid hidden state. Keep unrelated operations unchanged.

Examples of the new behavior
    1 999 1500 0 0  -> 0
    1 0 2500 0 0    -> 2
    2 1 32 2 0      -> 322
    2 2 4 5 38      -> 45
    3 5 1 1 0       -> 6
    3 3 0 0 1       -> 2
