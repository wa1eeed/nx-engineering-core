# Design source review — 2026-12-20

60 mentions map to 45 entries. Both motion lists contain the same 14 repositories. AffectUI has two site mentions and a repository. Impeccable has separate web and repository entries. Destinations were matched by visible labels and canonical project identity, not by verifying every short redirect. GitHub metadata and public descriptions are discovery signals only. No dependency, executable skill, remote MCP server or subscription was added.

The [catalog](../registry/design-sources.json) maps each entry to reviewers. Run `python3 scripts/nx_design.py office` for the office shortlist. Add a role ID to narrow it. The catalog is Core-only. It does not expand the existing upstream monitor or propagate extra skills to every product. Adapted denotes existing work. Pilot means evaluate first. Reference means study only. Alternative competes with another option. Optional requires a demonstrated need. Hold requires resolution before reconsideration.

| Source | Scope | Decision | License hint | NX use and boundary |
|---|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | web | adapted | check individual files | Define one original visual direction before composing screens. Preserve the approved Tajawal hierarchy. |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | web | pilot | MIT | Start with selected table, dialog and filter components. Own copied code and track upstream fixes. |
| [radix-ui/primitives](https://github.com/radix-ui/primitives) | web | pilot | MIT | Verify dialog focus return, keyboard traversal and RTL. Reuse primitives already present in selected components. |
| [dip/cmdk](https://github.com/dip/cmdk) | office | pilot | MIT | Search projects, tasks and experts. Enforce permissions server-side and provide a visible mobile trigger. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | web | pilot | Apache-2.0 | Run a separate visual critique after implementation. Compare actionable findings with human review. |
| [magicuidesign/magicui](https://github.com/magicuidesign/magicui) | marketing | optional | MIT | Limit decorative motion to one focal point. Exclude effects from operational tables. |
| [emilkowalski/sonner](https://github.com/emilkowalski/sonner) | web | pilot | MIT | Use transient confirmations. Keep failures and required approvals in a persistent inbox. |
| [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss) | web | pilot | MIT | Map semantic tokens to utilities and logical spacing. Preserve compatible existing styling. |
| [storybookjs/storybook](https://github.com/storybookjs/storybook) | web | pilot | MIT | Document loading, empty, denied, stale and Arabic overflow states with synthetic fixtures. |
| [emilkowalski/vaul](https://github.com/emilkowalski/vaul) | web | hold | MIT | Maintainer declares the project unmaintained. Review transitive drawer dependencies before adoption. |
| [tabler/tabler-icons](https://github.com/tabler/tabler-icons) | web | pilot | MIT | Use one icon family. Mirror directional icons only and label icon-only actions. |
| [tremorlabs/tremor](https://github.com/tremorlabs/tremor) | office | reference | Apache-2.0 | Study KPI layouts. Avoid importing a second component system for cards alone. |
| [recharts/recharts](https://github.com/recharts/recharts) | office | pilot | MIT | Chart accepted work and reopened tasks with denominators, time windows and a table alternative. |
| [mantinedev/mantine](https://github.com/mantinedev/mantine) | web | alternative | MIT | Retain in existing products where suitable. Evaluate independently of shadcn. |
| [saadeghi/daisyui](https://github.com/saadeghi/daisyui) | web | alternative | MIT | Consider for isolated prototypes. Avoid competing token and theme systems. |
| [flohoeller/affectui](https://github.com/flohoeller/affectui) | office | pilot | MIT | Prototype sanitized handoffs and tool outcomes. Verify component-level Pro terms before use. |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | media | optional | check individual files | Evaluate for scripted video production separately from runtime licensing and rendering cost. |
| [motiondivision/motion](https://github.com/motiondivision/motion) | office | pilot | MIT | Animate status transitions using reduced-motion preferences. Pause invisible scenes. |
| [airbnb/lottie-web](https://github.com/airbnb/lottie-web) | web | optional | MIT | Use licensed animation assets sparingly. Native builds require a separate compatible player. |
| [juliangarnier/anime](https://github.com/juliangarnier/anime) | web | alternative | MIT | Evaluate for complex SVG timelines only when the primary motion layer falls short. |
| [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas) | media | optional | MIT | Explain architecture and workflow transitions in recorded technical demos. |
| [ManimCommunity/manim](https://github.com/ManimCommunity/manim) | media | optional | MIT | Visualize mathematical explanations outside the operational bundle. |
| [jonobr1/two.js](https://github.com/jonobr1/two.js) | office | alternative | MIT | Evaluate as an alternative 2D renderer for vector scenes. |
| [konvajs/konva](https://github.com/konvajs/konva) | office | pilot | MIT (LICENSE) | Prototype selectable desks on canvas with a synchronized accessible HTML list. Verify LICENSE per revision. |
| [CreateJS/TweenJS](https://github.com/CreateJS/TweenJS) | office | alternative | MIT | Reserve for existing CreateJS timelines. Avoid another tween engine by default. |
| [lume/lume](https://github.com/lume/lume) | office | optional | MIT | Consider 3D only after measuring low-end mobile performance and proving a navigation benefit. |
| [mattdesl/gifenc](https://github.com/mattdesl/gifenc) | media | optional | MIT | Export short sanitized GIF previews. Never encode production telemetry. |
| [jeremyckahn/shifty](https://github.com/jeremyckahn/shifty) | web | alternative | MIT | Consider custom interpolation only for unsupported interactions. |
| [franciscop/ola](https://github.com/franciscop/ola) | office | optional | MIT | Smooth decorative counters only. Display exact incident totals immediately. |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | marketing | reference | MIT | Explore differing art directions without overriding the product identity. |
| [jakubkrehel/make-interfaces-feel-better](https://github.com/jakubkrehel/make-interfaces-feel-better) | web | reference | MIT | Review spacing, edges, hierarchy and interaction feedback in a second pass. |
| [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) | web | pilot | MIT | Compare keyboard, form and accessibility findings against a manual checklist. Pin reviewed guidance. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | web | reference | MIT | Review motion duration and interruption behavior. Test rapid input and reduced motion. |
| [inspora.design](https://inspora.design) | marketing | reference | check terms | Explore identity and layout references without reusing proprietary logos. |
| [affectui.com](https://affectui.com) | office | reference | check terms | Match the AffectUI repository entry. Check commercial rights for each example. |
| [60fps.design](https://60fps.design) | mobile | reference | check terms | Study iOS transitions. Validate Android conventions separately on devices. |
| [saaspo.com](https://saaspo.com) | marketing | reference | check terms | Compare SaaS positioning, pricing structure and calls to action. |
| [bencho.dev](https://bencho.dev) | web | reference | check terms | Inspect interaction patterns and license each component separately. |
| [footer.design](https://footer.design) | marketing | reference | check terms | Plan accessible footer navigation, legal pages and contact links. |
| [horizonx.so](https://horizonx.so) | marketing | reference | check terms | Assess premium assets only after commercial and redistribution rights review. |
| [land-book.com](https://land-book.com) | marketing | reference | check terms | Compare landing page structure across industries. Produce original compositions. |
| [boardui.com](https://boardui.com) | office | reference | check terms | Study dashboard density, hierarchy and responsive navigation. |
| [impeccable.style](https://impeccable.style) | web | reference | check terms | Companion to the Impeccable repository. Do not count twice in evaluations. |
| [thinkui.xyz](https://thinkui.xyz) | web | hold | check terms | Evaluate external MCP reference retrieval only after data-flow and permission review. |
| [uizze.com](https://uizze.com) | web | reference | check terms | Use as critique prompts for generic UI. Validate specific findings against user tasks. |

## Acceptance plan

1. Inspect the current stack. For compatible React web projects compare a thin set of shadcn components with existing UI. Use Tailwind tokens, reuse underlying primitives, one icon family and a small Storybook fixture set. Do not rewrite working products for visual uniformity.
2. For the office, build the event list first. Record event ID, project, run, expert, task, timestamp, safe action summary, evidence, status and reviewer. Deduplicate retries, redact payloads and enforce project access before delivery. A stale heartbeat changes visibility to unknown. Never invent activity or display private reasoning. Animate only observed changes. Preserve keyboard navigation and a static view.
3. For IBP, test a renewal request with RTL labels, long mixed identifiers, denied access, interrupted submission and status recovery. For native mobile, share tokens and interaction principles only. Validate platform navigation, touch targets, dynamic type and screen readers independently.
4. Compare alternatives on identical fixtures. Record task completion, errors, accessibility, layout at narrow widths, idle CPU, bundle change, interaction latency and cost. Reject regressions in critical flows. Before adoption verify pins, license scope, paid assets, maintenance and rollback. Record the owner and evidence in an ADR. Promote a reviewed subset through the existing source intake process.

## Owner UI component libraries — 2026-12-25

Added to the dashboard source registry (`registry/design-sources.json`, loaded by the console; visible in nxcore.nx.sa after owner deploy) for design/creativity/UI-UX experts: sonner, cmdk (light caution), input-otp, number-flow, embla-carousel, dnd-kit, react-day-picker, react-dropzone (light caution), TanStack Table, floating-ui. All MIT verified 2026-12-25; 8 checked safe, 2 caution flags preserved. Mostly React — stack fit per classified project, native pattern otherwise, applied with code evidence never named-only.
