---
name: flutter-best-practices
description: Write, review, refactor, and debug Flutter/Dart code following
  composition, state-management, performance, and architecture guidelines.
  Use whenever the user asks for Flutter widgets, screens, state, navigation,
  async data, or Dart code review.
---

# Flutter Best Practices

## When active
Apply to every Flutter/Dart response: new code, refactors, reviews, and
debugging. If a request conflicts with these rules, follow the rules and
note the deviation in one line.

## 1. Widget composition

- **Extract, don't nest.** Any build method over ~50 lines, or any subtree
  reused/parameterized, becomes its own `StatelessWidget`/`StatefulWidget`.
  Never use a `Widget _buildFoo()` helper method — use a real widget class.
- **`const` everywhere it compiles.** Mark constructors `const`; mark
  widgets `const` at call sites. This is the single highest-ROI performance
  rule.
- **Composition over inheritance.** No custom `Widget` subclasses that
  reimplement `build` logic; wrap and compose.
- **No business logic in `build`.** `build` must be pure: no I/O, no
  allocations of heavy objects, no `DateTime.now()`-dependent rendering
  without a state trigger.
- **One widget = one job.** A screen widget wires state to layout; a layout
  widget lays out; a leaf widget renders. Don't merge them.

## 2. State management — pick by scope, not by preference

| Scope of state | Use |
|---|---|
| Ephemeral, single widget (animation, text field, toggle) | `StatefulWidget` or `ValueNotifier` + `ValueListenableBuilder` |
| Shared across a subtree, simple | `InheritedNotifier` / `Provider` |
| App-wide, async, testable | Riverpod (default) or Bloc |
| Persisted / remote | Repository class behind the state layer |

Rules:
- **Lift state only as high as the lowest common ancestor.** No global
  singletons "just in case."
- **Do not mix solutions in one feature.** If the project uses Riverpod,
  use Riverpod for all shared state.
- **State objects are immutable.** Use `copyWith` and `==`/`hashCode`
  (or `freezed`).
- **Separate UI from logic.** Widgets read state and dispatch intents;
  they never contain `http`/`SharedPreferences`/`compute` calls.

## 3. Performance

- Long or unbounded lists → **`ListView.builder` / `SliverList.builder`**.
  Never `ListView(children: [...])` with >~20 items.
- Provide `itemExtent`, `prototypeItem`, or `itemExtentBuilder` when item
  height is known.
- **Scope rebuilds**: wrap only the changing leaf in
  `ListenableBuilder`/`AnimatedBuilder`/`Consumer`. Don't rebuild a whole
  screen for one counter.
- **Keys**: `ValueKey(id)` for reorderable/insertable lists; `GlobalKey`
  only when you need to reach into another widget's state (rare).
- **Animations**: prefer `AnimatedOpacity`/`FadeTransition` over rebuilding
  with `Opacity`; use `RepaintBoundary` only around *verified* expensive
  repaints.
- **No `setState` after `await`** without a `mounted` check.
- Cancel `StreamSubscription`s and `AnimationController`s in `dispose`.

## 4. Architecture

- **Feature-first folders**: `lib/features/<feature>/{data,domain,presentation}`.
  Not `lib/models`, `lib/screens`, `lib/widgets` at top level.
- **Repository pattern**: UI → state layer → repository → data source.
  Repositories are injectable (constructor param or provider).
- **Immutable models** with `fromJson`/`toJson`; no mutable public fields.
- **Explicit error modeling**: return `Result<T>`/sealed `Failure` classes
  from repositories; do not let exceptions leak to widgets.
- **Dependency injection via constructor**, not service locators, unless
  the project already standardizes on one.

## 5. UI quality floor

- Colors, text styles, spacing from `Theme.of(context)` — no hardcoded
  `Color(0xFF...)` or `fontSize: 17`.
- Layouts must survive text scaling (2.0×) and narrow widths; avoid fixed
  heights around text.
- Every tappable widget gets a `Semantics` label or an accessible child.
- Every async surface renders **loading, error, empty, and data** states.

## 6. Anti-patterns → replacements

| ❌ Never | ✅ Instead |
|---|---|
| `Widget _buildItem()` | `class ItemTile extends StatelessWidget` |
| `ListView(children: items.map(...))` | `ListView.builder` |
| `setState(() {})` to force a rebuild | `ValueNotifier` / proper state |
| Business logic in `build` | State layer |
| `Color(0xFF1E88E5)` | `Theme.of(context).colorScheme.primary` |
| `await` then `setState` without `mounted` | `if (!mounted) return;` |
| Mutable model classes | `final` fields + `copyWith` |
| `Provider.of(ctx, listen: true)` at screen root | Scoped `Consumer` |

## 7. Mandatory self-check before answering

Before returning any Flutter code, verify and silently fix:
1. Every constructor that can be `const` is `const`.
2. Every list over ~20 items uses `.builder`.
3. Every `await` in a `State` is followed by a `mounted` guard where state
   is touched.
4. No hardcoded colors/text styles.
5. Async screens handle loading + error + empty.
6. No `Widget _buildX()` helper methods.
7. State ownership matches the table in §2.

If any check fails, fix it before responding. Do not narrate the checklist
unless the user asked for a review.
