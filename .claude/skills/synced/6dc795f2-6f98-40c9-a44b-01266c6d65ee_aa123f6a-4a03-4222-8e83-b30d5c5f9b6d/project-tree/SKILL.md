---
name: project-tree
description: Builds and maintains tree.md, a navigable map of a project where every folder and file is a node with a one-line purpose, so the agent finds the file to edit by following nodes instead of scanning the whole folder. Use whenever the user says "project tree", "map the project", "index the folders", "tree branch", or asks to fix, edit, add or find something in a project and you would otherwise have to run find, ls or grep across it. Also use when starting work in an unfamiliar or large project, and after creating, moving, renaming or deleting files. If tree.md already exists in the project root, read it FIRST and follow its nodes instead of searching the project.
---

# Project tree

Searching a project file by file wastes time and fills the context with irrelevant code. `tree.md` is a map: every folder and file is a node with a short description of what it is *for*. Reading one small file tells you where to go, so you open only the files you actually need.

A bundled script (`scripts/tree.py`, next to this SKILL.md) does the scanning, because a script is exact and costs almost nothing, while listing folders by hand is slow and misses things. Your job is the part a script can't do: writing good one-line descriptions.

## Using an existing tree.md (the everyday case)

1. Read `tree.md` in the project root. It is deliberately short.
2. Run `python <skill-folder>/scripts/tree.py . --check`. It takes a moment and tells you if files were added or removed since the map was written. If it reports drift, refresh the map first (see below), otherwise you may navigate to files that no longer exist or miss new ones.
3. Pick the nodes whose descriptions match the task. To search by topic use `grep -i <word> tree.md`, which is far cheaper than grepping the code.
4. Open only those files. If you need context, open the node's parent folder entries in the tree, not the whole directory.
5. If nothing matches, `ls` the single most likely folder, never the whole project. Then add the node you found (refresh).
6. When your work creates, renames, moves or deletes files, refresh the tree before you finish so the next agent inherits an accurate map.

## Building or refreshing the tree

1. From the project root run: `python <skill-folder>/scripts/tree.py .`
   The script keeps existing descriptions, adds new nodes as `TODO`, drops nodes whose files are gone, and carries a description over when a file was simply moved or renamed. It skips noise (`.git`, `node_modules`, build output, lock files, `.env` secrets) and anything in `.gitignore`.
2. It prints the nodes that still say `TODO`. For each one, read only the first ~30 lines of the file (or the file names inside the folder), never the whole file, and work out what it is for.
3. Write all the descriptions in **one** command so you do not make dozens of edits:
   `python <skill-folder>/scripts/tree.py . --set "src/auth/login.ts=Login form validation and session start" --set "src/auth/=Everything about signing in and out"`
   (For folders the trailing slash is optional.)
4. Run it once more without `--set` to confirm it reports 0 nodes needing a description.

Useful options: `--depth N` (default 4 levels expanded; deeper folders show as `{+N inside}`), `--max-files N` (folders with more files than this collapse to one summary line such as `(42 files: .png×40, .svg×2)`), `--ignore "pattern"` to skip more things.

## Writing good descriptions

Describe the purpose, in at most about 12 words, so a reader can decide "is this the file I need?" without opening it.

- Good: `Login form, validation and error messages` · `Prisma schema: users, schools, classes`
- Weak: `login file` · `utils` · `main component` (restates the name and helps nobody)

For a folder, say what kind of thing lives there and when you would go in. If a folder's contents are very large or varied, say so, and consider giving it its own `tree.md` by running the script with that folder as the root.

## Several projects in one folder

If the working directory holds more than one project (look for `package.json`, `composer.json`, `pyproject.toml`, `pubspec.yaml`, `build.gradle`, `index.php` and similar in subfolders):

1. Run the script inside each project folder to give each its own `tree.md`.
2. Run it in the top folder with `--depth 1`. That tree lists the projects, and you describe each one in a line (what it is, its stack). Agents read the top map to choose the project, then that project's map to choose the file.

## Rules of thumb

- Trust the script for structure and yourself for meaning. Never hand-type the tree layout, since the script's output is what lets later runs preserve descriptions.
- Do not put secrets or file contents in descriptions.
- If a description turns out wrong after you read the file, fix it with `--set`. A wrong map is worse than none, because the next agent will trust it.
