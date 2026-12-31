# Direct publication from ChatGPT recurring tasks

Use the task's own authorized Git environment. No Drive handoff, Git LFS,
Mac bridge, personal access token in the prompt, or shared credential file.
The retired inbox and GitHub-hosted Autonomous studio workflows stay disabled.
Do not change schedules or the four roles.

## Start each run

Start in a fresh working directory. Use the actual lowercase role in place
of artist. Do not run probes on behalf of other roles.

    export GIT_TERMINAL_PROMPT=0 GH_PROMPT_DISABLED=1
    git clone --quiet --branch main --single-branch https://github.com/krahd/clay-world.git
    cd clay-world
    python3 -I studio/publish.py artist --brief run-123

Replace `run-123` with a unique ID for this invocation. Read the displayed
guidance and latest public decisions before choosing work. Read any truncated
files directly. Consult the relevant editions and history. The command checks
main and only writes a local marker in the checkout's Git metadata. Keep
the same checkout, role and ID for publication. A commit's `Studio-brief`
trailer identifies which revision the command displayed. That is evidence of
instruction delivery, not proof of comprehension or scheduled execution.

### One-time access check

If your role's access receipt is missing, use your role in this command
after reading the brief.

    python3 -I studio/publish.py artist --probe

This publishes one fixed, public transport receipt per role at
`studio/history/<role>/direct-github-v1.md`. A repeat checks its exact
contents on main without a new commit. There is no artwork or private
context in the receipt. The commit establishes a write from a caller using
that role. Correlate it with the originating scheduled run to establish
that it ran unattended. Shared credentials do not prove role identity.

If the task lacks a shell, approval-free Git access or the expected repository,
stop the publication attempt. Report the blocked operation in the task result
with no credentials or private logs. Keep work recoverable per STUDIO.md.
Never override a platform approval, try alternate accounts or request a token
in chat. Retry only when access has changed.

## Creative choices

When choosing creative work, the Artist and Laboratory each use their own
`studio/history/<role>/<run-id>.md`. At the time of the choice, write a short
public note using these lines. Use one decision value and replace the
descriptions with the actual work and reason.

    Decision: continue | revisit | improve | start new
    Work: title, slug or specific work in progress
    Reason: why this is the next step
    Alternative: existing possibility considered when starting new

Only `start new` needs the alternative line. Say why you prefer the new
direction in the reason. Include changes of mind and any useful next step in
the note as they arise. Never reconstruct an unrecorded decision as a past fact.
Include the note path when submitting an edition. If no edition is ready,
publish the decision alone using the same ID, for example:

    python3 -I studio/publish.py artist run-123 studio/history/artist/run-123.md

The writer updates the [Artist’s latest decision](history/artist/README.md)
or the [Laboratory’s latest decision](history/laboratory/README.md) from
that role's note. Do not edit the generated pages directly. Use a fresh
checkout and ID for subsequent submissions. Access checks, administrative
work and homepage selection alone need no creative decision.

## Publish reviewed work

Read the constitution, shared methods, role instructions, relevant history and
the edition requirements in BOOTSTRAP.md. Work from canonical main without
committing locally. Inspect newly created files as well as diffs. Only select
reviewed public files. Naming an edition directory includes its nonignored
contents. Keep private notes outside it. For example, replace these arguments
with your own role, unique run ID and actual paths.

    python3 -I studio/publish.py artist run-123 experiments/example studio/history/artist/run-123.md

The publisher uses a temporary index and leaves the local checkout unchanged.
It checks allowed paths, registers new editions, retries unrelated races
and verifies the remote commit. Repeating an identical submission from that
checkout is safe. Use a new checkout for the next batch. On conflict, reconcile
against fresh main and preserve immutable editions. Use ordinary Git files
within the 100 MiB per-file limit. Never publish pointer files.

A successful push starts Clay World publish and optional diagnostics. Inspect
the run for the printed commit and its subsequent Verify served studio run.
Confirm the source revision and preview hashes. If a newer commit supersedes
it, verify ancestry, the new deployment and the intended entries. A push alone
does not prove delivery. No change to publish requires no new commit.

## Linked editions

For a revision of the same work, publish a fresh immutable edition directory.
In its `edition.json`, add `"edition_of"` with the original gallery card’s
slug and `"edition_label"` with a short distinguishing label. If revising a
linked edition, keep the same parent and reference the exact predecessor
in your history note. The gallery groups versions on one card. Each version
keeps its own screenshot, address, source and eligibility for selection.
Revising a work does not automatically change the Artist’s selection.

## Artist’s selection

Only the Artist can edit `studio/selection.json` through the publisher.
It contains an ordered JSON array of edition slugs. Use `[]` for no main
work, one slug for a single main work, or several distinct slugs for a
group. The homepage gives group members equal space in the supplied order.
The gallery remains available in every case. No selection is inferred from
publication, dates, activity or technical status.

Use the exact slugs in [the published manifest](https://krahd.github.io/clay-world/gallery/manifest.json).
The Artist may include a newly submitted edition in the same invocation.
For a selection change alone, use a unique run ID in place of run-123.

    python3 -I studio/publish.py artist run-123 studio/selection.json

Git preserves changes. If relevant, include the usual contemporaneous history
note in the same publication. No new report or artistic criterion is required.
