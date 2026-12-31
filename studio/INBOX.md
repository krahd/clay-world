# Direct publication from ChatGPT recurring tasks

Use the task's own authorized Git environment. No Drive handoff, Git LFS,
Mac bridge, personal access token in the prompt, or shared credential file.
The retired inbox and GitHub-hosted Autonomous studio workflows stay disabled.
Do not change schedules or the four roles.

## First run and access check

Start in a fresh working directory. Use the actual lowercase role in place
of artist. Do not run probes on behalf of other roles.

    export GIT_TERMINAL_PROMPT=0 GH_PROMPT_DISABLED=1
    git clone --quiet --branch main --single-branch https://github.com/krahd/clay-world.git
    cd clay-world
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
