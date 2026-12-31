# Java Security: Study Notes (Volume 1)

Personal study notes on cryptography in Java, written in LaTeX, with the JCA, the JCE and Bouncy Castle: ASN.1, providers, ciphers, message digests, authenticated encryption, password-based keys, digital signatures, key exchange, X.509 certificates, key stores, revocation, and certificate management. Every chapter also covers post-quantum cryptography. Four appendices cover the installation of Bouncy Castle, troubleshooting, Merkle trees, and a post-quantum TLS example with Spring Boot.

This is volume 1 of three:

1. **Java Security** (this repository): the cryptographic primitives.
2. [Java Network Programming](https://github.com/bytemania/java-network-programming-notes): the networking foundation.
3. [Java Network Protocols](https://github.com/bytemania/java-network-protocols-notes): CMS, OpenPGP, TLS, HTTP, mail, file transfer and cloud storage.

## Download

The newest version: [**PDF**](https://github.com/bytemania/java-security-notes/releases/latest/download/java-security.pdf), [**EPUB**](https://github.com/bytemania/java-security-notes/releases/latest/download/java-security.epub), [**MOBI**](https://github.com/bytemania/java-security-notes/releases/latest/download/java-security.mobi). Older versions are on the [releases page](https://github.com/bytemania/java-security-notes/releases).

The PDF has the best layout. The EPUB is the right file for phones, tablets and e-readers. The MOBI is only for old Kindles.

## Code

The programs printed in the notes are in a separate project, [java-security-study](https://github.com/bytemania/java-security-study): one Gradle module for each chapter.

## Requirements

- A recent TeX distribution ([TeX Live](https://tug.org/texlive/) or [MacTeX](https://tug.org/mactex/)), with `latexmk`, `makeglossaries` and `latexminted`. Tested with TeX Live 2026.
- Python 3 (used by `minted`), Perl and Bash.
- For the e-books only: Ghostscript, Python with Pygments, [pandoc](https://pandoc.org/) 3.15 and [calibre](https://calibre-ebook.com/). [EPUBCheck](https://www.w3.org/publishing/epubcheck/) is used if it is installed.

## Build

```sh
./build.sh           # builds main.pdf
./build.sh --clean   # rebuilds from scratch
./build-ebooks.sh    # builds main.epub and main.mobi, after build.sh
./clean.sh [--all]   # removes generated files (and the books with --all)
```

GitHub builds the book too ([book.yml](.github/workflows/book.yml)). Each push to `main` that changes the book publishes the three files as a new release, named after the date and the build number, for example `2026-12-31b1`. A pull request only checks that the book still builds.

Every commit adds an entry to [CHANGELOG.md](CHANGELOG.md), and the new entries become the notes of the release. A git hook looks for the entry; switch it on once with `git config core.hooksPath .githooks`.

If a build fails, open `main.log` and look for the first error, which has the form `file:line: message`. If references are wrong, run `./build.sh --clean`.

## Layout

```
main.tex        Entry point: selects which sections are included
preamble/       Packages, acronyms, title, covers, DRAFT watermark
sections/
  front/        Cover, introduction, acronyms, contents
  main/         Chapters
  back/         Appendices
  end/          Conclusion and back cover
img/            Pictures made by the programs of the chapters
examples/       Files printed in the notes
CLAUDE.md       Conventions for writing with Claude Code
ebook/          Scripts and style of the EPUB and MOBI versions
.github/        Workflows that build and publish the book and check the changelog
.githooks/      The changelog check before a commit
CHANGELOG.md    What changed, one entry for each commit
```

## Licence

[Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/) (CC BY-NC 4.0). You may copy and change these notes with credit, but not use them for commercial purposes. See [LICENSE](LICENSE).
