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
- `sections/main/`: chapters (`overview.tex`, `asn1.tex`, `ciphers.tex`, `digests.tex`).
- `sections/back/`: appendices, included after `\appendix` and `\appendixseparator` (the "Appendices" divider page defined in `preamble/preamble.tex`) in `main.tex`.
- The reference PDF in the root is copyrighted and ignored by git. Summarise it in your own words.
- `examples/`: files printed in the notes, such as `custom.security`.

## Page numbering and headers

`main.tex` uses `\documentclass[twoside]{article}` and three numbering styles, defined in `preamble/preamble.tex`:

- `\frontmatter` before the cover: roman page numbers (i, ii, ...) in the footer.
- `\mainmatter` before the first chapter: arabic page numbers (1, 2, ...) and book-like headers. Left (even) pages show the page number and the section, which is the chapter; right (odd) pages show the subsection and the page number.
- `\appendix`, `\appendixseparator` and then `\backmatter` before the appendices: every appendix starts on a right page, and its pages are numbered with its letter (A-1, A-2, B-1, ...).

Keep these commands in place when chapters are commented out. Do not set `\pagestyle` in chapters or front files: it switches off the numbers for the rest of the document. Use `\thispagestyle` for a single page.

The page names must stay unique, or hyperref links jump to the wrong page. After a change to numbering, check the log for `destination with the same identifier`; there must be none.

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
- Do not mention the reference book (title, authors or "the book") in chapters or appendices. It will be credited in the introduction once that is written.
- Add acronyms whenever they are needed: any new or edited text that uses one must define it in `preamble/acronyms.tex`, if it is missing, and use `\gls{key}` or `\glspl{key}`. Do not wait to be asked. Leave headings, captions, code, diagrams and product or keyword names as plain text.
- Show program output only from a real run, or say where it came from.
- The user writes and publishes the example programs in a separate GitHub project. Print chapter code inline with `minted`. Do not add example source folders or run scripts here, or refer to them in the text. Compile and test code in a temporary folder.

## Tables

All tables use the same style. Fix any table that does not follow it.

- No vertical lines: write the column spec without `|`, for example `{lXX}`.
- A single `\hline` above the header and below every row, and a double `\hline\hline` between the header and the first row. Do not use `booktabs` rules.
- Keep `\renewcommand{\arraystretch}{1.5}` from the preamble for a little space in each row. Header cells are bold.
- Put the caption and then the label first, inside `table[H]`.
- Do not use `\gls` inside `tabularx`: it can break the column widths. Use `tabular` with `p{...}` columns for such tables.

## Chapter endings

Every chapter ends with these, in this order. Do not wait to be asked.

1. `Summary`: the main points of the chapter.
2. `Further Reading`: documentation, specifications and articles.
3. Subsections for `Books`, `Videos` (YouTube or others), `Online Courses` (Udemy, Coursera or others) and anything else useful, such as `Practice`. Leave out a group only if nothing suitable exists.

Search for current resources and check each link and title before adding it. Never invent a title, author or URL. Say which links could not be checked. The reference book stays out of the `Books` list; it is credited in the introduction.

## Gotchas

- Chapters are loaded with `\import`, so paths in `\inputminted` are relative to the chapter folder, for example `../../examples/custom.security`.
- Text pasted from an AI chat may contain `[span_0](start_span)` markers. Remove them.
- The editor may build automatically while another build is running. Test on a copy of the project if results look inconsistent.

## Git

Remote: `origin` (private GitHub repository), branch `main`. Commit or push only when asked.
