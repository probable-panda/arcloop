# Starting a project in a fresh workspace

Give each project its own directory and history. Read the method from a repository or a portable copy. Keep the run record somewhere the coordinator can retrieve it on resume. Start the builder in a new conversation rooted in the project directory. A new conversation separates chat history. A new directory controls the files in view. Neither by itself restricts filesystem permissions.

For day-to-day work a symlink to a specific workflow or skill can follow edits as the method evolves. For measured work, export the selected files from a single commit. A live symlink could change mid-run, lead back to the evaluator or break on another machine. A worktree of the ArcLoop repository would still expose its history.

## Minimal handoff

1. Start from an empty directory for a new project or an exact source snapshot for maintenance. Capture the revision or file hashes outside the workspace.
2. Include the task, constraints, acceptance criteria, environment instructions and only the workflow or skills assigned to that run. Each skill should state its inputs, outputs and evidence requirements. Preserve relative paths for referenced resources. Check that every required file resolves locally.
3. Start a new conversation. Check for inherited instructions, stored memory, global skills, prior transcripts and tool access. Record any isolation limits. Keep other submissions, private evaluator fixtures and condition labels out of reach.
4. Save the submitted revision and evidence outside the builder workspace. Resume the same session for reflection. Give each code reviewer a fresh copy and context following the [review procedure](REVIEW.md).

A harness may use a clean checkout, archive, container or its own equivalent. A single agent can perform the roles across isolated sessions. Where context isolation is unavailable, label the result as self-review and leave independent review pending.
