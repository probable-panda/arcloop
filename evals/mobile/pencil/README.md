# Check an iOS drawing handler with synthetic contacts

Run this fixture on macOS with Python 3, Xcode and the reviewed source snapshot available locally.

```sh
python3 check.py /path/to/reviewed/animation
```

The directory needs `Input.swift`, `Studio.swift` and `Book.swift`. The fixture checks all three SHA-256 hashes before compiling. Review any new revision, verify the branch markers, coordinate expectations and negative control, then update the pins deliberately.

The runner copies the original camera and iOS drawing branch verbatim into a temporary Swift target. Test doubles supply the small subset of view, touch and event behavior the handler reads. The SwiftUI binding, drawing controller, model and project persistence run from the supplied sources. No operating-system input is generated.

The tests cover a single finger, a two-finger zoom and pan, a third direct contact, Pencil priority during mixed input, precise coordinates, coalesced and fallback moves, cancellation, a late lift, a subsequent eraser stroke and saved marks. A second compilation deliberately routes direct contact to ink in a temporary copy. Success requires that this copy fail the first finger test. Temporary sources and synthetic projects are discarded after the run.

Treat a pass as evidence about application logic for these contact sequences. UIKit delivery, physical palm rejection, pressure, tilt, latency and drawing feel remain unmeasured. The fixture models a resting contact as a direct touch. It cannot establish which events a real device would deliver.
