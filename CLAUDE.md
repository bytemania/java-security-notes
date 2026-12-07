# CLAUDE.md

LaTeX study notes on Java security.

## Commands

- `./build.sh` builds `main.pdf`; `./build.sh --clean` rebuilds from scratch.
- `./clean.sh` removes generated files; `./clean.sh --all` also removes the PDF.
- `.latexmkrc` runs `makeglossaries` for the acronym list.

## Layout

- `main.tex`: entry point. Chapters are switched on and off with `\import` lines.
- `preamble/`: packages, styles, title and DRAFT watermark.
- `sections/front/`: cover, printed acronym list, table of contents.
- `sections/main/`: chapters (`overview.tex`, `asn1.tex`).
- `examples/`: files printed in the notes, such as `custom.security`.

## Writing conventions

Every `minted` or `\inputminted` block goes inside a `listing`, starting with the caption and then the label. This includes program output and shell commands.

```latex
\begin{listing}[H]
\caption{Description of the code}
\label{lst:<chapter>-<name>}
\begin{minted}{java}
...
\end{minted}
\end{listing}
```

- Refer to listings from the text with `Listing~\ref{lst:...}`.
- Use `linenos=false` for program output and shell commands.
- A listing cannot break across pages. For code longer than a page, use `\captionof{listing}{...}` and `\label` followed by `minted`, without the `listing` environment.
- Figures also take the caption and label first. Draw diagrams in TikZ.
- Define acronyms in `preamble/acronyms.tex` and use `\gls{key}` or `\glspl{key}` in the text, not in headings, captions or code.
- Show program output only from a real run, or say where it came from.

## Gotchas

- Chapters are loaded with `\import`, so paths in `\inputminted` are relative to the chapter folder, for example `../../examples/custom.security`.
- Text pasted from an AI chat may contain `[span_0](start_span)` markers. Remove them.
- The editor may build automatically while another build is running. Test on a copy of the project if results look inconsistent.

## Git

Remote: `origin` (private GitHub repository), branch `main`. Commit or push only when asked.
