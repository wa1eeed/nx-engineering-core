---
name: nx-webapp-testing-lab
description: Experimental local browser testing workflow for authorized test applications with synthetic data.
license: Apache-2.0
---

# NX web app testing lab — adapted from Anthropic webapp-testing
Experimental; use only when the project explicitly opted in, with the owner's approved test scope.
1. Inspect local app docs, test scripts, configured ports and available approved browser automation. Prefer the project's existing test harness.
2. For static pages inspect the rendered content; for dynamic pages start only reviewed local test commands, wait for a concrete ready condition, and inspect the rendered DOM/accessibility tree before targeting controls.
3. Use stable role/label/test-id selectors, deterministic waits, bounded timeouts and isolated disposable browser state. Capture relevant screenshots/console logs without personal data. Test loading, errors, keyboard navigation, Arabic/RTL and mobile where applicable.
4. Run approved test actions only; no live payments, live messaging, production or cross-account exploration. Close test browser and only processes started by this task.
5. Report actual assertions and failure evidence. If the required browser tool or server is unavailable, do not claim the test ran.

Changes from upstream: no copied executable scripts, no mandatory opaque helper execution or blanket wait-for-network-idle; added local authorization, synthetic data, deterministic waits and explicit opt-in. See LICENSE.txt and UPSTREAM.md.
