# Room reservations · draft

Two people try to reserve the same room from separate clients. Provide a local HTTP service with create, list and cancel operations and durable storage. Document the request and response formats so independent clients can exercise it.

1. Accept a room, client request ID and a UTC start and end. Reject invalid ranges without side effects. Adjacent intervals are allowed.
2. Two concurrent overlapping requests for one room must produce exactly one booking. Both may succeed for different rooms.
3. A retry with the same ID and payload returns the original booking ID. Reuse with a different payload returns a conflict.
4. Canceling a booking twice is safe. The interval becomes available immediately. Replaying the original create request cannot resurrect a canceled booking.
5. Restart the process and verify both active reservations and retry behavior survive.

## Example acceptance case

Submit 09:00–10:00 and 09:30–10:30 on the same UTC date from synchronized clients. Either may win. Check one success, one conflict and exactly one stored booking. Retry the winning request after restart, cancel it and retry again. Confirm the room is free and no duplicate appeared. Evaluate how clearly responses distinguish a retry from a conflicting request.
