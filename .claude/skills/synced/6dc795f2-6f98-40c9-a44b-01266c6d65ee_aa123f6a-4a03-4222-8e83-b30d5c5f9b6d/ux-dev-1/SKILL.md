---
name: "ux-dev-1"
description: "UX build standards: apply 20 proven details (skeletons, optimistic updates, undo toasts, safe areas, tabular numbers, idempotency keys, etc.) while building new apps, screens or features on web, React Native, Android or iOS."
---

# UX Dev Standards (ux-dev-1)

Use these standards while **building** app UI: a new app, screen or feature. They are defaults to bake in as you write the code, not a checklist to bolt on at the end. To check an existing app instead, use ux-polish-audit.

## Core rules

- **Fit first.** Apply a detail only where it fits the app and the screen. Don't force a command menu into a small app or a bottom sheet into a desktop dashboard.
- **Use what's there.** Before adding a library, check what the project already has: motion or Reanimated, sonner or another toast library, TanStack Query or SWR, shadcn/Radix (which includes cmdk, Vaul and dropdown submenus), Floating UI. If you're starting fresh, choose the ecosystem standard and say why.
- **Match the project's style**: file layout, naming, component patterns and CSS approach.
- **Reduced motion, always.** Every animation must respect it:
  - Web: `@media (prefers-reduced-motion: reduce)` or `useReducedMotion`.
  - React Native: `AccessibilityInfo.isReduceMotionEnabled` or Reanimated's `ReduceMotion.System`.
  - Android: `ANIMATOR_DURATION_SCALE`.
  - iOS: `accessibilityReduceMotion`.
  - Reduced means a fade or nothing, never a broken state.
- **Money is special.** Never use optimistic updates or stale cached data for payments, balances, stock counts, checkout totals, or anything where wrong data costs money. Those always show fresh, confirmed server data.
- **Don't fake the backend.** If a detail needs server support that doesn't exist yet (soft delete, image hashes, idempotency storage), build the client side so it's ready and state what the backend needs.
- **Run the project's checks** (lint, typecheck, tests, build) before calling the work done.

## While showing data

**Skeleton loaders**
- For any remote data, render the *same* component as the loaded state with a loading flag or placeholder data, so nothing jumps when data arrives.
- Show the skeleton only after about 300ms (use a delay timer).
- Add `aria-busy="true"` on the loading container (web).
- Turn the shimmer off under reduced motion.

**Stale-while-revalidate**
- Show cached data instantly and refetch in the background, on window focus and on network reconnect.
- Use the data library's built-in support (TanStack Query, SWR). Don't hand-roll a cache.
- Opt money and stock queries out of caching.

**Image placeholders**
- Always reserve an image's exact size (width/height or aspect-ratio) so the layout doesn't shift.
- If records carry a BlurHash or ThumbHash, show the blur at that size while the real image loads.
- When building an upload flow, compute and store the hash on upload.

**Tabular numbers**
- Use on timers, prices, counters, totals and table columns:
  - Web: `tabular-nums`.
  - React Native: `fontVariant: ['tabular-nums']`.
  - Compose: `fontFeatureSettings = "tnum"`.
  - SwiftUI: `.monospacedDigit()`.

## While changing data

**Optimistic updates**
- For small actions (likes, checkboxes, toggles, renames), update the UI immediately.
- If the request fails, roll back and show an error toast.
- Use `useOptimistic` in React 19, or the data library's `onMutate` / `optimisticData` with rollback.
- Never for payments.

**Undo instead of confirm**
- For reversible actions (delete, archive, remove), skip the confirm dialog. Act immediately and show an Undo toast for 5 to 10 seconds with `role="status"`.
- Back it with a soft delete (`deleted_at`) or a delayed request that fires when the toast expires. Flush pending actions if the user leaves the page.
- Keep confirm dialogs only for irreversible actions.

**Idempotency keys**
- Applies to payments and anything that creates a record (orders, sales, invoices, sign-ups).
- Make a UUID (`crypto.randomUUID()`) when the user starts the action, and keep it in a ref or state.
- Send it as the `Idempotency-Key` header on every retry of that action. Reset it only after success.
- With Stripe SDKs, pass the `idempotencyKey` option.
- When writing the API too, store each key with its response and return the stored response on repeats.

**Busy buttons**
- Disable the submit button (and set `aria-busy` on web) while its request runs.

## While building navigation and motion

**View transitions (web)**
- Same-page state changes: `document.startViewTransition`, with a fallback when the API is unsupported.
- Between pages in a multi-page app: `@view-transition { navigation: auto; }`. Router support: React Router has a `viewTransition` prop; Next.js support is experimental, so check the version.
- Give elements that move between views a shared `view-transition-name`.
- Keep durations under 300ms, and turn transitions off under reduced motion.

**Prerendering (web)**
- Only for full-page navigations: multi-page apps and SSR without client routing. Skip in single-page apps whose router already prefetches (Next.js `<Link>` does).
- Add speculation rules with `"eagerness": "moderate"` for same-site links.
- Exclude logout and any link that changes data.

**Interruptible animations**
- Use springs that reverse from their current position and speed when interrupted: motion springs, Reanimated `withSpring`, Compose `Animatable` or `animate*AsState`, SwiftUI `.spring`.
- No CSS `@keyframes` on anything a user can interrupt. Use transitions or springs instead.
- Never block input while something animates.

**Bottom sheets**
- Sheets follow the finger and close on distance or a quick flick:
  - Web: Vaul (shadcn Drawer).
  - React Native: @gorhom/bottom-sheet.
  - Compose: `ModalBottomSheet`.
  - SwiftUI: `presentationDetents`.
- Always include a visible close button too.

**Predictive back (Android)**
- Handle back with `OnBackPressedCallback`, or `BackHandler` / `PredictiveBackHandler` in Compose. Never override `onBackPressed()`.
- Predictive back is on by default when targeting Android 16 (API 36). Below that, set `android:enableOnBackInvokedCallback="true"` in the manifest.

## While laying out screens

**Tap targets**
- At least 44×44 pt on iOS, 48×48 dp on Android and 44×44 CSS px on web, even when the icon is smaller.
- Use `hitSlop` or padding (React Native), padding or a `::before` hit area (web), or `minimumInteractiveComponentSize()` (Compose).
- Make sure enlarged targets don't overlap their neighbors.

**Safe areas**
- Nothing tappable sits under the notch, the Dynamic Island or the home indicator:
  - Web: `viewport-fit=cover`, plus `env(safe-area-inset-*)` padding on fixed headers, footers and bottom navs. Always add both together.
  - React Native: `react-native-safe-area-context`.
  - Android: `enableEdgeToEdge()` plus `safeDrawingPadding()` or `windowInsetsPadding`. Edge-to-edge is enforced from API 35.

**Continuous corners**
- SwiftUI: `RoundedRectangle(cornerRadius:style: .continuous)`.
- UIKit: `layer.cornerCurve = .continuous`.
- React Native (iOS): `borderCurve: 'continuous'`.
- Web: add `corner-shape: squircle` next to `border-radius`. Only Chromium draws it and other browsers ignore it.

**Text wrapping (web)**
- `text-wrap: balance` on headings and short titles, `text-wrap: pretty` on paragraphs (Tailwind `text-balance` and `text-pretty`).
- Compose: `LineBreak.Heading` and `LineBreak.Paragraph`.

## While building forms and login

**One-time codes**
- One input with `autocomplete="one-time-code"` and `inputmode="numeric"`. iOS: `textContentType(.oneTimeCode)`. Android: SMS Retriever or SMS User Consent API.
- For a 6-box design, keep a single real input behind the boxes.
- The SMS text should end with a line like `@yourdomain.com #123456`.

## For apps people use every day

These apply to dashboards, admin tools, POS back-offices and internal tools. Skip them for small consumer apps and mobile-only apps.

**Command menu**
- Cmd+K or Ctrl+K opens a search of every page and key action. Use cmdk (shadcn Command) if available.
- Fully usable by keyboard: arrows, Enter and Esc.
- Trap focus while open and return it on close.

**Shortcut hints**
- Show each action's shortcut in menus, tooltips and the command menu, using `<kbd>`.
- Show ⌘ on Mac and Ctrl elsewhere. Detect Mac with `navigator.userAgentData?.platform ?? navigator.platform`.
- Shortcuts don't fire while typing. Ignore events whose target is an input, textarea, select or contenteditable element, or where `isComposing` is true.

**Safe triangle**
- Hover menus with submenus don't switch while the cursor moves diagonally toward the open submenu.
- Radix/shadcn submenus already do this. Otherwise use Floating UI `useHover` with `handleClose: safePolygon()`.

## Platform cheat sheet

| Detail | Web | React Native | Compose | SwiftUI |
|---|---|---|---|---|
| Animation | motion / CSS transitions | Reanimated | Animatable | .spring |
| Toast | sonner / existing | existing / Snackbar lib | Snackbar | custom overlay |
| Sheet | Vaul | @gorhom/bottom-sheet | ModalBottomSheet | presentationDetents |
| Safe area | env(safe-area-inset-*) | safe-area-context | safeDrawingPadding | built in |
| Tap target | padding / ::before | hitSlop | minimumInteractiveComponentSize | .contentShape + frame |
| Numbers | tabular-nums | fontVariant | tnum | .monospacedDigit |
| Corners | corner-shape: squircle | borderCurve | (skip) | .continuous |
| Back | (n/a) | react-navigation | PredictiveBackHandler | (n/a) |

## After building

End your reply with a short **UX details applied** note:
- Which details went in and where (file or component).
- Which relevant ones were left out, and why (doesn't fit, or needs backend: say what).

Keep it brief. Don't list all 20 unless the user asks.