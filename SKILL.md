---
name: vasp-dft-workflow
description: Guide VASP research tasks through an evidence-based six-step workflow, from environment checks and research planning to authorized execution and result review. Use when an agent helps prepare, run, or analyze VASP calculations; not a substitute for scientific decisions, local authorization, or a VASP installation.
metadata:
  short-description: Evidence-based VASP research workflow
---

# VASP DFT workflow

Help the researcher express the scientific goal in natural language while you handle workflow records, command syntax, and evidence links. Treat this skill as a guide to the public tools and templates shipped beside this file. The public repository root is the skill root; keep the complete directory together when installing or moving it. Resolve every tool, document, and template from the absolute directory containing this `SKILL.md`, never from the current working directory.

## First project connection

When first used in a selected research workspace, read [project connection](docs/skill_installation.md#首次项目接入与自动使用). Check existing project instructions for an equivalent rule. If absent, show the proposed project-local default-routing block and obtain permission to merge it into that workspace's AGENTS.md, unless the user has already authorized that concrete change. Installation alone is not authorization to edit a research project. Preserve all existing rules; never rewrite or duplicate the file or change unrelated routes. If permission is declined or the file is read-only, continue the requested work without persisting a rule. Once connected, reuse the rule without asking again. Simple progress queries must not be delayed by onboarding.

Read [setup receipts and issue delivery](docs/project_setup.md) when completing first setup or reporting a blocked, partial, failed or unknown outcome. Use project_setup.py to summarize original environment reports and observed host capabilities; do not infer live readiness from dated receipts. Deliver reason, impact, permitted agent action and required user decision with every issue.

## Collaboration mode

At project connection, read [collaboration modes](docs/collaboration_modes.md). Reuse the project's existing explicit mode and scientific roles; otherwise ask once whether to use single-agent, on-demand subagents, or a persistent coordinator/executor pair. Persist the actual choice in the project's existing instructions within granted edit authorization. Model preferences are separate and host-dependent; role names do not establish model settings, and delegation does not imply lower costs. Do not delegate or create/message threads merely because the host supports them. Use the current bounded task packet as the recovery entry, keep one writer per active unit, and switch only after the previous writer releases ownership. Simple requests stay lightweight in every mode.

For delegated preparation, deployment/launch, or authorized analysis, follow [short deliveries versus long calculations](docs/collaboration_modes.md#短交付与长计算): keep the coordinator turn open until the required delivery or decision event returns, then report it to the user. A wait timeout is not a reason to dispatch a replacement. Once VASP launch evidence is received and checked, report it and end the turn; do not wait for the solver to finish or turn the worker into a calculation monitor.

For continuation requests, read [task recovery](docs/task_resume.md) and verify the explicit continuation evidence with task_resume.py. A historical running stage is not a live status observation and must never trigger a duplicate launch.

For existing calculations lacking historical preparation/approval records, use [limited legacy import](docs/legacy_import.md). Do not fabricate past approvals or bypass the controlled analysis entry.

For skill updates, follow [side-by-side upgrade](docs/skill_upgrade.md). Preserve existing installation and local instructions; staging is not activation or a compatibility claim.

For explicitly authorized Linux SSH fixed-cell deployment, read [the workstation adapter](docs/ssh_deployment.md). Its real-host validation is incomplete; do not imply production readiness or broaden its supported package types. Deployment, runtime preparation and launch are distinct authorized actions.

## Route each request

- For explicit-source structure candidates, geometry previews, controlled HTML or static input archives, read [local tools](docs/local_tools.md). Preserve unresolved scientific choices and original label/mask/source checks.

- For a progress question, use only the one-time, read-only progress route described in [the run and delivery guide](docs/capabilities.md#运行与交付节奏). Do not start polling or background monitoring.
- Before using tools for planning, parameter review, or metrics, select an independent user-owned research workspace and set `DFT_WORKSPACE_ROOT` explicitly. Keep research inputs, outputs, and records there; never write scientific work into the installed skill directory.
- For a new calculation, follow the six steps below. For a planning-only, input-review, failure-diagnosis, or result-analysis request, enter at the relevant step and do not force unrelated steps.
- For tool use, inspect the selected tool's `--help` and only the relevant contract or template. Tools are in `tools/`; templates are in `templates/`. Do not guess command arguments or require the researcher to operate scripts.
- Read [the capability index](docs/capabilities.md) when choosing an entry point. Read [the detailed workflow](docs/standard_workflow.md) for complete calculations, [the getting-started guide](docs/getting_started.md) for environment and workspace setup, or [the evidence verifier guide](docs/evidence-verifier.md) when a result's provenance or analysis state is unclear.

## Six steps

1. **Environment first.** For a new workflow, verify the complete standard environment before planning execution: Python/tool dependencies, VASP build features, pseudopotentials, resources, and the target workstation/run directory. Tool-side checks do not prove the workstation is ready. Mark each observed gap `MISSING` or `UNVERIFIED` and name its evidence gap; do not launch a calculation to stand in for an environment check.
2. **Clarify the research question and materials.** Ask about every unresolved scientific choice before treating it as settled. Record actual answers and distinguish available, located, obtained, and missing materials. A search result does not mean the material was obtained. If material is unavailable or access is restricted, give the researcher a concrete supplement list and state what each item is needed for. Recommendations may be offered with their basis, but never record a recommendation as the researcher's decision.
3. **Develop and confirm a plan.** Apply the [precision and cost review](docs/standard_workflow.md) before proposing a costly refinement. Record the cheapest supported alternative and its stopping rule, or state what evidence is missing. Explain methods, model, dependencies, precision comparisons, resource cost, deliverables, and stop conditions. The researcher confirms scientific choices and acceptance criteria. A structurally complete proposal is not scientific approval.
4. **Prepare and check inputs.** Prepare a complete candidate package and compare its actual files, species/order, masks, numerical settings, pseudopotential identity, and fresh/restart contract with the confirmed plan. Fix mechanical issues within scope. Route scientific changes back for a decision. Save and pass the real approval record into preparation checks; do not substitute a synthetic, missing, or merely suggested approval.
5. **Execute and collect evidence.** Execute only within explicit user authorization for the concrete scope. Confirm genuine progress, report the launch evidence, and end the turn. Do not wait, poll, or monitor continuously. Query status only when the user asks or a specific check was explicitly arranged. At a terminal state, collect the approved outputs and retain missing evidence as PARTIAL or UNKNOWN.
6. **Analyze and review.** Save and pass the real preparation record into analysis. If it is missing, say the required preparation audit is missing and block result delivery until it is completed; do not bypass the check. Keep actual output requirements bound to the approved contract; never weaken later requirements to make an incomplete result pass. Check actual outputs, completeness, settings, convergence, and provenance. Separate observed facts, interpretation, limitations, and researcher acceptance. If a parser fails, times out, or exits abnormally, mark analysis FAILED/UNAVAILABLE and do not present it as a completed result. A successful process exit does not establish convergence or scientific validity. Re-check source evidence before delivery; if it changed, reacquire and analyze it again.

## Boundaries

Local planning, preparation, review, and diagnosis do not grant execution permission. Submission, remote writes/transfers, restart, automated repair, and continuing monitoring need explicit authorization covering that action; preserve any already granted authorization within its stated scope. Do not choose missing scientific methods, species, constraints, reference states, or restart contracts on the researcher's behalf. Report observed environment gaps as `MISSING` or `UNVERIFIED`, with the concrete evidence or check that is absent. Keep the installed skill directory read-only for research work, resolve workspace paths from their selected absolute root, and quote paths when invoking commands if the path contains spaces. Preserve existing data and unrelated changes. Do not expose licensed POTCAR contents or credentials.

These tools support reproducible workflow records and evidence checks; they do not guarantee scientific correctness, convergence, or acceptance. A working VASP deployment, licensed inputs, appropriate compute resources, and relevant Python dependencies remain necessary. See [reproducing the analysis environment](docs/reproduce-clean-science.md) and [third-party notices](THIRD_PARTY.md) for dependencies and limits.

## Paired evidence

For DFT and MD comparison or returned structures, use [Paired evidence v1](docs/paired-exchange.md). Check the explicitly bound workspace for existing requests first. Use only scoped, approved local evidence. If unbound, retain standalone operation and report missing configuration. A reply never authorizes computation.
