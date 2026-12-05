# UX, UI and accessibility

## Contents
- How to review without seeing the screen
- UX flows and states
- Forms
- UI consistency
- Accessibility (WCAG 2.2 AA)
- Responsive and mobile
- Perceived performance
- SEO and sharing
- Trust and polish

## How to review without seeing the screen
Read components, routes, and styles; look for patterns that are almost always bad UX. If a running URL or screenshots are available, use them (Lighthouse, axe, keyboard-only walkthrough). Label code-derived UX observations as Risk, and ask for screenshots for visual judgments.

## UX flows and states
Every screen and async action needs **all** states, and missing ones are the most common amateur tell:
- **Loading** (skeletons/spinners, no layout jump), **empty** (explain and give a next step), **error** (what happened, what to do, retry), **success** (confirmation), **partial/offline**, **permission denied**, **not found**.
- Primary user journey completes in minimal steps; the main call to action is obvious; destructive actions need confirmation or undo.
- Onboarding: first-run experience, sensible defaults, progressive disclosure.
- Navigation: clear location, back behavior works, deep links work, 404 page helpful.
- Feedback within 100 ms for clicks; disable buttons during submit to prevent double submission.
- Error messages are human, specific, and blame the system, not the user.

## Forms
Labels always visible (not placeholder-only); correct input types and `autocomplete` attributes; inline validation after blur, not while typing; preserve entered data on error; clear required/optional marking; accept reasonable formats (phone, spaces in card numbers); password show/hide; avoid CAPTCHA unless needed; server-side validation too.

## UI consistency
Design tokens (colors, spacing, type scale) defined once; consistent components (buttons, inputs, modals) rather than one-offs; sufficient whitespace; clear visual hierarchy; limited font families; dark mode only if done properly; icons with meaning plus labels; consistent copy tone and terminology; date/number/currency localized.

## Accessibility (aim for WCAG 2.2 AA)
Why it matters: roughly one in six people live with a disability, many laws (ADA, EAA/EN 301 549, Section 508) apply to commercial products, and accessible design also improves SEO and usability for everyone. For client work, it is a legal exposure.
Check:
- **Semantics**: real `button`, `a`, `nav`, `main`, headings in order, lists, `label` for inputs; no clickable `div`s without role/keyboard support.
- **Keyboard**: everything reachable and operable, visible focus indicator, logical tab order, no keyboard traps, skip link, modals trap focus and restore it.
- **Text alternatives**: meaningful `alt` (empty for decorative), captions/transcripts for media, accessible names on icon buttons.
- **Contrast**: text 4.5:1 (large text 3:1), UI components 3:1; never convey meaning by color alone.
- **Zoom and text size**: works at 200% zoom, no fixed-px text that cannot scale, respects `prefers-reduced-motion`.
- **Targets**: touch targets at least 24px (aim 44px).
- **ARIA**: used only when native HTML cannot do it; correct roles/states; live regions for async updates and errors.
- **Language**: `lang` attribute set; page `title` unique per route.
- **Forms/errors**: errors programmatically associated with fields and announced.

## Responsive and mobile
Mobile-first layout, viewport meta tag, no horizontal scroll, fluid typography and spacing, tap-friendly controls, tested on real small screens and slow networks (throttle to 4G). Safe areas, keyboard overlap on inputs, and PWA/offline only if valuable.

## Perceived performance
Skeleton screens, optimistic UI for safe actions, prefetch likely next routes, avoid layout shift, progressive image loading. Targets in `performance.md`.

## SEO and sharing (public sites)
Unique title/description per page, semantic headings, canonical URLs, `sitemap.xml`, `robots.txt`, Open Graph/Twitter cards, structured data where relevant, SSR/SSG for crawlable content, fast LCP, clean URLs, 301s on moves.

## Trust and polish
Favicon, proper 404/500 pages, legal pages linked, consistent branding, no lorem ipsum or debug text, working contact/support path, clear pricing and refund text for paid products, email templates that render well and have unsubscribe.
