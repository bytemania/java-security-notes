# CLAUDE.md

LaTeX study notes: **Java Security**, volume 1 of a series of three (12 chapters and four appendices, all written). Volume 2 is `../java_network_programming` and volume 3 is `../java_network_protocols`. The three share the look, the pipeline and the editorial rules: keep them in step when one changes. Volumes 2 and 3 use the class `book`; this one uses `article`, so a chapter is a `\section`.

## Commands

- `./build.sh` builds `main.pdf`; `./build.sh --clean` rebuilds from scratch.
- `./clean.sh` removes generated files; `./clean.sh --all` also removes the PDF.
- `.latexmkrc` runs `makeglossaries` for the acronym list.
- `./build-ebooks.sh` (after `build.sh`) builds `main.epub` and `main.mobi`. `ebook/prepare.py` turns the LaTeX into simple LaTeX for pandoc: numbers come from `main.aux`, TikZ pictures and displayed formulas become PNG files, listings are coloured with Pygments. It knows only the LaTeX that the book uses. A new macro, environment, float layout or kind of table column needs a rule there; most unknown things stop it with a message, or pandoc with a warning. After such a change, look at the EPUB.
- `.github/workflows/book.yml` builds the book on GitHub with TeX Live 2026 (image pinned by digest), pandoc and calibre. A push to `main` or `master` that changes the book publishes PDF, EPUB and MOBI as a new release (date and build number, such as `2026-12-31b1`); a pull request only builds. A broken reference or an invalid EPUB stops it. Linux is strict about upper and lower case in file names, macOS is not.
- `.github/workflows/changelog.yml` and `.githooks/pre-commit` check that every commit has an entry in `CHANGELOG.md` (see Git).

## Layout

- `main.tex`: entry point. Chapters are switched on and off with `\import` lines.
- `preamble/`: packages, styles, title and DRAFT watermark. `covers.tex` holds what the two covers share: the colours, the Fira Sans and Fira Mono fonts (used only on the covers), the background, the lattice and the padlock.
- **Covers.** The front cover (`sections/front/cover.tex`) and the back cover (`sections/end/backcover.tex`) are full-page TikZ drawings (`remember picture, overlay`), drawn on a page canvas in centimetres with the origin at the bottom left. Their dark background hides the DRAFT watermark, so the front cover has its own DRAFT tag. Keep both in the same style, render both after any change and check that no text is hyphenated or clipped. Use `\coverspaced` for letter-spaced labels: `soul` does not work inside TikZ nodes.
- `sections/front/`: cover, introduction, printed acronym list and table of contents (`toc.tex`). The lists of figures, tables and listings were removed, as in volume 2; every figure, table and listing still needs a caption that makes sense on its own.
- `sections/main/`: chapters, in order: `asn1.tex`, `overview.tex`, `ciphers.tex`, `digests.tex`, `authenc.tex`, `pbkdf.tex`, `signatures.tex`, `keytransport.tex`, `x509.tex`, `keystore.tex`, `revocation.tex`, `certreq.tex`. Each new chapter follows the next chapter of the reference PDF, with one exception chosen by the user: Key and Certificate Storage (chapter 10) comes before Certificate Revocation and Paths (chapter 11).
- `sections/back/`: appendices, included after `\appendix` and `\appendixseparator` (the "Appendices" divider page defined in `preamble/preamble.tex`) in `main.tex`. In order: `installation.tex`, `troubleshooting.tex`, `merkle.tex` and `pqtls.tex` (`app:pqtls`), a Spring Boot tutorial for mutual TLS 1.3 with X25519MLKEM768 and ML-DSA certificates, referred to from `sec:ch10-tls`.
- **Introduction and Conclusion.** `sections/front/introduction.tex` is imported in `main.tex` right after `\mainmatter`, and `sections/end/conclusion.tex` right after the last chapter. Both use `\section*` (so the chapter numbers do not change), `\phantomsection`, `\addcontentsline` and `\markboth`. The Introduction credits the reference book (the only place where it is named), says that the text was written by Claude under the author's instructions, that it is published under CC BY-NC 4.0 and may not be used commercially, and gives the two GitHub projects. Keep the Conclusion on one page and update both when a chapter is added.
- **Separator pages.** `\appendixseparator` (after `\appendix`) in `preamble/preamble.tex`, like `\part*{Appendices}` in volume 2: the word "Appendices" centred on a right page with the page number in the footer, then an empty left page (no header) when needed. There is no separator before the chapters.
- `sections/end/backcover.tex`: the back cover, the last page of the document, imported in `main.tex` after the appendices. It matches the front cover and lists the chapters, numbered: add a line to its `\foreach` list for every new chapter, and move the post-quantum box down if the list grows. It must fall on a left (even) page; it adds an empty page when needed. Do not use `titlepage` for either cover, because it resets the page number and gives two pages the same name.
- **Right pages.** The title page, the acronyms, the contents, the Introduction, every chapter, the Conclusion and every appendix start on a right (odd) page: `\mainmatter` and `\backmatter` add `\cleardoublepage` before each `\section`. An empty page stands only where one of them needs it, and one or two before the back cover; it shows no header (`\cleardoublepage` is `\emptydoublepage`). Each chapter file still begins with `\clearpage`, before its `\tikzset` block: keep it.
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

Every `minted` or `\inputminted` block goes inside a `listing` (or after `\captionof`, if it is longer than a page), starting with the caption and then the label. This includes program output and shell commands.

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
- Caption an output listing `Output of <ClassName>`, with the class name of its program, followed by the run details where needed, for example `Output of OaepByHand (Java 25.0.5.1, Bouncy Castle 1.87)`. Never write `Output of Listing~\ref{...}`.
- A listing cannot break across pages. For code longer than a page, use `\captionof{listing}{...}` and `\label` followed by `minted`, without the `listing` environment.
- Figures also take the caption and label first. Draw diagrams in TikZ.
- **Float placement.** Start figures, tables and listings with `[H]`. `[H]` never moves a float, so when it does not fit at the bottom of a page, it goes to the next page and takes the text after it along. The page before it then ends early: `\raggedbottom` leaves the gap at the bottom of the page and never stretches the lines. For such a float, use `[htbp]` instead: the text fills the page and the float goes to the top or bottom of a later page, or to a page of floats. Do not use `[ht]` alone: floats that cannot go on a page of floats pile up until the end of the chapter. The float limits in `preamble/preamble.tex` (`\topfraction` and the others) let large floats be placed early; keep them. Keep `[H]` where nothing is wrong.
  - To find these pages, run `check_pdf.py` of the skill `book-editorial-audit`, which lists the pages whose text ends early. If the next page begins with an `[H]` float, change that float to `[htbp]`, rebuild, and repeat, because each change moves the pages after it.
  - Check the result. Always refer to a float with `\ref`, never as "below" or "the next figure", because it can move. An output listing must not appear before its code: if the code listing floats, the output must float too, or stay `[H]` where it follows its code. If a float would move past the start of the next section, find another fix: turn a long code listing into the breakable `\captionof` form, move a paragraph from after a listing to before it, or keep a float `[H]` that has no short page before it. Do not use `\FloatBarrier`: it leaves pages that hold only floats.
  - **No figure or table between listings.** A figure or table must never appear inside a long listing (the `\captionof` form, which breaks across pages) or between a program and its output. This rule comes before the `[htbp]` advice above. The usual cause: a float defined just before a long listing does not fit on the current page, waits, and is then placed at the top of the next page, in the middle of the code.
    - Fix it so that the float appears before the code: keep it `[H]` and move it up one or two paragraphs to where it fits, or move it down past the paragraph that introduces the listing, so that the text fills the page first. Never put a float between a sentence that ends with a colon and its list.
    - If it still leaves a large gap, change the order of the text instead of going back to `[htbp]`, or place the float after the output listing.
    - A table or figure that a listing's output refers to may follow the output listing; it must not come between the two.
    - Check every page that holds a long listing, in the full build, after any change to floats, because each change moves the pages after it.
  - Do this with the full build (every chapter enabled), because the local build, with chapters commented out, breaks its pages differently.
- **Page breaks.** Look at the rendered pages, not only the log:
  - **Orphan headings.** A section, subsection or subsubsection heading must not sit at the bottom of a page followed by only one or two lines of its text, with the rest on the next page. Move the heading to the next page together with its text, for example by reordering a paragraph or a float before it, or with `\needspace` (or `\Needspace`) before the heading. Do not fix it with `\newpage`, which breaks once the pages before it change.
  - **Large gaps.** A page inside a chapter should not end far above the bottom. When it does because the figure, table or listing after it did not fit, fix that float as described in Float placement.
  - **Space between paragraphs.** `preamble/preamble.tex` wraps `\captionof` so that it keeps `\parskip`. Without that, the space between paragraphs is gone after the first long listing.
- Do not mention the reference book (title, authors or "the book") in chapters or appendices. The Introduction credits it.
- Add acronyms whenever they are needed: any new or edited text that uses one must define it in `preamble/acronyms.tex`, if it is missing, and use `\gls{key}` or `\glspl{key}`. Do not wait to be asked. Leave headings, captions, code, diagrams and product or keyword names as plain text.
- Show program output only from a real run, or say where it came from.
- The user writes and publishes the example programs in a separate GitHub project. Print chapter code inline with `minted`. Do not add example source folders or run scripts here, or refer to them in the text. Compile and test code in a temporary folder.

## Writing a new chapter

These are the practices the existing chapters follow. Use them for every new chapter.

- **Structure.** Start the file with `\clearpage` and the shared `\tikzset` style block (`dbox`, `ddata`, `dkey`, `dfn`, `dout`, `dgray`, `dxor`, `dmul`, `cell`; copy it from `pbkdf.tex` up to, but not including, its `\section`). Then come `\section{...}` with a label such as `sec:sig`, an introduction that says what the chapter covers, the subsections, and the chapter endings below. Add the `\import` line to `main.tex` after the previous chapter.
- **Covers.** Update the covers for every new chapter, without being asked: add the chapter, with its number, to the numbered list on the back cover (`sections/end/backcover.tex`), and move the post-quantum box down if needed; update the front cover subtitle ("from ASN.1 to ...") and the post-quantum note when the chapter widens the scope. Then render both covers and check them.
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
- **Checks before reporting.** The build must finish with no errors, no new overfull boxes, no undefined references (except to chapters that are commented out locally) and no `destination with the same identifier`. No page may end far above the bottom because a float did not fit, and no heading may be left at the bottom of a page with only one or two lines of its text (see Float placement and Page breaks). Also build once with every chapter enabled, in a copy of the project.

## Editorial rules (from the audit of December 2026)

- **One voice.** Short sentences (about 15 words on average, rarely over 35) and "you". Split a long sentence when you edit near it; do not rewrite the paragraph.
- **When a chapter is added, removed or moved**, update everything that `\ref` does not reach: the outline in the Introduction, the Conclusion, both covers, `README.md` and this file.
- **Mention every figure, table and listing in the text**, output listings too, and vary the wording.
- **Claims.** Check every version, date, RFC number and "only" against the primary source or a real run. When a new RFC replaces one, search the whole book for the old number.
- **Spelling:** British spelling in the text (licence, colour), but the names of the APIs as they are.
- **Example programs show the check, not only the call.** `OcspRoundTrip` checks the CertID, the times and the responder's certificate; `EstEnrol` refuses a bad signature and a name that is not the device's; `make-stores.sh` passes the password with `-storepass:env`, because an argument is visible in the process list. Keep these when you change the programs.
- **Two places for one program.** The listings and [java-security-study](https://github.com/bytemania/java-security-study) hold the same programs, there in the style of Java 25. Change both, and run the program again for its output.
- **Links, videos and courses:** the Introduction says once that they were found but not followed in full. Do not repeat it in the chapters.
- **Audit status:** the Introduction, chapters 1-12, the Conclusion, the four appendices and the covers were read in full and repaired (December 2026), and the programs that print an output in the book were run again. Not done: about 330 lines of code are longer than 86 characters and wrap with an arrow.
- **Skills:** `write-book-chapter` for new text and `book-editorial-audit` for the audit and its scripts (`check_latex.py`, `check_pdf.py`, `apply_edits.py`).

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
  - Key Transport, Key Agreement and Key Exchange: written (`keytransport.tex`, `sec:kex`). ML-KEM in use, hybrids, X-Wing and composite ML-KEM are in `sec:ch8-pq`; later chapters refer to it instead of repeating it.
  - X.509 Certificates: written (`x509.tex`, `sec:x509`). ML-DSA, SLH-DSA, ML-KEM and composite certificates, the RFC examples, their sizes, hybrid certificates and Merkle Tree Certificates are in `sec:ch9-pq`.
  - Key and Certificate Storage: written as chapter 10 (`keystore.tex`, `sec:keystore`), before Revocation by the user's choice. Key stores and trust stores in TLS, moved from the X.509 chapter, are in `sec:ch10-tls`. Seed, expanded and both forms of ML-DSA and ML-KEM keys, their sizes in PKCS\#12, stateful LMS keys and backups, and composite keys are in `sec:ch10-pq`.
  - Certificate Revocation and Certification Paths: written as chapter 11 (`revocation.tex`, `sec:revocation`). CRLs, delta CRLs (the JDK ignores them; Bouncy Castle checks them), OCSP, stapling in JSSE, revocation on the Web today (`sec:ch11-web`, moved from the X.509 chapter) and the CertPath API. The sizes of post-quantum CRLs and OCSP responses, ML-DSA paths and a cross-signed ML-DSA root are in `sec:ch11-pq`; the JDK verifies ML-DSA, SLH-DSA and composite signatures need Bouncy Castle.
  - CMS, S/MIME and TSP: not in this book. The user moved the protocol chapters to a second book. This chapter was written and is kept, with its programs, outputs and the patches it needed here, in `../book2_protocols_drafts/cms/`, next to this project (see its `README.md`). Do not add it back to this book.
  - Certification Requests and Certificate Management: written as chapter 12 (`certreq.tex`, `sec:certreq`). What a CA checks, PKCS\#10 with keytool, by hand and with Bouncy Castle, CRMF and its four kinds of proof of possession, a CMP enrolment protected by PBMAC1, CMC and SCEP, and an EST client against a JDK `HttpsServer`; ACME stays in `sec:ch9-acme`. ML-DSA requests, their sizes, and the two ways to certify an ML-KEM key (RFC 9883 statement, RFC 9810 encrypted certificate) are in `sec:ch12-pq`.
  - OpenPGP: second book, not this one. Post-quantum keys in OpenPGP and their support in Bouncy Castle.
  - Transport Layer Security: second book, not this one. Hybrid key exchange and ML-DSA certificates in JSSE and the Bouncy Castle JSSE provider. Appendix `app:pqtls` already runs both with Spring Boot 4.2 (JDK 25.0.5 has X25519MLKEM768 through the JEP 527 backport, but no ML-DSA in TLS; BCJSSE 1.87 needs `jdk.tls.*.SignatureSchemes=mldsa65`, BC key objects and the BC provider added last); refer to it instead of repeating it. The appendix stays in this book for now.
  - The Future: not a chapter. The user decided to spread it over the existing chapters. The migration plan (inventory with Flight Recorder events, CBOM, order of work) is in `sec:ch1-plan` of the Overview, with `tab:ch1-migration` pointing to each chapter's `sec:chN-pq`. Still to add, once its primary source can be read: the CNSA 2.0 algorithms and dates (NSA's PDFs refuse automated downloads; ask the user for a local copy).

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

## Licence

CC BY-NC 4.0, as in volume 2 (it was MIT before December 2026). It is stated in `LICENSE`, `README.md` and `sections/front/introduction.tex`: change the three together.

## Git

Remote: `origin` (public GitHub repository `bytemania/java-security-notes`), branch `main`. Commit or push only when asked. A push to `main` that changes the book publishes a release that everyone can see: say so before you push.

`main.pdf` is not in the repository any more: the releases have it.

**Changelog (user requirement):** every commit adds an entry to `CHANGELOG.md`, in the same commit, newest first under its date: the subject of the commit as a `###` heading, then what changed for the reader in one to four short lines. A commit cannot contain its own hash, so leave it out; you may add the hash of the commit before. The new entries become the notes of the next release. `.githooks/pre-commit` refuses a commit without an entry; switch it on once per clone with `git config core.hooksPath .githooks`. Do not go around it with `--no-verify`.
