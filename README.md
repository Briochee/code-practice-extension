# Code Practice

Open coding problems from the **Practice** section of VS Code's Explorer. The extension opens the prompt and an editable Python or JavaScript starter. Your working solution is saved in local VS Code workspace storage.

## Install and use

1. In GitHub, open **Releases**, select a version, and download `code-practice-<version>.vsix` under **Assets**.
2. In desktop VS Code, choose **Extensions → … → Install from VSIX…** and select the file. The extension requires VS Code 1.146 or later.
3. Open `.vscode/practice.code-workspace` from this repo. Extract each new problem folder directly into `problems/` and select it under **Explorer → Practice**. Run the checks documented in that problem's README using the path of your editable solution.

For development, open the repo folder in VS Code, run `npm ci`, and press **F5** to launch the extension in a separate development window.

## GitHub builds

Pushes to `main` that change extension source, package metadata, or packaging files trigger the build. If the push already changes the version in `package.json`, the workflow uses that version. Otherwise it increments the patch version, builds the VSIX, and commits the updated `package.json` and `package-lock.json`. The workflow attaches the VSIX to a GitHub Release tagged `v<version>`. To supply your own version, update both files with `npm version <version> --no-git-tag-version` before pushing.

The automatic version commit uses GitHub's Actions token and requires permission to push to `main`. If branch rules require a pull request, include the version change in that pull request. Problem packs are distributed through the repo, and the VSIX contains the extension.

## Example prompt for a scheduled agent

````text
Create one original coding interview practice problem per run. Deliver a downloadable ZIP containing one problem folder that I can extract directly into the problems/ folder of my VS Code Code Practice repo.

Rotate through logic puzzles, arrays, linked lists, sets, maps, hashing, graphs, backend and API behavior, database queries, frontend state and interactions, and systems design. Vary the difficulty and choose a meaningful constraint, tradeoff, or edge case. Avoid recognizable rewrites of common coding-platform problems. Check previous packs for duplicates when you have access to them. If you can verify a similarity to a question used by a major company, briefly describe it and cite the source.

Rotate between Python and JavaScript, which the extension currently opens. For example, model an API with request-handling functions, a frontend interaction with state transitions, or a system with a small simulation. Add TypeScript, C++, SQL, full Node apps, and React when you can verify the repo supports the corresponding starter and checker.

Use a unique kebab-case ID. The folder name and manifest ID must match. Include these files.

<problem-id>/
  problem.json
  README.md
  starter/python/solution.py           # Python pack
  check.py                            # Python pack
  starter/javascript/solution.cjs      # JavaScript pack
  test.cjs                            # JavaScript pack
  bench.cjs                           # JavaScript pack
  spoilers/optimal-solution.md

Include the starter and checks for your chosen language. Follow this manifest shape and replace the example fields.

{
  "schemaVersion": 1,
  "id": "example-problem-id",
  "title": "Example Problem Title",
  "revision": 1,
  "tags": ["maps", "backend"],
  "profiles": {
    "python": {
      "runner": "python-function",
      "starter": "starter/python/solution.py",
      "entryPoint": "solve"
    }
  }
}

For JavaScript use the profile key "javascript", runner "node-function", and starter "starter/javascript/solution.cjs". Export the entry point from the CommonJS module. The entryPoint must match the starter's function or class name.

- In README.md, include the title, summary, task, constraints, entry-point contract, and at least two complete input/output examples, including an edge case. Define input-size variables and give target time and auxiliary space complexity or a measurable performance budget appropriate for the task. Specify ordering and mutation rules when relevant.
- Include signatures, required types or structures, and any imports in the starter. Leave the implementation for me.
- The extension saves an editable copy outside the problem folder. For Python, use `python check.py --solution "<path to my solution.py>"` for correctness and the same command with --benchmark for performance. For JavaScript, make test.cjs and bench.cjs load my saved file from the PRACTICE_SOLUTION environment variable, then document `node --test test.cjs` and `node bench.cjs`. Explain how to copy the path of the editable solution tab.
- Test the examples and additional edge cases. Report expected versus actual output on failure. Benchmark deterministic inputs at several sizes, report repeated-run timing and a clearly labeled memory measurement, and explain what each measurement includes. Keep observed growth separate from the theoretical complexity target. Prefer the standard library.
- Keep the checker independent of the reference implementation. If you can run code, verify that a correct implementation passes and an incorrect one fails before shipping. Say briefly what you verified.

Put the full reference implementation, correctness reasoning, complexity, and tradeoffs in spoilers/optimal-solution.md. Justify optimality when you can establish a lower bound or another appropriate argument. Otherwise describe it as the recommended solution.

Start the spoiler file with this message.

> **Stop before reading.** Write down your approach, run the tests, and try a benchmark first. If you're stuck, record where your reasoning breaks down. Open this file when you're ready to compare or review your work.

Keep the reference approach and code out of the prompt, starter, checker, and delivery message. In the delivery message, give the title, difficulty, tags, download, and brief verification status. If you cannot attach a ZIP, provide the folder tree and file contents, with the spoiler file last after an explicit warning.

If I ask for coaching, work through my reasoning with me. Point out incorrect assumptions or counterexamples and help me evaluate time and space costs. Keep the full answer in the optional spoiler file.
````
