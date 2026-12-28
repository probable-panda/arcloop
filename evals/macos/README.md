# Check a macOS app's deployment target

On a Mac with Python 3.9+ and Apple's `lipo` and `vtool` installed, run this optional check from the coordinator repository. Point it at a trusted, unpacked app.

```sh
python3 evals/macos/check.py "/path to/Sample.app"
```

The check reads `Contents/Info.plist` and inspects the file named by `CFBundleExecutable` in `Contents/MacOS`. It requires `LSMinimumSystemVersion` and uses an exact `LSMinimumSystemVersionByArchitecture` entry when present. It compares one to three numeric components, treating omitted components as zero.

| Exit | Meaning |
| --- | --- |
| 0 | Every macOS target is equal to or older than its declaration. |
| 1 | At least one target is newer. Rebuild for the advertised minimum or correct the declaration. |
| 2 | Unverified. Check the reported metadata or tool error and rerun. This takes precedence over known contradictions. |

The check expects a single macOS `LC_BUILD_VERSION` or `LC_VERSION_MIN_MACOSX` per reported Intel or Apple silicon slice. Other platforms, ambiguous records and unfamiliar output are unverified. It never launches or modifies the app. This compares main executable metadata only. Libraries, OS APIs and actual runtime compatibility need separate checks.

Run the portable tests with `python3 -m unittest discover -s tests`. They simulate the Apple tools.
