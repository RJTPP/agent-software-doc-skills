# Rendering and assets

## Gather a useful scene

Prefer an existing, current project asset when it tells the right story. Otherwise capture the working product with believable sample content in an isolated instance. Avoid the user's active installation, accounts and data. Inspect filenames, tabs, notifications, personal details and example addresses before sharing. Never present a generated concept as a screenshot of working software.

Think in pairs. If the hero shows the finished document, use the next image to explain how it was made. If both show the same gallery, keep the stronger one. Preserve enough surrounding UI to explain what readers are looking at.

When the app can't run, use a verified example, existing artwork or a text-first opening. If the user asks for a speculative visual, label it in the proposal and keep it out of the final README until resolved.

Save new images where the project already keeps them. If there is no such place, use `docs/images/` with short lowercase names. Reuse an existing file in place and avoid making a second copy. Remove unused drafts that you made during this task. Leave every other image alone, even if the README doesn't use it.

When you draw an SVG or diagram, render it and look before you finish. `rsvg-convert` or ImageMagick can turn it into a PNG without a browser. Check that text stays inside its box, arrow labels fit in the gap without reaching a box or line, labels don't touch and every word has a contrast of at least 4.5:1. Look again after every change to the layout. Fonts vary between machines, so leave spare room around text. If you can't render it, say so in the reply.

## Pair an app icon with the title

For a short project name, try an 88 px icon to the left of a 32 px title. Centre the pair and align their vertical centres. Check the visible artwork because desktop icons often include transparent margins. If the name wraps on a phone, try stacking the pair.

Keep the tagline and plain description together. When platform details or quick links follow, try a thin divider after the description. A centred 1 px line at 90% of the content width gives the two groups a little separation. Skip it if spacing alone works.

Prefer a live heading. GitHub adds a line under an H1. If the design calls for just one line below the description, a centred paragraph with a title image avoids that underline but loses the heading in the document outline. Use the project name as alt text, give the decorative icon and divider empty alt text, and keep the description and links as text. Test light and dark variants with `<picture>` and check the fallback. A translucent SVG strip with `width="90%"` and `height="1"` can stand in for a heavier Markdown rule.

For a rounded square, try an Apple-style squircle with a corner radius of 22.4% of the visible width and 60% corner smoothing in Figma. Export the curve as an SVG path. Preserve distinctive silhouettes and reuse existing artwork where possible. If the README needs different bounds or curves, save a separate asset in the documentation images folder and leave the app icon alone.

## Preview the actual Markdown

1. Resolve relative paths as if the draft were in its target directory. For a preview-only request, use a temporary mirror or map the assets without writing to the checkout. Keep preview-only controls, machine paths and embedded preview data out of the Markdown.
2. Render the draft locally, using one of the options below. Inspect the rendered output at a desktop reading width and on a narrow phone. For a remote project page, distinguish a local approximation from a preview on the host.
3. Read the opening at normal scale. Can you identify the product, see a meaningful result and find the first action? Look for tiny labels, long lines, badges that wrap, clipped code, missing images and wide tables. Fix the specific problem and render again.
4. Check light and dark backgrounds. For motion, provide a static fallback that works on its own. Include short alt text describing what the image demonstrates. Use empty alt text for an icon that just repeats the adjacent name.

An editor's Markdown preview is often enough. With Pandoc installed, this command builds a preview outside the checkout.

```sh
pandoc -f gfm -t html -s --embed-resources --resource-path=<readme-folder> \
  --metadata pagetitle=Preview -o <temporary-folder>/preview.html <draft>
```

Pandoc only writes HTML. Say you checked a page at desktop or phone width only if you saw the whole page at that width, in a browser or a screenshot. If you looked only at the image files, say that instead.

The command embeds ordinary images but leaves `srcset` paths alone, so check dark and motion variants from a temporary mirror. It also requests every remote image, including badges. Leave out `--embed-resources` if that matters. Styling differs from GitHub, so mention that when you share the preview. Some previewers, including `grip`, send the text to GitHub's API. Ask before using one, even for a public project, because the draft isn't public yet.

Use simple Markdown where it works. On GitHub, a theme-specific image can use the following pattern when both assets exist.

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/workspace-dark.png">
  <img src="./docs/images/workspace-light.png" alt="Two project folders restored side by side">
</picture>
```

Animation can follow the reader's motion setting. The still image is the fallback.

```html
<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="./docs/images/restore.webp">
  <img src="./docs/images/restored.png" alt="Two project folders restored side by side">
</picture>
```

Keep both versions at the same scale and crop. If one screenshot already works in both themes, use it once. Prefer relative links with exact filename case. Check how the host resolves headings and duplicate anchors. Avoid depending on custom styles or scripts for the README itself.

## Optional repository presentation

When the user wants a social preview, design it for a link shared in a chat. Try a recognisable mark and a few large words, or a close view of the result with a short title. A full dashboard often turns into unreadable blocks at thumbnail size. Keep important details inside the supplied safe area and inspect both the original and a small thumbnail.

For GitHub, aim for a 1280 × 640 PNG or JPEG below 1 MB. Verify the exported dimensions and byte size. Check [GitHub's social preview guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview) if the requirements matter to delivery. Saving the image in the repository alone does not configure the social preview.

For a new README or a changed opening, compare the repository description with it. Suggest one sentence if the current one is missing, outdated or inconsistent. If you can't see it, say so and still offer one. Suggest a few accurate topics only when asked. Verify the repository owner and spelling before featuring them. Keep suggestions separate from uploading assets, changing metadata or publishing a release.
