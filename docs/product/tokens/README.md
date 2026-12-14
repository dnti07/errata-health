# Using the reference tokens

The complete palette is in [tokens.json](tokens.json). The demonstration app uses the smaller set of foreground and background pairs in [foundation.css](../../../frontend/src/styles/foundation.css). Keep a label next to every icon, including when a report changes stage.

## Rebuild or verify

Run these commands from the repository root. The compiler uses the Python standard library.

```sh
python docs/product/tokens/compile_tokens.py --check
python docs/product/tokens/compile_tokens.py
```

The first command checks the generated files and opaque colour pairs. The second regenerates [tokens.css](tokens.css) and [contrast.csv](contrast.csv) after edits. The CSV has 18 rows per theme for the nine states, eight surface combinations and one action pair. The calculation uses the [WCAG relative luminance definition](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance). It cannot verify the behaviour of a screen reader, transparency over images or text that a layout clips.

## HTML and CSS

Serve [status.svg](status.svg) on the same origin as the page. Include the generated stylesheet once. For a clinical state, use the matching symbol and label from the JSON file.

```html
<link rel="stylesheet" href="tokens.css">
<section data-eh-theme="light" data-eh-density="patient">
  <span data-eh-status="pending">
    <svg aria-hidden="true" focusable="false">
      <use href="status.svg#clock"></use>
    </svg>
    Pending
  </span>
</section>
```

Switch `data-eh-theme` to `dark` and `data-eh-density` to `clinician` or `lab` as appropriate. The density attributes define suggested variables. Apply them explicitly with a growing row and a minimum target.

```css
.visit {
  font: var(--eh-size) / var(--eh-leading) var(--eh-font-interface);
  color: var(--eh-text);
  background: var(--eh-paper);
  max-inline-size: var(--eh-measure);
  padding: var(--eh-gap);
}
.visit button {
  min-block-size: var(--eh-target);
  min-inline-size: var(--eh-target);
}
```

For a project using a CommonJS Tailwind configuration, merge the `theme.extend` object exported by [tailwind.config.cjs](tailwind.config.cjs) and load the generated CSS. Examples include `text-eh-text`, `bg-eh-paper` and `gap-eh-16`. The included React demo uses plain CSS.

## Demo stylesheet checks

The following calculations apply to the foreground and background custom properties in the demo stylesheet. The status table in the design chapter instead specifies the nine-state reference palette. All values below are ratios to one.

| Pair | Light | Dark |
| --- | --- | --- |
| Alert on alert background | 9.73 | 10.09 |
| Good on good background | 6.98 | 8.51 |
| Warning on warning background | 7.46 | 9.37 |
| On-action on action | 14.17 | 12.92 |
| Ink on sheet | 16.60 | 14.84 |
| Muted on pale | 5.84 | 10.57 |
| Control edge on pale | 3.69 | 5.73 |
| Focus on pale | 4.96 | 10.93 |

To spot-check a pair from the project root, replace the two colour values with the desired variables from the current stylesheet.

```sh
python -c "from docs.product.tokens.compile_tokens import ratio; print(round(ratio('#711328', '#fae8e8'), 2))"
```

