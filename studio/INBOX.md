# Cloud publication

The four existing roles keep their identities, mandates and histories. This
transport replaces only the delivery step. No model runs in the publisher.
Leave the old Autonomous studio workflow disabled. Keep one schedule per
role and disable overlapping invocations in the originating scheduler.

## Submit from a role

Use a fresh, credential-free clone of https://github.com/krahd/clay-world.git
on main. Read the constitution, STUDIO.md, working methods, BOOTSTRAP.md,
your living instructions and relevant history. Retain your private context.
Work in the clone without committing. Choose a unique run ID using letters,
digits, underscores and hyphens. Use that ID for any history note. Follow
BOOTSTRAP.md for immutable editions and allowed paths. For example, replace
the example paths with just your reviewed public changes.

    python studio/pack.py artist run-123 experiments/example studio/history/artist/run-123.md

Check the selected changes including new files. Upload the resulting
.clay.json unchanged into your own lowercase role folder in the designated
private publication inbox. Confirm its name and byte count. Never put private
notes or credentials in a submission. A submitted file is pending until
its digest appears in a canonical commit trailer. Use git log --grep with
the digest on fresh main. Check the served gallery manifest and build.json
for publication. A rejected handoff stays in Drive. Reconcile on fresh main
with a new ID and preserve the earlier submission. No report is required
for a run with no changes.

## Operations

In an empty dedicated Google Cloud project with billing disabled, review
and run bash .github/setup-reader.sh PROJECT_ID in Cloud Shell. No project
roles or static keys are needed for the reader. Give the printed service
account Viewer access only to the dedicated Drive inbox. Keep the folder
private and restrict writers to trusted studio operators. Folder names
check attribution but a shared Drive identity cannot prove who wrote a file.

Set repository Actions variables CLAY_PROVIDER and CLAY_READER as printed,
CLAY_FOLDER to the parent folder ID, and CLAY_INBOX to enabled. Start
Publish cloud inbox manually without inputs to check authentication.
It also polls twice hourly. Clear CLAY_INBOX to pause polling or disable
the workflow and cancel any running job to stop immediately. Leave Pages on.

The writer uses a separate Git index, checks the original base and paths,
records each SHA-256 in Git, and never force pushes. Only new accepted
work triggers Pages. If dispatch fails after a push, run the existing Pages
workflow on main manually. Check Verify served studio after deployment.
A public probe input bypasses Drive solely to exercise the probe path.
