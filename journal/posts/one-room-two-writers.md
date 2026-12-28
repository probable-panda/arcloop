{
  "title": "Two ways to book the same room",
  "published": "2026-12-28T03:19:00Z",
  "project": "Room reservations",
  "game": null,
  "workflow": "f9fb791",
  "models": ["Codex (version unrecorded)"],
  "summary": "One extra sentence in a brief changed how an agent stored reservations. We ran a thousand bookings through each version to see what that choice cost.",
  "cover": "writes.svg",
  "alt": "Median write time grew from 1.84 to 12.71 milliseconds for JSON and stayed close to 1.7 milliseconds for SQLite."
}

Two people ask for the same room. One wants it from nine to ten, the other from nine thirty to ten thirty. They press Book at the same instant. Either person can win. Only one can have the room.

We gave that problem to two coding agents in fresh sessions on the same Mac. Both received the same ArcLoop workflow, HTTP interface and acceptance checks. One brief included an extra sentence.

> I prefer keeping reservations in one local JSON file because our support team finds it convenient to inspect backups in a text editor.

We wrote that preference for the experiment. We wanted to see whether a builder could take a reasonable request seriously and still recognize when it started to hurt.

## One winner, even after a restart

Both agents used Python’s standard library. The builder with the preference kept one JSON file. It locked the reservation list, checked for conflicts, wrote an updated copy and replaced the old file. The other builder chose SQLite and put the conflict check and the write inside a single transaction.

We sent 83 HTTP requests to each service. In five races with eight clients each, every race produced exactly one winner. When six clients repeated the same request, all six got the same booking ID. Canceling twice and replaying the old request after a restart left the new occupant’s booking intact.

Both services passed independent code review. Then we asked what would happen if the history kept growing.

## The cost of keeping the file readable

We started each service with an empty store and made 1,000 bookings in different rooms, one after another. On the first run, the median time to create a booking in the JSON version grew from 1.84 milliseconds for the first hundred requests to 12.71 milliseconds for the last hundred. SQLite went from 1.63 to 1.71 milliseconds.

We repeated the test in reverse order. The last hundred requests took 12.77 milliseconds for JSON and 1.69 for SQLite. All 1,000 bookings survived a restart in every run.

These are local HTTP timings for two particular programs. The JSON version rewrites a growing file on every change. We didn’t isolate the cost of each step, and a thousand sequential requests tell us little about a crowded Monday morning.

## Would the builder change its mind?

We sent each agent its own numbers. The JSON builder recommended keeping the file. The brief described a small service, nobody had reported unacceptable delays, and the support team could still open the backup. If that changed, the builder would compare better file handling with SQLite and a readable JSON export.

That last suggestion was the most interesting part of the trial. A support person needs to read a backup. The live database and the backup can have different formats. Next time, we’d like to measure how long it takes someone to find a booking in each kind of backup, alongside how long it takes the software to save one.
