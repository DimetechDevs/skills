---
name: "ux-polish-audit"
description: "Audit an app against 20 proven UX details (skeletons, optimistic updates, undo toasts, view transitions, safe areas, idempotency keys, etc.) and build the ones that fit. Use when asked for a UX polish pass or UX audit."
---

# UX Polish Audit

Check the project against the 20 UX details below. For each one: if it fits this project and isn't done yet, build it. Skip the ones that don't fit, and the ones that need backend work you can't do from here.

If the user names specific items ("just 5, 16 and 17"), only do those, but still report on them in the same format.

## 1. Before changing anything

1. **Identify the platform and stack.** Read package.json, app.json, build.gradle(.kts), AndroidManifest.xml, Package.swift or the Xcode project. Note: web (React/Next/Vue/plain), React Native/Expo, native Android (Views or Compose), iOS (SwiftUI/UIKit). Note the React version (useOptimistic needs 19) and the router.
2. **Inventory what's already installed**, so you reuse it instead of adding libraries:
   - Animation: motion/framer-motion, react-native-reanimated, Compose animation, SwiftUI.
   - Toasts: sonner, react-hot-toast, shadcn toast, Snackbar.
   - Data fetching/cache: TanStack Query, SWR, Apollo, RTK Query, Next.js fetch cache.
   - UI kit: shadcn/Radix (includes cmdk Command, Vaul Drawer, DropdownMenu), Headless UI, MUI, Floating UI.
3. **Find the project's checks** (lint, typecheck, test, build scripts or Gradle tasks). Run them once now to record the baseline. Failures that exist before you start aren't yours to fix, but mention them in the report.
4. **Create a task list** with all 20 items.

## 2. Rules while building

- **Use what the project already has** before adding a library. If a new dependency is truly needed, pick the ecosystem standard and say why in the report.
- **Match the existing code style**: file layout, naming, component patterns, CSS approach (Tailwind vs CSS modules vs styled), formatting.
- **Every animation respects reduced motion**:
  - Web: `@media (prefers-reduced-motion: reduce)` or motion's `useReducedMotion`.
  - React Native: `AccessibilityInfo.isReduceMotionEnabled` or Reanimated's `ReduceMotion.System`.
  - Android: check `Settings.Global.ANIMATOR_DURATION_SCALE` (0 means off).
  - iOS: `@Environment(\.accessibilityReduceMotion)` or `UIAccessibility.isReduceMotionEnabled`.
  - Reduced motion means a fade or no animation, not a broken state.
- **One item at a time.** Build it, run the checks, fix what you broke, mark it done, then move on. Never batch several items before checking.
- **Don't fake the backend.** If an item needs schema, API or server changes you can't make from this repo, do the client part only if it's useful on its own. Otherwise skip, and state exactly what the backend needs.
- **Money is special.** Never use optimistic updates or stale-while-revalidate for payments, balances, stock counts, prices at checkout, or anything where showing wrong data costs money.

## 3. The 20 details

For each item: what it is, when it fits, how to tell it's already done, and how to build it.

### 1. Skeleton loaders (Apple)
Gray blocks in the shape of the real layout while content loads.
- **Fits:** any screen that loads remote data.
- **Already done if:** you find Skeleton/shimmer/placeholder components on data screens.
- **Build:**
  - Render the *same* component as the loaded state, with a loading flag or placeholder data, so nothing jumps when the data arrives.
  - Only show the skeleton after about 300ms (use a delay timer) so fast loads don't flash.
  - Add `aria-busy="true"` on the loading container (web).
  - Turn the shimmer off under reduced motion.

### 2. Optimistic updates (React)
Small actions (likes, checkboxes, renames, toggles) update the screen right away and roll back with an error if the request fails.
- **Fits:** apps with small, frequent mutations.
- **Never for:** payments or money (see Rules).
- **Already done if:** you find useOptimistic, TanStack Query `onMutate` with rollback, or SWR `optimisticData`.
- **Build:**
  - React 19: `useOptimistic`. Otherwise use the data library's optimistic pattern.
  - On failure, roll back and show an error toast.

### 3. Command menu (Linear)
Cmd+K or Ctrl+K opens a search of every page and action, usable with the keyboard alone.
- **Fits:** only apps people use every day, like dashboards, admin tools, POS back-office and internal tools.
- **Skip for:** marketing sites, simple consumer apps and mobile-only apps.
- **Already done if:** you find cmdk or a Command palette bound to K.
- **Build:**
  - Use shadcn `Command`/cmdk if available.
  - Index all routes plus key actions.
  - Support arrow keys, Enter and Esc, with focus trapped while open and returned on close.

### 4. Shortcut hints (Superhuman)
Show each action's keyboard shortcut in menus, tooltips and the command menu.
- **Fits:** web or desktop apps that have keyboard shortcuts, or that gained them in item 3.
- **Already done if:** you find `<kbd>` hints with platform detection.
- **Build:**
  - Detect Mac with `navigator.userAgentData?.platform ?? navigator.platform`. Show ⌘ on Mac and Ctrl elsewhere.
  - Shortcuts must not fire while typing. Ignore events whose target is an input, textarea, select or contenteditable element, or where `event.isComposing` is true.

### 5. Undo toasts (Gmail)
For anything reversible (delete, archive, remove), drop the confirm dialog. Do the action right away and show an Undo toast for 5 to 10 seconds.
- **Fits:** any reversible destructive action.
- **Keep confirm dialogs for:** irreversible actions.
- **Already done if:** deletes show an Undo toast instead of a dialog.
- **Build:**
  - Back the toast with a soft delete (a `deleted_at` field, which needs backend support) or a delayed request that fires when the toast expires.
  - With a delayed request, flush pending actions if the page unloads or the user navigates away.
  - The toast must have `role="status"`. Check what the toast library renders and add it if missing.

### 6. Stale-while-revalidate (Vercel)
Show cached data instantly and refetch in the background, again on window focus and again on network reconnect.
- **Fits:** read-heavy screens.
- **Not for:** balances, stock counts, or anything where old data costs money. Set those queries to always fetch fresh.
- **Already done if:** TanStack Query or SWR is in use with its defaults (`refetchOnWindowFocus` and `refetchOnReconnect` are on by default).
- **Build:** use the existing data library and configure it. Don't hand-roll a cache.

### 7. Prerendering (Chrome)
Speculation rules for same-site links.
- **Fits:** web apps with full-page navigations (multi-page apps, SSR without client routing).
- **Mostly skip for:** single-page apps whose router handles navigation. Speculation rules only help full navigations, and Next.js `<Link>` already prefetches. Check what the router prefetches first.
- **Build:**
  - Add a `<script type="speculationrules">` with `"eagerness": "moderate"` and `"where"` matching same-site `href`s.
  - Exclude logout and any link that changes data (GET links that delete, toggle or sign out).

### 8. BlurHash placeholders (Wolt)
Store a BlurHash or ThumbHash with each uploaded image, and show the blur at the image's exact size while the real one loads.
- **Fits:** apps with user-uploaded images.
- **Usually needs backend:** computing and storing the hash on upload. If the API doesn't return a hash, skip and say what's needed.
- **Already done if:** image records include a hash.
- **Build the client part anyway:** always reserve the image's exact size (width/height or aspect-ratio) so the layout doesn't shift.

### 9. View transitions (Chrome)
Smooth transitions between states and pages.
- **Fits:** web apps.
- **Build:**
  - Same-page state changes: `document.startViewTransition`, with a fallback that just applies the change when the API is unsupported.
  - Between pages in a multi-page app: `@view-transition { navigation: auto; }`.
  - Router support: React Router has a `viewTransition` prop. Next.js support is experimental, so check the version.
  - Give elements that move between views the same `view-transition-name`.
  - Keep durations under 300ms (`::view-transition-old/new(*)`).
  - Disable the animations under reduced motion.

### 10. Swipe-to-dismiss sheets (Apple)
Bottom sheets follow the finger and close on distance or a quick flick.
- **Fits:** apps with bottom sheets or mobile drawers.
- **Build with:**
  - Web: Vaul (shadcn Drawer).
  - React Native: @gorhom/bottom-sheet.
  - SwiftUI: `presentationDetents`.
  - Compose: `ModalBottomSheet`, which already swipes.
- **Always keep a visible close button too.**

### 11. Interruptible animations (Apple)
Springs that reverse from their current position and speed when interrupted.
- **Fits:** any app with animations on interactive elements.
- **Build:**
  - Use springs: motion springs, Reanimated `withSpring`, Compose `Animatable` or `animate*AsState`, SwiftUI `.spring`.
  - Replace CSS `@keyframes` on anything a user can interrupt with CSS transitions or springs.
  - Never block input (`pointer-events: none`, disabled state) while something animates.

### 12. Predictive back (Android)
The back swipe can preview the previous screen.
- **Fits:** Android only. Skip for web and iOS.
- **Build:**
  - Replace `onBackPressed()` overrides with `OnBackPressedCallback`. In Compose, use `BackHandler` or `PredictiveBackHandler`.
  - Predictive back is on by default when targeting Android 16 (API 36). Below that, set `android:enableOnBackInvokedCallback="true"` in the manifest.
  - React Native: check that react-navigation and react-native-screens are recent enough to support it.

### 13. Hit slop (React Native)
Every tap target is at least 44×44 pt on iOS and 48×48 dp on Android, even when the icon is smaller. On web, aim for 44×44 CSS px.
- **Fits:** all apps with small icon buttons.
- **Build:**
  - React Native: `hitSlop` or padding.
  - Web: padding, or a `::before` pseudo-element that extends the clickable area.
  - Compose: `minimumInteractiveComponentSize()`, which Material 3 applies by default.
- Make sure enlarged targets don't overlap their neighbors.

### 14. Safe-area insets (Apple)
Nothing tappable sits under the notch, the Dynamic Island or the home indicator.
- **Build:**
  - Web: add `viewport-fit=cover` to the viewport meta, and `env(safe-area-inset-*)` padding on fixed headers, footers and bottom navs. Only add `viewport-fit=cover` if you also add the padding.
  - React Native: `react-native-safe-area-context` (`SafeAreaProvider` and `useSafeAreaInsets`).
  - Android: edge-to-edge is enforced when targeting API 35+. Use `enableEdgeToEdge()` with `safeDrawingPadding()` or `windowInsetsPadding`.

### 15. One-time-code autofill (Apple)
OTP codes from text messages fill in automatically.
- **Fits:** only apps with SMS or phone OTP login.
- **Build:**
  - Web: one input with `autocomplete="one-time-code"` and `inputmode="numeric"`. If the design shows 6 boxes, keep a single real input behind them.
  - iOS: `textContentType(.oneTimeCode)`.
  - Android: SMS Retriever or SMS User Consent API.
  - The text message should end with a line like `@yourdomain.com #123456`. That template usually lives on the backend, so only change it if it's in this repo.

### 16. Tabular numbers (CSS)
Digits all take the same width, so numbers don't shift as they change.
- **Fits:** timers, prices, counters, totals and table columns.
- **Build:**
  - Web: `font-variant-numeric: tabular-nums` (Tailwind `tabular-nums`).
  - React Native: `fontVariant: ['tabular-nums']`.
  - Compose: `fontFeatureSettings = "tnum"`.
  - SwiftUI: `.monospacedDigit()`.

### 17. Balanced headlines (CSS)
Lines in headings and paragraphs break more evenly.
- **Fits:** web apps, and Compose.
- **Build:**
  - Web: `text-wrap: balance` on headings and short titles, `text-wrap: pretty` on paragraphs (Tailwind `text-balance` and `text-pretty`).
  - Compose: `LineBreak.Heading` and `LineBreak.Paragraph`.
  - React Native and iOS: skip.

### 18. Continuous corners (Apple)
Smoother squircle-style corners.
- **Build:**
  - SwiftUI: `RoundedRectangle(cornerRadius:style: .continuous)`.
  - UIKit: `layer.cornerCurve = .continuous`.
  - React Native (iOS): `borderCurve: 'continuous'`.
  - Web: add `corner-shape: squircle` next to the existing `border-radius`. Only Chromium draws it and other browsers ignore it. Check it in Chrome, since the radius may need adjusting.
  - Compose: skip unless a shape library is already present.

### 19. Idempotency keys (Stripe)
Retries of the same action never create duplicates.
- **Fits:** payments and anything that creates a record (orders, invoices, sales, sign-ups).
- **Build the client part:**
  - Make a UUID (`crypto.randomUUID()`) when the user starts the action, and keep it in a ref or state.
  - Send it as the `Idempotency-Key` header on every retry of that action. Reset it only after success.
  - With Stripe SDKs, pass the `idempotencyKey` option.
  - Disable the button (and set `aria-busy` on web) while the request runs.
- **Server side:** if the API is in this repo, store each key with its response and return the stored response on repeats. This needs a table or cache, so if you can't add one, say so.

### 20. Safe triangle (Amazon)
Hover menus with submenus don't switch while the cursor moves diagonally toward the open submenu.
- **Fits:** web hover menus with submenus. Skip for touch-only apps.
- **Already done if:** the app uses Radix/shadcn DropdownMenu or Menubar submenus, which have this built in.
- **Build:** Floating UI `useHover` with `handleClose: safePolygon()`, or the menu library's own version.

## 4. Report

When finished, list all 20 in order. Mark each as one of:
- **Built:** what you changed, which files, and exact steps to see it working (screen, action, what to look for).
- **Already done:** where it is (file path).
- **Skipped:** why. Either it doesn't fit (name the reason), or it needs backend work (name exactly what the backend needs).

Then add:
- Final check results compared with the baseline.
- Any new dependencies, and why each was needed.