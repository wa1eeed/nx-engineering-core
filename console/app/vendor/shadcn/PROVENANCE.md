# shadcn/ui provenance (D76)

- Source: https://github.com/shadcn-ui/ui (owner-requested 2026-12-20)
- License: MIT (see LICENSE)
- Applied: Button (variants/sizes), Badge, Card family, Input, Separator,
  Skeleton, Alert family, Table family — upstream component APIs, variant
  names and `data-slot` conventions, owned copied code adapted to NX
  plain-CSS tokens in `console/app/globals.css` (D76 section).
- Not adopted: Tailwind runtime/CDN and Radix dependencies (console CSP
  `default-src 'self'` and existing bundle; no new runtime dependency).
  Dialog/select remain native elements styled to the same tokens for
  keyboard/RTL safety.
- Identity: light surfaces, NX blue #205295/#2C74B3 accent only, no navy
  dominance (owner D72). AffectUI agent-specific components retained.
