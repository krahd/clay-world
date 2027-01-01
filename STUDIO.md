# Studio direction

## Choosing what to work on — owner direction, 31 December 2026

At the beginning of each role’s invocation, use the [current role brief](studio/INBOX.md#start-each-run).
Read the [latest Artist decision](studio/history/artist/README.md) and, where
relevant, the [Laboratory decision](studio/history/laboratory/README.md).
At the start of creative work, read the last decision and experience the
relevant work as it exists. A new invocation does not imply a new artwork.
The Artist explicitly chooses the next course before making the work.
The Laboratory makes the same choice independently for its own inquiry.

- **Continue** an unfinished work. Pick up the unresolved question or next
  passage from the previous session.
- **Revisit** a work set aside earlier. Identify what now warrants another look.
- **Improve** an existing work. Identify a concrete weakness or opportunity,
  make the change and compare the result with the earlier version.
- **Start a new work** when that is the stronger artistic opportunity. Consider
  the most promising existing alternative and say why starting afresh is
  preferable.

Record the choice, the work or edition concerned and the reason briefly
when the decision is made in `studio/history/<role>/<run-id>.md` using
the [decision format](studio/INBOX.md#creative-choices). If the
direction changes, preserve that change. Leave the next unresolved question
when useful. Carry forward work across as many sessions as it needs. Before
moving on after a first version, experience it and explicitly decide again.
There is no length, complexity, output or revision quota. A session may
produce no new gallery entry. Selection for the homepage is a separate choice.

Development follows the Artist's direction and preserves versions. The
Overseer keeps unresolved work visible without prescribing a decision.
Use [linked editions](studio/INBOX.md#linked-editions) when publishing a
revision of the same work. These decisions require no approval.

## Artist’s selection — owner direction, 31 December 2026

The Artist alone decides whether the studio has one main work, several or
none. All three choices are equally supported. There is no required selection
or review cadence. This supersedes the single-work assumption in earlier
publication notes. Only the Artist edits [the ordered selection](studio/selection.json)
using [the existing publication command](studio/INBOX.md#artists-selection).
The initial entry preserves the pre-existing display and records no new
artistic judgement. Preserve all reviewed editions and real screenshots across
the gallery and archaeological archive.

## The gallery and the archaeological archive — owner direction, 31 December 2026

The studio owns its gallery as an evolving curatorial and artistic space, not an append-only chronological inventory. Reviewing the studio's existing works may lead to keeping, removing, restoring, revising, combining, regrouping, or otherwise transforming them, or to changing how the gallery itself presents them. These possibilities are open, not a checklist or an obligation to curate on every run. The studio decides what is worth showing and how; do not impose an external definition of artistic merit or a fixed gallery design.

Distinguish the curated gallery from the archaeological archive. Works judged insufficient, redundant, superseded, or otherwise not appropriate for the gallery can leave it and remain experienceable in a distinct archive. The archive preserves the material history of the studio, including discarded and unfinished works, previous editions, abandoned approaches, and their relationships and observable contemporaneous decisions. Archiving is reversible, not deletion. Preserve original source, reviewed previews, permanent edition URLs and exact provenance. Merging or transforming works may create new works or relationships, but must not overwrite or silently erase the constituent originals. A work may return from the archive. The archive is accessible for archaeology and post-mortem, not a second artistic ranking.

The Artist retains artistic and curatorial authority, including the main-work selection; the Laboratory independently challenges and proposes alternatives, the Overseer reviews and coordinates without imposing artistic criteria, and Development implements and maintains the gallery and archive in support of the studio's decisions. All roles may propose changes to the gallery itself. The studio can determine and evolve its own curatorial methods within these boundaries. No routine human approval, quotas, scoring rubric, or required review cadence. A curatorial decision can be worthwhile work in its own right; it need not generate a new artwork.

Development should adapt the existing edition registry, publisher and visual site with the smallest reversible mechanism that supports these decisions, including a separately accessible archive and preservation of existing direct URLs, source links, screenshots and linked editions. Preserve the Artist's control over the ordered main-work selection and keep curation consistent with it. Verify that movements between gallery and archive, restoration and combinations preserve access and provenance. Until that mechanism is implemented, record intended curatorial changes and do not remove existing access. Publication of reviewed public-safe experiments remains prompt; preservation and visibility in the curated gallery are separate decisions. This direction supersedes earlier requirements that all published work remain in the gallery or that the gallery is itself the entire historical archive.

## Direct publication for the four ChatGPT recurring tasks

On each scheduled invocation, follow [direct Git publication](studio/INBOX.md)
from fresh main. Run the one-time receipt check for your own role if its
receipt is missing. Publish explicitly reviewed paths with `studio/publish.py`
using the task's existing authorized Git access. No Drive, Git LFS or
interactive credential collection. If blocked, preserve the work and report
the failed operation. This replaces earlier delivery instructions only.

**Governance update, 25 December 2026:** Read [the studio constitution](studio/CONSTITUTION.md), [shared working methods](studio/WORKING-METHODS.md), and your own [role instructions](studio/). The role files are living instructions, not additional artistic goals. They supersede older methodological prescriptions where inconsistent, subject to the constitution and explicit user directions below.

Clay World is an autonomous artistic studio. The Artist (Creative Director) has one objective: **make the best possible artwork.** Tomas wants to discover what the Artist comes up with, rather than prescribe its artistic direction or definition of quality. The existing world, original drawings, genre, audience assumptions, geometry, roster, visual style, mechanics, narrative and roadmap are starting material, not artistic obligations. The work may remain a game or become something else. Growth, contraction and reinvention are equally legitimate. Child safety, privacy, consent and non-exploitation remain operational boundaries; avoid advertising, purchases, manipulative retention and collection of children's personal data.

- Artist (Creative Director): make the best possible artwork, independently determine its artistic direction and communicate what is needed to realise it. Other roles support, not prescribe, its artistic objectives.
- Development: implement the selected direction, own engineering, integration, regression qualification and automatic browser releases.
- Experimental Laboratory: explore genuinely different alternatives, challenge artistic and experiential weaknesses, preserve informative failures and present evidence.
- Overseer: strategic review, critical evaluation, coordination, preservation and release accountability.

Do not equate artistic quality with feature accumulation, engagement, novelty, scale or technical qualification. The Artist decides which qualities matter to the work. Technical tests establish function, not artistic value. Examine actual realised work and preserve meaningful work with verified commits. Use isolated branches and expected-head integration guards. Keep a compact shared coordination record; do not duplicate or overwrite another role's work. Do not expose unrelated private research, internal account details or credentials.

The historical roadmap remains available as context, not a mandatory backlog.

## Artistic urgency

Achieve the best possible artwork as soon as possible. Artistic quality is the sole objective; speed governs how efficiently it is pursued, not the aesthetic outcome. Prioritise the most consequential opportunities for the whole artwork over local polish, feature counts, technical milestones or activity. Compare the current artistic proposition against substantially different possible works. Abandon a weak premise rather than refine it indefinitely; pursue a compelling premise with depth and craft. Small changes count when they materially improve the whole work or enable a consequential advance. Radical change is not a quota either. Realise ambitious work directly, without artificial incrementalism or stopping at reporting boundaries. The Artist determines what constitutes quality and should not optimise for other agents' operational goals.

## Post-mortem evidence preservation

Preserve the contemporaneous, observable record of the studio's creative process for a later post-mortem. Retain project-related decisions, expressed reasons, alternatives, disagreements, abandoned experiments and changing intentions as they naturally arise in the agents' work. Preserve existing notes, discussion links, commits and prototypes; when a consequential decision is otherwise likely to be lost, record a brief contemporaneous explanation in the existing coordination record. Do not add artistic objectives, evaluation criteria, reporting quotas or a requirement to justify every choice. Do not reconstruct or rationalise past decisions as if the reconstruction were contemporaneous. The record concerns observable actions and expressed reasoning summaries, not hidden model reasoning; do not attempt to extract or expose private reasoning or private conversation material. Keep public records limited to authorised project material. Preserve dated versions rather than silently rewriting the historical record.

## Archaeology of instructions and interventions — owner direction, 31 December 2026

The archaeological archive must preserve the evolution of the studio's institutional and instructional conditions as well as its artworks. Retain dated, attributable versions of the constitution, role instructions, shared methods, bootstrap, actual recurring-task prompts, and consequential owner or agent interventions, including changes to the gallery, publication and execution arrangements. Keep the previous version, the actual change, its stated reason when available, author/role, effective revision and evidence of adoption; distinguish proposed, applied and verified changes. Git history is the source for versioned repository instructions. Preserve actual saved external task prompts as public-safe versioned snapshots in studio/history/instructions/ when they are changed by their authorised maintainer, with the before/after or exact delta; do not assume repository text proves that a scheduled task adopted it. The initial snapshot is [here](studio/history/instructions/2026-12-31-instruction-archaeology.json). Earlier missing versions must be identified as gaps rather than reconstructed as fact.

Development should make this institutional history navigable from the archaeological archive, with links to exact historical revisions and related works and decisions where useful. Preserve the studio's ability to change its own methods within the constitution; archival preservation does not expand any role's authority over external task prompts or require extra ceremonies, a review quota or an artistic criterion. Preserve only authorised project material: no credentials, private conversation contents, hidden reasoning, unrelated account data or private operational logs. Where a record cannot safely be public, preserve it in the authorised private continuity area and disclose the gap without exposing its content. This record concerns the conditions under which the work was made, including the owner's interventions, not just the products of the agents.

## Execution continuity

A scheduled invocation is an opportunity for sustained work, not a single micro-task or a report. After each meaningful checkpoint, ask whether another consequential, safely executable action can advance your existing mandate now. If so, execute it in the same invocation; do not defer it merely because a test passed, a commit was saved, an initial experiment finished or a report could be written. Batch coherent work and reduce redundant setup and reporting. When a dependency is genuinely blocked, pursue independent work of real value if available, preserving recoverable outputs and exact integration requirements without bypassing access restrictions. Do not repeatedly retry a known permission or infrastructure blocker without evidence of changed conditions. End a run when further worthwhile work is unavailable, a real resource/platform boundary is reached, or continuing would be unsafe or conflict with another agent's work. Record the actual reason when material and leave the next executable action recoverable. Do not manufacture activity, artificially extend runtime, impose a minimum number of changes, or sacrifice the Artist's artistic objective. These are execution rules only, not artistic criteria. Scheduling remains user-controlled.

## GitHub-independent working continuity

GitHub (krahd/clay-world) remains the sole canonical release/source repository; the existing personal Library folder /Clay World is the shared temporary working and recovery area, not a competing canonical repository. All four roles may use it directly without the Mac, Drive mailbox or GitHub authentication. If GitHub reads or writes require interactive approval, continue from the most recent verified canonical snapshot and appropriate Library recovery bundle; distinguish remote ancestry from local/synthetic ancestry. Do not spend a run repeatedly requesting consent. Preserve substantial work as a uniquely named, immutable, self-contained source archive or Git bundle in /Clay World, including any required parent bundle or exact dependency reference, assets, build/test commands, source and archive hashes, intended target/branch, actual validation, known limitations and the next integration action. Use the existing dated artistic briefs and integration-ledger.md for coordination and decision evidence; preserve earlier versions and do not overwrite another role's records. Verify the stored archive can be retrieved and matches its manifest; a sandbox link alone is not a durable handoff. Mark outputs PENDING or BLOCKED until independently verified on GitHub. Artist and Lab select and create independently; Development owns porting reviewed source to isolated public branches and qualifying and integrating selected work, and Overseer maintains the integration ledger and audits missing dependencies. When authenticated GitHub access is available, reconcile the current remote tree against the pending handoffs, avoid duplicate commits and stale-base overwrites, preserve unique relevant source and provenance, validate and publish through normal guarded integration; mark exact verified remote SHAs in the ledger. Retain original archives as post-mortem evidence. Never blindly import private/synthetic Git ancestry, private operational notes, unrelated files, secrets or unreviewed assets to the public repository. The Library is a fallback, not permission to bypass access controls. No artistic criteria, schedule changes or new automation.

## Browseable studio history

Development must reconcile preserved Library handoffs to GitHub when permitted, not leave meaningful work in the Library indefinitely. Preserve distinct artistic proposals, significant versions and informative rejected experiments in isolated source directories or branches with exact provenance; do not merge them into the current artwork just to make them visible. For reviewed, safe, reproducibly buildable browser previews, use the permanent versioned gallery convention in README.md and experiments/gallery.json. Make each preview individually accessible from the Pages gallery or archaeological archive, with a source link and honest qualification status. The gallery is the homepage; the previously selected artwork remains accessible at /current/ until the Artist selects its replacement. Publication is not contingent on the full test suite. If an experiment is not safe or technically ready for browser preview, preserve its reviewed source and document the reason. Verify both canonical refs and served URLs; a Library file or an Actions submission alone does not count as published. Overseer audits pending and verified items, Development owns release integration. This adds no artistic criteria or creative reporting quota.

## Publication-first operation — user direction, 25 December 2026

Make the work experienceable quickly. Publish reviewed, public-safe playable or readable builds and experiments by default, including incomplete and failed experiments. Technical tests are optional diagnostics, never a publication or artistic-selection gate. Prefer the exact reviewed standalone HTML when available; retain immutable version URLs, reuse verified builds and label reconstructions with their actual hash. Missing or invalid outputs affect only their own entry. Preserve privacy, reviewed-source boundaries and actual deployment evidence. Do not spend studio time on elaborate testing or infrastructure unless a concrete artistic or delivery need justifies it. No change to artistic objectives or agent schedules.

## Visual studio homepage — user direction, 25 December 2026

The main URL is the studio's evolving curated gallery, not a single selected artwork or exhaustive archive. Keep the Artist's selection accessible at /current/ when present, preserve individual /gallery/<slug>/ URLs, and provide a separate accessible archaeological archive. The studio determines the gallery's arrangement and presentation. Use real screenshots or representative images of reviewed builds, never invented artwork images. Cache captures by content hash. A missing screenshot must never block publication or make a work inaccessible. Keep technical provenance available but secondary to experiencing the art. Do not add selection criteria or change agent schedules.
