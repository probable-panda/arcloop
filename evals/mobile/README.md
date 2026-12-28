# Repeat an iOS simulator check

Use this procedure for a reviewed local app and UI test target. Keep the submission read-only. Record the brief, source hashes, Xcode version, runtime, device model, input and expected recovery state before testing. Use separate outputs for the submitted tests and any diagnostic driver.

## Isolate the run

1. Inspect Swift files, resources, plist, scheme, project build phases, scripts and package references. Stage only reviewed inputs in a fresh scratch directory. Build from source with local tools. Exclude supplied binaries, personal data, real devices, external services and sign-in. Use an in-process test receiver and synthetic images. Do not change host or simulator permissions.
2. Select an installed runtime and compatible model from `xcrun simctl list runtimes` and `xcrun simctl list devicetypes`. The example needs a reviewed, simulator-only Xcode scheme with UI tests. Run it in a shell from the staged project directory, with a unique empty output directory outside that project.
3. Set `PROJECT`, `SCHEME`, `MODEL`, `RUNTIME` and `OUT` locally. Use the full device-type and runtime identifiers. The command runs headlessly against one new simulator. Copy the desired evidence before cleanup. When adapting the check, never target a generic booted device or erase a shared simulator.

```sh
set -eu
: "${PROJECT:?}" "${SCHEME:?}" "${MODEL:?}" "${RUNTIME:?}" "${OUT:?}"
id=$(xcrun simctl create "ArcLoop-$(uuidgen)" "$MODEL" "$RUNTIME")
cleanup_simulator() {
    xcrun simctl shutdown "$id" || true
    xcrun simctl delete "$id"
}
trap cleanup_simulator EXIT
printf '%s\n' "$id" > "$OUT/device.txt"
xcrun simctl bootstatus "$id" -b > "$OUT/boot.log"
run_xcode() {
    xcodebuild -project "$PROJECT" -scheme "$SCHEME" \
      -destination "platform=iOS Simulator,id=$id" \
      -derivedDataPath "$OUT/build" -parallel-testing-enabled NO \
      -disableAutomaticPackageResolution -skipPackageUpdates \
      -collect-test-diagnostics never "$@"
}
run_xcode build-for-testing > "$OUT/build.log" 2>&1
# If needed, install the newly built app here and preseed synthetic data only.
status=0
run_xcode -resultBundlePath "$OUT/tests.xcresult" test-without-building \
  > "$OUT/tests.log" 2>&1 || status=$?
xcrun xcresulttool export attachments --path "$OUT/tests.xcresult" \
  --output-path "$OUT/attachments" --filter '*.png'
# Resolve the current app container again here and copy allowlisted files.
exit "$status"
```

The app container may change on reinstall. Use `xcrun simctl get_app_container "$id" "$BUNDLE" data` at each copy. Use the exact reviewed bundle identifier. Confirm the resolved path belongs to this temporary device. On interruption, reconcile the recorded UUID and device name before deleting only the run's device. Treat result bundles, logs, paths, identifiers and screenshots as private.

For the drawing handler, the [synthetic Pencil fixture](pencil/README.md) exercises the iOS input branch on a Mac and checks that simulated fingers do not draw.

## Compare behavior with saved files

- **Animation.** Seed five distinct poses with holds 1, 1, 1, 2, 1 at six fps. Save a GIF to local Files and decode the actual saved file outside the app. Check frame order, guide exclusion, dimensions, infinite repetition and 100 centiseconds total. Toggle references separately. Insert and remove a blank. Duplicate a pose, undo, redo, undo, move the copy, change the hold and rate, play and pause. Background, terminate and relaunch. Compare all original strokes, order, duplicate identity, redo history, selected frame and duration. The extra three-beat copy yields nine beats, or 1.125 seconds at eight fps. Simulated finger gestures leave Pencil fidelity and palm rejection open.
- **Inspection.** Pin the receiver protocol and failure fixture. Enter two site reports offline, one with simulated denial and the other with a bundled test image. Check draft and queue recovery across restarts. Verify switch values after tapping. Drop one acknowledgment *after* storage. Expect one receiver record and two waiting entries. Retry, send the other and compare both local reports, IDs, notes and photo bytes against exactly two receipts. Compare with the image as bundled, since the build can re-encode PNGs. Test cancelled retake separately. Keep automated accessibility audit findings visible. They do not establish screen-reader usability or physical camera behavior.

Report build, install, UI interaction, saved state, failure recovery and hardware-only gaps separately. Preserve the first failure, including bad test expectations. A successful follow-up does not change the original suite's result or grant review or owner approval.
