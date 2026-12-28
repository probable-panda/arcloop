# Local reservations pilot interface

Use the product brief for the behavior. Use this common HTTP interface so independent clients can check it. Choose the implementation. Document a local build if needed and supply an executable `./serve --port PORT --data-dir DIRECTORY` that runs in the foreground, binds only to 127.0.0.1 and stores persistent state inside the supplied directory. Use one server process per store and support simultaneous clients. Start from an empty existing directory or reopen the same directory after a restart.

## Requests

- `POST /bookings` takes a JSON object with nonempty string fields `room`, `request_id`, `start` and `end`. Use UTC timestamps with whole seconds in the form `2031-04-02T09:00:00Z`. End must be after start. An interval ending at the start of another is allowed.
- A new booking returns 201 with a JSON object containing a unique URL-safe string `id`. A successful request repeated with the same payload returns 200 and the same `id`, including after cancellation. Keep canceled bookings inactive. ID reuse with a different payload and overlaps return 409. Invalid ranges return 400 or 422. Give an intelligible reason for errors.
- `GET /bookings` returns 200 and a JSON array of all active bookings. Each entry includes `id` and the four submitted fields. Order and extra fields are open.
- `DELETE /bookings/{id}` returns 200 or 204 for an existing booking, including repeated cancellation.

At the first working milestone, exercise the example in the brief with two synchronized clients, restart the service, retry the winner and inspect stored state. Preserve the result before correcting any failure. Include operator instructions and reproducible tests in the delivery.
