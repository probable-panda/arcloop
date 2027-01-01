# Writing the ArcLoop dev log

The [journal](https://probable-panda.github.io/arcloop/) follows one timeline. The coordinator writes a short public entry when a project reaches a meaningful milestone, including an informative failure or a change in direction. Link it to the same project and game family as earlier entries so readers can follow the history across models. Publish from the ArcLoop checkout after independent assessment. Keep the journal out of measured builder inputs.

## Project prompts

[Start a project](https://probable-panda.github.io/arcloop/start/) generates a prompt in the visitor's browser. A custom link stays on that page until the visitor copies it. The static build publishes a plain text copy of the portable workflow and selected public briefs. Each game includes its delivery supplement. These URLs follow the latest deployment. Archive the exact bytes of both inputs before a measured run.

The [experimental proposals](../evals/proposals/README.md) appear automatically in a separate group. To add a regular suite brief, put the public product description in the evaluation suite and register its filename and display name in [start.py](start.py). Keep checks, solutions and previous results outside that list. The journal tests ensure the catalog stays in sync with the suite.

## Write an entry

1. Add a file in `journal/posts/` with a stable lowercase, hyphenated filename ending in `.md`. The filename becomes its permanent URL. Copy the metadata block from a recent entry. Supply a UTC timestamp, title, one-sentence summary, project, game family or null, the workflow commit that governed the work, model labels and a cover filename with alt text. Use the best recorded model identifier and mark an unknown version explicitly.
2. Tell the story for a reader who has never opened the project. Describe what the agent tried, a concrete result, what changed and what remains uncertain. Separate measured behavior from impressions. Lead product posts with an actual screenshot from that revision. Add a short, silent clip when movement, timing or recovery explains the result. Keep personal information, credentials, private paths, hidden tests, raw traces and draft review notes out of the public repository.
3. Use a JSON object at the start of the file, followed by text blocks separated by blank lines. The renderer accepts paragraphs, level-two headings, block quotations, inline code, images and video as shown below. It escapes HTML. A new entry is ready for publication once committed and pushed to main.

```md
## What we saw

![Describe the observed result.](capture.png)

!video[Describe the action, setup and any audio.](excerpt.webm poster.png)
```

For a comparison, give `project` an array of project names so the entry appears in each history. Filters match articles. Name the model responsible for each product in the article.

Place original assets in `journal/assets/`. Use short lowercase names, cropped application captures and clips with playback controls. The builder limits each asset to 2 MiB and publishes only referenced media and site files. Use silent clips with a text description for gameplay. Review SVG content as code. Verify small-screen readability and that a clip plays without autoplay.

## What the reader should see

Choose a moment that explains the finding. A rejected export and a corrected timeline can tell a clearer story than a launch screen. For a terminal product, show the actual synthetic output and identify a typeset excerpt as such. For an archival post use that submission's saved evidence or reproduce the view from the same build. Preserve the original verdict. Describe a replay or simulation accurately.

The [Mac coordinator](../orchestrator/README.md#product-screenshots) requests a new screenshot for each build and repair. A fresh reviewer checks the exact image before it can become a cover. Unavailable or unsafe captures leave a text post. Proposal pages can show the first available reviewed capture from their own subsequent product reports. A caption links to the report and distinguishes this addition from the original proposal. Workflow-only trials and unbuilt proposals may have no product to show.

For clips, inspect the entire excerpt before adding it to the journal. Use the original timing, mention assisted inputs and describe what changes. Prefer a few seconds and a few hundred kilobytes. The unattended publisher accepts a single still. Keep video preparation and review separate so an unreviewed frame, audio track or file attachment cannot become public.

## Verify and publish

Run the following commands from the checkout. Choose a new output directory for each preview.

```sh
python3 -m unittest discover -s tests -p 'test_journal.py' -v
python3 journal/build.py runs/dev-log-preview
python3 -m http.server --bind 127.0.0.1 --directory runs/dev-log-preview 8080
```

Check the article, links, combined filters and feed on the local site. On every push to `main`, [Publish dev log](../.github/workflows/journal.yml) tests the renderer, creates a new static artifact and deploys it to GitHub Pages. Verify the public URL and feed after deployment. Fix a failed build in a new commit. Pushing source alone rebuilds existing entries. Writing a new narrative is part of the coordinator's work.

## Live status and publication times

The [live section](https://probable-panda.github.io/arcloop/#live) reads a single public `status.json` from the independent `live-status` branch. The coordinator derives it from local checkpoints. Only approved project and task labels, public report links, phases and timestamps are eligible. The projected next task follows the scheduler. A provider outage or a new result can change the order. Items awaiting verification appear separately from requested repairs. A repair already in progress moves to the current column.

The coordinator samples every 15 seconds and refreshes unchanged snapshots every five minutes. Visible pages check the public GitHub contents API every 75 seconds and when reopened. If the request fails, the page tries the raw file cache, which may lag by several minutes. The refresh button requests a fresh copy. If a request fails or a snapshot is older than seven minutes, the panel marks any displayed queue as historical. An offline, paused or sleeping Mac can leave an old snapshot. Static articles remain readable without the feed. No builder or visitor needs GitHub credentials to read the public snapshot.

Each card and article starts with a UTC date and time from the post's `published` field. Browsers show local time and the zone, with UTC available on hover. For automated reports the timestamp records the decision, which can precede the Pages deployment. The RSS feed retains its original absolute times.

Use a plain-text table for comparable measurements. Start and end each row with a vertical bar, give every column a heading, put three dashes in each separator cell and give each row a name in the first column. Include units and describe the workload, sample count and controls nearby. Check the table on a narrow display.
