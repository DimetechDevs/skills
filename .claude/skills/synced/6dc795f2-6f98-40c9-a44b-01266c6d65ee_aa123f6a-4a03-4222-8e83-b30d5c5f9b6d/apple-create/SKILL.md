---
name: "apple-create"
description: "Design and code UI the Apple way, following the Human Interface Guidelines. For mobile app screens, mockups, and SwiftUI, React, React Native or Compose builds that should feel native to iOS."
---

# apple-create

Use this skill when the user wants a screen, flow, mockup or component to feel like it was made by an Apple designer, or wants code that follows Apple's Human Interface Guidelines (HIG). It covers both the design decisions and how to turn them into code.

The goal is to borrow Apple's principles and patterns, not to copy Apple's artwork, icons or app layouts. Never reproduce a specific Apple app screen. Build original content in Apple's idiom.

## Step 1: Ground yourself in the real guidelines

The HIG pages at developer.apple.com/design/human-interface-guidelines are rendered with JavaScript, so a normal fetch returns only metadata. Fetch the Markdown version instead by adding `.md` to the topic URL, for example:

- https://developer.apple.com/design/human-interface-guidelines/tab-bars.md
- .../typography.md, .../color.md, .../materials.md, .../sheets.md, .../layout.md, .../playing-audio.md

Fetch only the topics the task needs, and say what you read. If a fetch fails, say so and fall back to the rules below, marking them as from memory so the user can verify.

## Step 2: Core principles (apply to every decision)

1. **Content first.** Controls and navigation float above the content and stay out of its way. The content layer is flat and quiet.
2. **One accent colour.** Use a single accent for interactive and selected things only. Do not use it for decoration, and do not give one colour two meanings.
3. **Hierarchy through type, not boxes.** Size, weight and secondary-label colour show importance. Avoid extra borders, cards inside cards and heavy shadows.
4. **Restraint.** Fewer elements, generous spacing, one primary action per screen. Remove anything that does not earn its place.
5. **Familiar patterns.** Use the standard component for the job (tab bar, navigation bar, sheet, grouped list, segmented control). Do not invent new navigation.

## Step 3: Design tokens

Use semantic roles, never ad hoc values. Dark appearance values (design with both appearances in mind and supply a light variant for every colour):

| Role | Dark value | Use |
|---|---|---|
| Background | #000000 | Overall screen |
| Secondary background | #1C1C1E | Grouped cards and list containers |
| Tertiary background | #2C2C2E | Items inside a secondary group, sheets' inner lists |
| Label | #FFFFFF | Primary text |
| Secondary label | #A1A1A8 (about 6:1 on black) | Subtitles, captions |
| Separator | #38383A, 0.5px | Hairlines, inset from the leading edge |
| Fill | rgba(118,118,128,0.24) | Search fields, segmented tracks, tags |
| Accent (system orange) | #FF9230 | Primary actions, links, selection, active tab |
| On-accent label | #000000 | Text on an accent fill (white fails contrast on orange) |

Also available as system colours: red #FF4245, green #30D158, mint #00DAC3, indigo #6D7CFF (use #A7AAFF for text), blue #0091FF. Apple says not to hard-code system colours in a native app: in SwiftUI use `Color.accentColor`, `.primary`, `.secondary`, `Color(.systemBackground)` and the grouped backgrounds so they adapt. Hard-coded hex values are fine in HTML mockups.

Background hierarchy: primary for the screen, secondary for grouping within it, tertiary for grouping within secondary. In grouped lists use the grouped variants.

Do not rely on colour alone. Pair every colour meaning with a label, glyph or shape.

## Step 4: Typography (iOS text styles at the default size)

| Style | Size / leading | Weight |
|---|---|---|
| Large Title | 34 / 41 | Regular (bold in system apps) |
| Title 1 | 28 / 34 | Regular |
| Title 2 | 22 / 28 | Regular |
| Title 3 | 20 / 25 | Regular (semibold for section headings) |
| Headline | 17 / 22 | Semibold |
| Body | 17 / 22 | Regular |
| Callout | 16 / 21 | Regular |
| Subhead | 15 / 20 | Regular |
| Footnote | 13 / 18 | Regular |
| Caption 1 / 2 | 12 / 16, 11 / 13 | Regular |

Rules: default size 17, never below 11. Use few weights and styles. Use tabular numbers (`font-variant-numeric: tabular-nums`) for timers, prices and counters. Use `text-wrap: balance` on headings and `pretty` on short paragraphs. Support Dynamic Type in native code (text styles, not fixed sizes) and let text wrap rather than truncate.

Font stack for web: `-apple-system, BlinkMacSystemFont, 'SF Pro Text', system-ui, 'Segoe UI', Roboto, sans-serif`. This shows San Francisco on Apple devices. Do not bundle or link SF files; they are licensed. If the user wants a brand serif for large titles, keep it for editorial moments only and use the system font for all controls.

## Step 5: Layout

- Side margins 16 to 20pt. Respect safe areas; backgrounds may extend under them, content may not.
- Minimum tap target 44x44pt, even when the visible glyph is smaller. Expand with padding.
- Spacing on a 4/8 rhythm. Group related things; separate groups with generous space instead of lines.
- Do not draw a fake status bar or keyboard. Leave room for the real ones.
- Leave bottom padding so content can scroll under the floating tab bar (about 160 to 190pt when a mini-player accessory is also present).

## Step 6: Components

**Tab bar** (top-level navigation only, never actions)
- Floats at the bottom as a translucent capsule. Icon above a one-word label. Four or five tabs at most; avoid overflow and never hide or disable a tab.
- Selected tab: accent tint plus a subtle highlight pill. Prefer filled symbols where the icon set has them.
- Keep it visible on top-level screens. A persistent accessory (such as a mini-player) sits just above it.

**Navigation bar**
- Large title on top-level screens, standard title on pushed screens. Back is a chevron button. Trailing items are glass circular buttons or plain accent text (Edit, Done).

**Sheets**
- Modal sheet: grabber at the top, Cancel on the leading edge, Done on the trailing edge, title centred. Never show Cancel, Done and Back together. Support swipe to dismiss. Offer a medium detent when partial content is enough.
- Use a non-modal sheet when people need to keep interacting with the screen behind (for example a formatting or voice panel).
- Show one sheet at a time.

**Lists and settings-style rows**
- Inset grouped container with large corner radius (about 22pt), hairline separators inset from the leading edge, 44pt minimum row height. Leading icon tile (about 40pt, 10pt radius), title in Body, subtitle in Footnote secondary, trailing chevron or checkmark.
- Selection in a list is an accent checkmark on the trailing edge.
- Edit mode shows a red minus on the leading edge. Prefer undo toasts over confirm dialogs for reversible deletes.

**Controls**
- Prominent button: accent fill, capsule shape, on-accent label, at most one per screen area.
- Secondary actions: fill-tinted capsule with accent text, or plain accent text.
- Segmented control: fill track, selected segment a lighter raised thumb, white label.
- Search field: capsule with the fill colour, leading search glyph, secondary-label placeholder.
- Filter chips: selected is monochrome (white fill, black label) so the accent stays reserved for actions.

## Step 7: Materials (Liquid Glass and standard materials)

- Glass is for the functional layer only: tab bars, toolbars, floating buttons, accessories, toasts. Never put glass in the content layer, and use it sparingly on custom controls.
- Colour glass only for the single primary action. Do not tint several controls.
- Web approximation, as a shared class:

```css
.glass {
  background: rgba(44,44,48,.58);
  -webkit-backdrop-filter: blur(28px) saturate(1.8);
  backdrop-filter: blur(28px) saturate(1.8);
  border: .5px solid rgba(255,255,255,.22);
  box-shadow: 0 10px 30px rgba(0,0,0,.45), inset 0 .5px 0 rgba(255,255,255,.22);
}
```

- Use thicker (more opaque) material behind text-heavy panels. Always check contrast over the busiest content that can scroll underneath.
- Native: SwiftUI `.glassEffect()`, `Material` (`.ultraThinMaterial` to `.thickMaterial`), and system components that pick up the look automatically. Prefer the system component over a custom glass view.

## Step 8: Audio apps (when the task involves playback)

- Use a playback audio category so audio continues in the background. Respect volume, silent mode behaviour and headphone disconnect (pause immediately).
- Keep standard transport controls consistent. Custom skip intervals (15 and 30 seconds) are fine; do not redefine what play, pause or next mean.
- Offer route selection (AirPlay) and use the system volume view.
- Respond to remote controls (Control Center, headphones, lock screen) only when your app is the active audio context. Resume after a resumable interruption such as a phone call.

## Step 9: Accessibility (non-negotiable)

- Text contrast at least 4.5:1 (3:1 for large text). Check secondary labels on every background, including over glass.
- Real controls with labels: icon-only buttons need an accessible name; sliders need a value description.
- Support light, dark and increased-contrast variants for every custom colour.
- Respect Reduce Motion and Reduce Transparency: provide an opaque fallback for glass.
- Never convey state by colour alone.

## Step 10: Turning the design into code

**Web / HTML mockups**
- Define the tokens above as CSS custom properties, both appearances, with `@media (prefers-color-scheme: dark)`.
- Use real `<button>`, `<a>`, `<input>` elements, never clickable divs. Use `<dialog>` or a role="dialog" section for sheets.
- Use `corner-shape: squircle` where supported with a normal `border-radius` fallback. Use `env(safe-area-inset-*)` padding and `viewport-fit=cover`.

**SwiftUI**
- Map: tab bar to `TabView`, navigation to `NavigationStack` with `.navigationTitle` and `.navigationBarTitleDisplayMode(.large)`, sheets to `.sheet` with `.presentationDetents([.medium, .large])` and `.presentationDragIndicator(.visible)`, grouped lists to `List` with `.listStyle(.insetGrouped)`, segmented to `Picker` with `.pickerStyle(.segmented)`, prominent button to `.buttonStyle(.borderedProminent)`.
- Use text styles (`.font(.headline)`) and semantic colours so Dynamic Type and appearance adapt for free. Use SF Symbols with `Label`.

**React Native / Expo**
- Use `react-native-safe-area-context`, `@react-navigation/bottom-tabs` and native stack headers with large titles on iOS, `@gorhom/bottom-sheet` for sheets, `hitSlop` for tap targets, and `PlatformColor` for system colours where possible.

**Android (Compose) when the app must feel iOS-like**
- Be explicit that this is a deliberate stylistic choice. Keep Material back behaviour (predictive back) and system bars handling, and apply the Apple-style type, colour and spacing tokens on top.

## Step 11: Workflow

1. Read the relevant HIG pages (Step 1) and state which components the screen uses.
2. Choose tokens (Step 3 and 4) and write them down once.
3. Compose the screen from standard components (Step 6), with glass only on the functional layer.
4. Check the list below.
5. Explain the result: say what each part is and why it follows the guideline, before or alongside the code. Do not hand over files without explaining them.

## Final checklist

- One accent colour, used only for interactive or selected things
- Type uses the text-style scale, nothing under 11, numbers are tabular
- Every tap target is at least 44x44
- Tab bar has at most five tabs, one-word labels, always visible
- Sheets have a grabber, Cancel and Done in the right places, swipe to dismiss
- Glass appears only on the functional layer, never in the content
- Contrast passes in every state, nothing relies on colour alone
- Light, dark and reduced-transparency cases are handled
- Content is original; no Apple artwork or app screens were reproduced