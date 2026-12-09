# Java Security: Study Notes

Personal study notes on Java security, written in LaTeX. The notes currently cover the Java provider architecture and Bouncy Castle, ASN.1 and its encoding rules, block and stream ciphers, and appendices on installation and troubleshooting.

## Requirements

- A recent TeX distribution: [TeX Live](https://tug.org/texlive/) or [MacTeX](https://tug.org/mactex/) on macOS. Tested with TeX Live 2026.
- `latexmk`, `makeglossaries` and `latexminted`, all included in a full TeX Live installation.
- Python 3, used by the `minted` package for code highlighting.
- Perl, used by `latexmk` and `makeglossaries`.
- Bash, to run the scripts.

To check that the tools are available:

```sh
which pdflatex latexmk makeglossaries latexminted python3 perl
```

## Getting started

Run these commands from the project folder:

```sh
./build.sh
```

The result is `main.pdf`.

## Commands

| Command | What it does |
|---|---|
| `./build.sh` | Builds `main.pdf`, rerunning LaTeX and `makeglossaries` as needed |
| `./build.sh --clean` | Removes all generated files, then builds from scratch |
| `./clean.sh` | Removes generated files and keeps `main.pdf` |
| `./clean.sh --all` | Removes generated files and `main.pdf` |

If the scripts are not executable, run `chmod +x build.sh clean.sh`.

## Project layout

```
.
├── main.tex            Entry point: selects which sections are included
├── preamble/
│   ├── preamble.tex    Packages, styles and custom commands
│   ├── acronyms.tex    Acronym definitions
│   ├── title.tex       Title, author and date
│   └── draft.tex       DRAFT watermark
├── sections/
│   ├── front/          Cover, acronyms and table of contents
│   ├── main/           Chapters (asn1.tex, overview.tex, ciphers.tex)
│   └── back/           Appendices (installation, troubleshooting)
├── img/                Images
├── examples/           Example java.security file
├── .latexmkrc          latexmk settings, including the makeglossaries rule
├── build.sh            Build script
└── clean.sh            Clean script
```

## Editing the notes

**Add a section.** Create `sections/main/<name>.tex`, then add this line to `main.tex`:

```latex
\import{sections/main}{<name>}
```

**Add an acronym.** Define it in `preamble/acronyms.tex`:

```latex
\newacronym{tls}{TLS}{Transport Layer Security}
```

Then use `\gls{tls}` in the text. Only acronyms used in the text appear in the list. The list is printed by the `acronyms` line in `main.tex`.

**Show the cover or table of contents.** Uncomment the `cover` or `toc` line in `main.tex`.

**Remove the DRAFT watermark.** Comment out this line in `main.tex`:

```latex
\subimport{preamble}{draft.tex}
```

## Troubleshooting

- **The build fails.** Open `main.log` and look for the first error. It is reported as `file:line: message`.
- **The output looks stale or references are wrong.** Run `./build.sh --clean`.
- **A LaTeX package is missing.** Install it with `sudo tlmgr install <package>`.
- **Generated files reappear after cleaning.** Your editor is probably building automatically, for example with the LaTeX Workshop extension for VS Code.

## License

Released under the [MIT License](LICENSE).
