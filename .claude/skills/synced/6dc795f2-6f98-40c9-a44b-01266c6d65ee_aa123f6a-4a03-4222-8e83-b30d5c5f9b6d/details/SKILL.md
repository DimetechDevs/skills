---
name: "details"
description: "Use when the user runs /details or asks to check an app for the 20 UX details; audits the app, adds the missing ones, and reports what changed."
---

# Details: 20-point UX polish pass

Check this app for the 20 details below. Add any that are missing and fit the app, then report exactly what changed.

## Step 1: Understand the app first
- Identify the stack: web (Next.js, React, Vite, plain PHP templates), React Native or Expo, native Android (Kotlin, Compose or XML), or iOS (SwiftUI or UIKit). Note the backend too (PHP/MySQL, Node, Supabase, etc.).
- Note the existing UI library, data-fetching library, animation library and design tokens. Every fix must reuse these. Do not introduce a parallel system.
- For a large app, focus on the most-used screens first: home or dashboard, lists, detail pages, checkout or payment, and auth.

## Step 2: Decide what applies
Not every detail fits every app. Mark an item **Not applicable** with a one-line reason instead of forcing it in. Typical cases:
- Desktop-only items (cmd+K, shortcut hints, safe triangle) do not apply to a phone-only app.
- Predictive back applies to Android only.
- Swipe-to-dismiss sheets and safe areas apply to mobile layouts only.
- OTP autofill applies only if the app sends verification codes.
- Idempotency keys apply only to actions that create or charge something.

## Step 3: The 20 details, and how to add each
1. **Skeleton loaders instead of spinners.** Use placeholder blocks shaped like the real content, so nothing shifts when the data arrives. Use the UI library's Skeleton component if it has one. On Android, use a shimmer or placeholder modifier.
2. **Optimistic updates.** Update the UI immediately and roll back on error. In TanStack Query, use `onMutate` with a snapshot and restore it in `onError`. In SWR, use `mutate` with `optimisticData`. In Compose, update the state first and revert on failure.
3. **Command menu (cmd+K).** Use `cmdk` or the UI library's Command component. Open it on ⌘K on Mac and Ctrl+K elsewhere. List navigation targets and common actions.
4. **Keyboard shortcut hints.** Show shortcuts in tooltips and menu items using `<kbd>`. Show the correct modifier for the platform (⌘ or Ctrl).
5. **Undo toasts instead of confirm dialogs.** For reversible actions such as delete or archive, act immediately and show a toast with an Undo button. Implement this with a soft delete or a delayed commit. Keep confirm dialogs only for truly irreversible or high-stakes actions.
6. **Stale-while-revalidate.** Show cached data instantly and refresh it in the background, using SWR, TanStack Query, or `Cache-Control: stale-while-revalidate` on the server. On mobile, read from local cache or a Room/SQLite database first.
7. **Pre-rendering for the most-opened pages.** In Next.js, use static generation or ISR, and prefetch with `<Link>`. On other sites, use Speculation Rules (`<script type="speculationrules">`) to prerender likely next pages.
8. **Blurred image placeholders.** Use `next/image` with `placeholder="blur"`, or blurhash/thumbhash, and fade the real image in. On Android, use a Coil placeholder with crossfade. Always reserve the image's size so the layout does not shift.
9. **View transitions between pages.** Use the View Transitions API (`document.startViewTransition`, or `@view-transition { navigation: auto; }` for multi-page sites), or the framework's equivalent. Respect `prefers-reduced-motion`.
10. **Swipe-to-dismiss sheets on mobile.** Bottom sheets should close with a downward swipe, using Vaul (web), `@gorhom/bottom-sheet` (React Native), or `ModalBottomSheet` (Compose).
11. **Interruptible animations.** Prefer CSS transitions or springs (Framer Motion, Reanimated, Compose `Animatable`) over fixed keyframes, so a new input redirects the animation mid-way instead of waiting for it to finish.
12. **Predictive back gestures (Android).** Set `android:enableOnBackInvokedCallback="true"`. Use `OnBackPressedCallback`, or `PredictiveBackHandler` in Compose, instead of overriding the deprecated `onBackPressed`.
13. **Tap targets bigger than the icon.** Make touch areas at least 44×44pt on iOS and 48×48dp on Android, while leaving the icon its visual size. Expand the area with padding or a pseudo-element (web), `hitSlop` (React Native), or `minimumInteractiveComponentSize` (Compose).
14. **Safe area insets.** On web, add `viewport-fit=cover` and use `env(safe-area-inset-*)` padding. In React Native, use `react-native-safe-area-context`. On Android, call `enableEdgeToEdge()` and apply `WindowInsets`. Check fixed headers, bottom navigation and floating buttons.
15. **One-time code autofill.** On web, add `autocomplete="one-time-code"` and `inputmode="numeric"` (and optionally WebOTP). On Android, use the SMS Retriever or SMS User Consent API. On iOS, set `.textContentType(.oneTimeCode)`.
16. **Tabular numbers.** Apply `font-variant-numeric: tabular-nums` (Tailwind `tabular-nums`) to prices, totals, counters, timers and table columns. On Android, use `fontFeatureSettings = "tnum"`.
17. **Balanced headlines.** Apply `text-wrap: balance` to headings and `text-wrap: pretty` to short paragraphs, so no single word is left on the last line.
18. **Smooth continuous corners.** On iOS, use `RoundedRectangle(cornerRadius:, style: .continuous)` or `cornerCurve = .continuous`. On web, use `corner-shape: squircle` where supported, with a normal `border-radius` fallback. On Android, use a squircle shape only if the design calls for it.
19. **Idempotency keys.** For any create, pay or charge action, generate a UUID on the client per submission attempt and send it as an `Idempotency-Key` header. On the server, store the key with a unique constraint and return the original response on repeats. Also disable the button while the request is pending. If the backend is not in this repo, describe exactly what the server needs.
20. **Safe triangle for submenus.** Use a menu library that already handles this (Radix, Headless UI, React Aria). For custom menus, keep the submenu open while the pointer moves inside the triangle between the cursor and the submenu.

## Rules
- Match the existing code style, components and tokens.
- Ask before adding a new dependency or making a large structural change. Prefer what is already installed.
- Keep each change small and scoped to the detail it adds. Do not refactor unrelated code.
- Respect accessibility: `prefers-reduced-motion`, focus states, and screen reader labels.
- After making changes, run the build, the type check and the tests if they exist, and fix anything you broke.

## Step 4: Report
End with a table containing one row per detail:

| # | Detail | Status | What changed / why not | Files |

Use one of these statuses for each row: **Already there**, **Added**, **Not applicable**, or **Skipped** (with the reason, such as needing a new dependency or backend access).

After the table, give a short **How to test** list for each item you added, followed by any follow-ups that need the user's decision.