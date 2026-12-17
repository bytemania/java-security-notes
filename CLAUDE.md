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
- `sections/main/`: chapters, in order: `asn1.tex`, `overview.tex`, `ciphers.tex`, `digests.tex`, `authenc.tex`, `pbkdf.tex`, `signatures.tex`. Each new chapter follows the next chapter of the reference PDF.
- `sections/back/`: appendices, included after `\appendix` and `\appendixseparator` (the "Appendices" divider page defined in `preamble/preamble.tex`) in `main.tex`.
- Every chapter and every appendix starts on a new page: its file begins with `\clearpage`, before anything else (the `\tikzset` block comes after it). Add it to every new chapter or appendix, and never remove it. Appendices also start on a right page, because `\backmatter` adds `\cleardoublepage` before each `\section`.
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
- **Float placement.** Start figures, tables and listings with `[H]`. `[H]` never moves a float, so when it does not fit at the bottom of a page, it goes to the next page and takes the text after it along. The page before it is then stretched (this document uses `twoside`, so the gap is spread between the lines and items rather than left at the bottom). For such a float, use `[htbp]` instead: the text fills the page and the float goes to the top or bottom of a later page, or to a page of floats. Do not use `[ht]` alone: floats that cannot go on a page of floats pile up until the end of the chapter. The float limits in `preamble/preamble.tex` (`\topfraction` and the others) let large floats be placed early; keep them. Keep `[H]` where nothing is wrong.
  - To find these pages, look in the log for `Underfull \vbox (badness ...) has occurred while \output is active`. The next `[N]` in the log is the printed page number. If the next page begins with an `[H]` float, change that float to `[htbp]`, rebuild, and repeat, because each change moves the pages after it. A warning on a page that is full of code is harmless: minted lines have a fixed height.
  - Check the result. Always refer to a float with `\ref`, never as "below" or "the next figure", because it can move. An output listing must not appear before its code: if the code listing floats, the output must float too, or stay `[H]` where it follows its code. If a float would move past the start of the next section, find another fix: turn a long code listing into the breakable `\captionof` form, move a paragraph from after a listing to before it, or keep a float `[H]` that has no stretched page before it. Do not use `\FloatBarrier`: it leaves pages that hold only floats.
  - Do this with the full build (every chapter enabled), because the local build, with chapters commented out, breaks its pages differently.
- Do not mention the reference book (title, authors or "the book") in chapters or appendices. It will be credited in the introduction once that is written.
- Add acronyms whenever they are needed: any new or edited text that uses one must define it in `preamble/acronyms.tex`, if it is missing, and use `\gls{key}` or `\glspl{key}`. Do not wait to be asked. Leave headings, captions, code, diagrams and product or keyword names as plain text.
- Show program output only from a real run, or say where it came from.
- The user writes and publishes the example programs in a separate GitHub project. Print chapter code inline with `minted`. Do not add example source folders or run scripts here, or refer to them in the text. Compile and test code in a temporary folder.

## Writing a new chapter

These are the practices the existing chapters follow. Use them for every new chapter.

- **Structure.** Start the file with `\clearpage` and the shared `\tikzset` style block (`dbox`, `ddata`, `dkey`, `dfn`, `dout`, `dgray`, `dxor`, `dmul`, `cell`; copy it from `pbkdf.tex` up to, but not including, its `\section`). Then come `\section{...}` with a label such as `sec:sig`, an introduction that says what the chapter covers, the subsections, and the chapter endings below. Add the `\import` line to `main.tex` after the previous chapter.
- **Labels.** Labels use the chapter number as a prefix: `fig:ch7-...`, `tab:ch7-...`, `lst:ch7-...`, `sec:ch7-...`. Check the earlier chapters for the next free number. Output listings use the label of their program with `-output` added.
- **Content.** Explain each algorithm in your own words, with the mathematics where it helps, and with a worked example or a check against the official test vectors where they exist. Use cross-references (`Section~\ref`, `Table~\ref`) to earlier chapters instead of repeating them. Compare the options in a table and end the main text with a "Choosing" section that gives a recommendation.
- **Modern, current advice.** Prefer current standards and APIs (for example, the latest NIST publications, RFCs and Java releases). Mark what is deprecated or legacy, and say what to use instead. Check facts such as version numbers, parameter recommendations and sizes against the primary source, or by running code.
- **Diagrams.** Give every algorithm that has a data flow a TikZ figure: two panels (for example Sign/Verify or Split/Combine) in dashed rounded rectangles with a bold title, and the shared styles for boxes. Render each page with a figure (`pdftoppm`) and look at it: no arrow may cross a box or a label, and no figure may be wider than the text.
- **Code.**
  - Write the examples in package `com.crypto.ch<N>`, one class per listing, with no shared helper classes.
  - Compile them with `javac -Xlint:all` in a temporary folder, against the JDK and the Bouncy Castle jars from the Gradle cache. There must be no warnings; in particular, use no deprecated API.
  - Keep code lines to 86 characters or fewer, so that minted does not wrap them.
  - Use `\u` escapes for any non-ASCII character in Java strings, and do not print combining characters: they break the LaTeX build.
  - Print short, labelled results (`true`/`false`, lengths, counts) rather than long values, so that the output is easy to read.
  - Show the JDK way first, then Bouncy Castle when it adds something. Where possible, also do the operation by hand and compare it with the library or a test vector.
  - Timings come from a real run on the user's machine; say which machine in the caption.
- **Checks before reporting.** The build must finish with no errors, no new overfull boxes, no undefined references (except to chapters that are commented out locally) and no `destination with the same identifier`. No page may be stretched by a float that did not fit (see Float placement). Also build once with every chapter enabled, in a copy of the project.

## Post-quantum cryptography

Post-quantum cryptography (PQC) is part of every chapter, not a separate topic. Do this without being asked, for new chapters and when an existing chapter is revised.

- **A subsection in every chapter.** Add a subsection whose title starts with "Post-Quantum" (label `sec:chN-pq`; the ASN.1 chapter uses `sec:asn1-pq`), placed just before the "Choosing" section. It covers:
  - what Shor's algorithm (which breaks RSA, Diffie--Hellman and elliptic curves) and Grover's algorithm (a square-root speed-up of key search and preimages) do to the algorithms of the chapter;
  - the standard replacements, from the primary sources: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), SP 800-208 (LMS, XMSS), and the IETF RFCs and drafts for the protocol of the chapter;
  - what the JDK and Bouncy Castle support, with the version that added it;
  - at least one runnable example when the JDK or Bouncy Castle has an API for it, JDK first, then Bouncy Castle; check it against an official test vector (NIST ACVP or the known-answer tests) or a computation by hand where possible;
  - hybrid use and transition advice.
- **The rest of the chapter.** Post-quantum options also appear in the comparison tables, the recommendation of the "Choosing" section, one Summary bullet and Further Reading.
- **Background once.** The general background (Shor and Grover, the NIST security categories, harvest now and decrypt later, the migration timelines) lives in the Overview chapter (`sec:ch1-pq`). Refer to it with `Section~\ref` instead of repeating it.
- **Check the status every time.** This field changes fast. Check every status (draft or final), RFC number, OID, JDK release, size and date against NIST, the IETF or OpenJDK when writing, or by running code. Call a draft a draft.
- **Topics for the coming chapters** (following the reference PDF):
  - Key Transport, Key Agreement and Key Exchange: ML-KEM in use (the `KEM` class, KEM-DEM encryption, hybrid X25519MLKEM768 and how the two secrets are combined). How ML-KEM works inside is already explained in `sec:ch5-pq-mlkem`; refer to it instead of repeating it. The signatures chapter (`sec:ch7-pkcs1`) promises that this chapter covers RSA PKCS#1 v1.5 encryption (block type 02), Bleichenbacher's 1998 padding oracle, ROBOT and OAEP; the v1.5 signature encoding, CRT signing and fault attacks are already there.
  - X.509 Certificates: ML-DSA and SLH-DSA certificates, composite certificates, their sizes.
  - Certificate Revocation and Paths: sizes of CRLs and OCSP responses, chains that mix classical and post-quantum keys.
  - Key and Certificate Storage: post-quantum keys in `KeyStore` and PKCS\#12, seed versus expanded private keys.
  - CMS, S/MIME and TSP: ML-DSA and SLH-DSA in SignedData, ML-KEM recipients.
  - Certification Requests and Certificate Management: PKCS\#10 with ML-DSA, proof of possession for KEM keys.
  - OpenPGP: post-quantum keys in OpenPGP and their support in Bouncy Castle.
  - Transport Layer Security: hybrid key exchange and ML-DSA certificates in JSSE and the Bouncy Castle JSSE provider.
  - The Future: a summary of the migration.

## Tables

All tables use the same style. Fix any table that does not follow it.

- No vertical lines: write the column spec without `|`, for example `{lXX}`.
- A single `\hline` above the header and below every row, and a double `\hline\hline` between the header and the first row. Do not use `booktabs` rules.
- Keep `\renewcommand{\arraystretch}{1.5}` from the preamble for a little space in each row. Header cells are bold.
- Put the caption and then the label first, inside `table[H]` (or `table[htbp]`, as described in Float placement).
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
- The user comments out other chapters in `main.tex` locally to build faster. References to those chapters then show as `??`; this is expected. Never commit those comments: stage only the real change to `main.tex`, for example by building the staged file from `git show HEAD:main.tex`.
- TikZ: do not name a style `in`, `cap` or `step`, which are reserved keys. Inside a node, do not put `\\` inside a font group such as `{\scriptsize ...}`; give each line its own group.
- Parts of the reference PDF have no text layer. Plan from its table of contents and the pages that can be read; the chapter is written in your own words anyway.

## Git

Remote: `origin` (private GitHub repository), branch `main`. Commit or push only when asked.
