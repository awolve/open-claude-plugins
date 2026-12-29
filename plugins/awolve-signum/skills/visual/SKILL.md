---
name: awolve-signum:visual
description: Write a Visual for Signum — a static HTML page (a screen mockup, wireframe, flow, diagram or one-page overview) that reviewers comment on with boxes and arrows — in a feature or in the project with no feature, link Visuals into a clickable flow, link a Visual to a prototype screen, items or epics, and work through the comments. Use when the user asks for a Visual, mockup, wireframe, screen sketch, flow or diagram to review in Signum, wants to link screens into a flow, or wants to handle comments left on one. (Visuals were called mockups before.)
---

# Visuals in Signum

A Visual is a static HTML page that people review in Signum: a screen mockup, a wireframe, a flow, a diagram, a one-page overview. It has versions, an owner, a status and comments. Reviewers draw a box or an arrow on the page and comment on that spot. Links in a Visual can be clicked, so a reviewer can walk a flow screen by screen, or jump into a prototype at a given screen.

A Visual belongs to **one feature**, or to **no feature** (then only to its project, for an idea, an item or an epic that has no feature yet). Visuals were called mockups before; an old `mockups/` folder is the same thing, and the sync moves it to `visuals/`.

Two example pages that link to each other: `example/login.html` and `example/dashboard.html` beside this file.

## Where it lives

- In a feature: `<feature folder>/visuals/<name>.html`.
- With no feature: `<specs folder>/visuals/<name>.html`, beside the feature folders.
- Names: lower case letters, digits, `.`, `_`, `-`. No subfolders. A name is unique in its home (the feature, or the project's Visuals with no feature).
- Register it once:

  ```bash
  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual create <project-id> <feature-name> <name>   # in a feature
  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual create <project-id> <name>                  # no feature
  ```

  If the file already exists, its HTML becomes version 1. If not, an empty page is created for you to fill. A new Visual is **Draft** and **owned by you**. (`create-doc <project-id> <feature-name> visuals/<name>.html` does the same in a feature.)
- The sync header sits at the top inside an HTML comment (`<!-- --- spec_doc_id: … --- -->`). Leave it alone; the plugin keeps it out of what is pushed.
- After that, every Write or Edit on the file pushes a new version, as for markdown specs.

## Title and description

Every Visual gets both. They are what people see in Signum's lists and above the page; the file name is only its key. Write them in the `<head>` before the first push:

```html
<title>How the agent answers a question</title>
<meta name="description" content="The steps from a customer's question to the answer. Look at where access is checked.">
```

- **Title:** plain words that say what the page shows, not the file name with capitals.
- **Description:** one or two sentences on what it shows and what reviewers should look at.
- New versions update both until someone edits them in Signum; after that the edited text stays. To change them without a new version, or on a Done or Archived Visual: `visual describe <path> "<description>" --title "<title>"`.
- The empty page `visual create` makes has a title from the file name and no description. Replace the title and add the description.

## Shape of the page

Signum shows the page with JavaScript off, in an isolated frame. Build only what static HTML and CSS can show.

- One self-contained file. All CSS in one `<style>` block in `<head>`.
- No `<script>`, no `on*` attributes, no `javascript:` links. They never run, so anything built with them will not show.
- No forms that need to submit. Draw fields and buttons; they will not do anything.
- Images and fonts only as `data:` or `https:` URLs. Nothing relative except links to other Visuals. Web images or fonts may be blocked for some viewers; the page must still read without them.
- At most 2 MB.

## Size

- Set the width you design for: `<meta name="signum:design-width" content="1280">`. Default is 1280. Use the real target, e.g. `390` for a phone screen.
- Lay the page out for exactly that width (`body { width: 1280px; margin: 0; }` or a fixed-width wrapper). Signum scales it down on smaller screens, so every viewer sees the same layout and marks land on the same spot.
- The page can be as tall as it needs. Do not give the page its own scrolling area (`height: 100vh; overflow: auto`): comment marks would drift.

## Show it in a spec document

A Visual can be shown inside the feature's `requirements.md`, `design.md` or `plan.md`. Write it as an image, on a line of its own:

```markdown
![How a request reaches the store](visuals/request-flow.html)
```

- The Visual must be in the **same feature** as the document. The path is always `visuals/<name>.html`. Anywhere else (an item, a comment, another feature) Signum shows only its name.
- The text in the brackets is the caption under the picture. Say what it shows.
- Signum always shows the latest version. A click opens the Visual itself, where people comment on it.
- Register the Visual before you push the document that shows it. Until then the document says it is not a Visual in this feature.
- **Draw it for the column.** The text column is about 440 to 760 px wide and the Visual is scaled down to it. For a diagram use `<meta name="signum:design-width" content="760">`, at most three boxes side by side, and text of at least 16 px. A full screen mockup at 1280 px works too, but its small text can only be read after a click.
- Give the page its own background colour. The document around it can be light or dark.
- The document must still make sense without the picture: other Markdown viewers show only the caption.

## Links

Use `<a>` for every clickable thing, styled as a button where a button is meant. A `<button>` cannot navigate. `#fragment` and `?query` on a link to a Visual are ignored; the target opens at its top.

**Between Visuals** — the rule depends on where the Visual lives:

- **In a feature:** link to another Visual of the same feature by its bare filename, `<a href="dashboard.html">` (`./dashboard.html` also works). Nothing outside the feature opens.
- **With no feature:** a bare filename opens another Visual with no feature; `<a href="<feature-folder>/<name>.html">` (e.g. `062-checkout/cart.html`) opens a Visual in that feature, named by its folder as you see it on disk.
- Anything else (an external URL, `..`, deeper folders) shows as a broken link and does nothing. A link to a screen not drawn yet is fine: it shows as broken until that Visual exists, which is how gaps in a flow show up.

**To a prototype screen** — from any Visual:

- `<a href="prototype:<name>#<screen>">` opens the prototype `<name>` of the same project at that screen, on its latest version, with a way back to the Visual. `prototype:<name>` alone opens where the prototype starts.
- `<screen>` is the id the prototype passes to `Signum.screen` (the `prototype` skill). Read it from the prototype's code, or from `prototype comments` output. A screen that is not there opens the prototype where it is, and says the screen was not found.

## Wireframe or mockup

- **Wireframe:** greys, plain boxes, system font, `[PLACEHOLDER]` text. Use this when layout and flow are the question.
- **Mockup:** the product's real look, using its brand or design system when one is known (at Awolve: the client's brand, or the Awolve brand for internal tools). Use this when the look is the question.
- Never present invented data as real. Use clearly fake names and numbers, or placeholders.

## Status, owner, feature and links

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual status <path> in_review      # draft | in_review | done | archived — the owner only
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual describe <path> "<description>" --title "<title>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual move <path> <feature>         # or --no-feature; the local file moves too
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual link <path> '#12'             # an item; E3 for an epic; `visual unlink` removes
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual list <project-id>
```

- **Done** and **Archived** lock a Visual: no new versions, comments, reviews or suggestions until its owner sets it back to In review. A push to a locked Visual stops and says so.
- Moving never rewrites links; a link that no longer reaches a Visual shows as broken.
- A link to an item or epic is one link, the same whether made here or on the item's page.

## Review loop

1. Read the comments:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" comments <path-to-the-visual>
   ```

   A reviewer may have put an image on a comment (a reference, a sketch): it is listed as `image: <filename>  [attachment: <id>]`. Save it with `specs-cli.py download-attachment <id> <out-path>` and read the file.

   An area comment prints as `#3 box (596,118)–(684,170) on v1: Logo is too small`. Coordinates are design pixels from the top-left of the page at the design width. An arrow prints `arrow (x1,y1)→(x2,y2)` and points at its end point. `on v1` is the version the comment was made on; the page may have moved since.
2. Find the element at that spot in the HTML, change it, and save. The hook pushes a new version.
3. Answer on the Visual with a comment that names the number, e.g. `#3: logo is now 48 px high`:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" comment <path-to-the-visual> "#3: logo is now 48 px high"
   ```

4. Do not resolve another person's comment unless asked. They check the new version and resolve it.
