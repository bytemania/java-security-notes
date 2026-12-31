#!/usr/bin/env python3
"""Turns the LaTeX sources into files that pandoc can make an e-book from.

Run it after build.sh, because it takes all numbers from main.aux and the cover
from main.pdf. It writes to _ebook/:

  book.tex       one file with simple LaTeX: text, tables, numbers and links
  code/N.html    the listings, coloured with Pygments like in the PDF
  img/N.png      the diagrams and the large formulas, drawn by pdflatex
  widths.json    how wide each picture is in the PDF
  metadata.yaml, highlight.css, cover.png

Needs pdflatex, Ghostscript, and Python 3 with Pygments. ebook/filter.lua puts the
listings and the pictures back into the book.
"""
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_ebook"
DPI = 200


def fail(message):
    sys.exit("prepare.py: " + message)


def braces(text, start):
    """The content of the group that opens at text[start], and where it ends."""
    if text[start] != "{":
        fail("expected { at: " + text[start:start + 60])
    depth, i = 0, start
    while i < len(text):
        if text[i] == "\\":
            i += 1
        elif text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    fail("no closing } for: " + text[start:start + 60])


def option(text, start):
    """The content of the [..] that opens at text[start], if there is one."""
    if text[start:start + 1] != "[":
        return "", start
    end = text.index("]", start)
    return text[start + 1:end], end + 1


def replace_command(text, name, arguments, make):
    r"""Replaces each \name{..}{..} by make(..), also when the groups are nested."""
    pattern, out, at = re.compile(r"\\" + name + r"(?![A-Za-z*])\s*(?=\{)"), [], 0
    while m := pattern.search(text, at):
        out.append(text[at:m.start()])
        end, values = m.end(), []
        for _ in range(arguments):
            value, end = braces(text, end)
            values.append(value)
        out.append(make(*values))
        at = end
    return "".join(out) + text[at:]


# ---------------------------------------------------------------- the sources

def read_sources():
    """The files that main.tex imports, in order, without cover and contents."""
    main = re.sub(r"(?m)(?<!\\)%.*$", "", (ROOT / "main.tex").read_text("utf-8"))
    body = main[main.index(r"\begin{document}"):]
    chapters, appendix = [], False
    for m in re.finditer(r"\\appendix\b|\\import\{([^}]*)\}\{([^}]*)\}", body):
        if m[0] == r"\appendix":
            appendix = True
        elif m[2] not in ("cover", "toc", "acronyms", "backcover"):
            path = ROOT / m[1] / (m[2] + ".tex")
            text = re.sub(r"\\inputminted(\[[^\]]*\])?\{(\w+)\}\{([^}]*)\}",
                          lambda i: "\\begin{minted}" + (i[1] or "") + "{" + i[2] + "}\n"
                          + (path.parent / i[3]).read_text("utf-8").strip("\n")
                          + "\n\\end{minted}", path.read_text("utf-8"))
            chapters.append((path.name, appendix, text))
    return chapters


def read_labels():
    """The number of each label, as LaTeX printed it in the PDF."""
    aux = ROOT / "main.aux"
    if not aux.exists():
        fail("main.aux is missing; run ./build.sh first")
    text = aux.read_text("utf-8", "replace")
    return dict(re.findall(r"(?m)^\\newlabel\{([^}]*)\}\{\{([^}]*)\}", text)), text


def read_acronyms():
    text = (ROOT / "preamble/acronyms.tex").read_text("utf-8")
    return {k: (s, l) for k, s, l in re.findall(
        r"(?m)^\\newacronym\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", text)}


# ---------------------------------------------------------- listings, pictures

FORMATTER = HtmlFormatter(nowrap=True, style="tango")


def listing_html(options, language, code):
    lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    lines = highlight(code.strip("\n"), lexer, FORMATTER).rstrip("\n").split("\n")
    if "linenos=false" not in options:
        width = len(str(len(lines)))
        lines = [f'<span class="ln">{str(n).rjust(width)}  </span>{line}'
                 for n, line in enumerate(lines, 1)]
    return '<pre class="code"><code>' + "\n".join(lines) + "\n</code></pre>\n"


class Pictures:
    """Collects the diagrams, and draws them all with one run of pdflatex."""

    def __init__(self):
        self.pages, self.styles = [], ""

    def add(self, latex):
        latex = re.sub(r"\\ref(?=\{)", r"\\ref*", latex)      # no blue links
        self.pages.append("{" + self.styles + "\n\\begin{preview}%\n" + latex
                          + "\\end{preview}}\n")
        return len(self.pages)

    def draw(self, aux):
        (OUT / "img").mkdir()
        # The pictures see the same labels as the book
        labels = "\n".join(re.findall(r"(?m)^\\newlabel\{.*$", aux))
        (OUT / "pictures.aux").write_text("\\relax\n" + labels + "\n", "utf-8")
        (OUT / "pictures.tex").write_text(
            "\\documentclass{article}\n\\usepackage{import}\n"
            "\\subimport{preamble}{preamble.tex}\n"
            "\\usepackage[active,tightpage]{preview}\n"
            "\\setlength{\\PreviewBorder}{2pt}\n"
            # the figures with framed images set this themselves, outside the drawing
            "\\setlength{\\fboxsep}{0pt}\n\\begin{document}\n"
            + "\n".join(self.pages).replace("../../img/", "img/")
            + "\\end{document}\n", "utf-8")
        run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             "-output-directory=" + str(OUT), str(OUT / "pictures.tex")])
        log = (OUT / "pictures.log").read_text("utf-8", "replace")
        if re.search(r"Reference .* undefined", log):
            fail("a picture has an undefined reference, see _ebook/pictures.log")
        # Ghostscript draws the pages in several parts at the same time
        count, parts = len(self.pages), min(4, os.cpu_count() or 1)
        size = -(-count // parts)

        def draw_part(first):
            last = min(first + size - 1, count)
            run(["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m",
                 f"-r{DPI}", "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
                 f"-dFirstPage={first}", f"-dLastPage={last}",
                 f"-sOutputFile={OUT}/img/part{first}-%d.png",
                 str(OUT / "pictures.pdf")])
            for n in range(first, last + 1):
                (OUT / f"img/part{first}-{n - first + 1}.png").rename(
                    OUT / f"img/{n}.png")

        with ThreadPoolExecutor(parts) as pool:
            list(pool.map(draw_part, range(1, count + 1, size)))
        widths = {}
        for n in range(1, count + 1):
            data = (OUT / f"img/{n}.png").read_bytes()
            pixels = int.from_bytes(data[16:20], "big")
            widths[f"{n}.png"] = round(pixels * 72.27 / DPI / 11, 1)     # in em
        (OUT / "widths.json").write_text(json.dumps(widths))


def run(command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                            errors="replace")
    if result.returncode:
        fail(" ".join(command[:3]) + " failed:\n" + result.stdout[-3000:]
             + result.stderr[-1000:])


# ------------------------------------------------------------------- the text

def simple_formula(text):
    """Writes roots and fractions on one line: pandoc can only do that with letters."""
    text = re.sub(r"\\tfrac12(?!\d)", "\u00bd", text)
    # A fraction needs parentheses only when something is multiplied by it
    text = replace_command(text, "frac", 2, lambda a, b: f"<<{a}/{b}>>")
    text = re.sub(r"<<([^<>]*)>>(?=\s*(?:\\sqrt|\\cdot|\\,|\w))", r"(\1)", text)
    text = text.replace("<<", "").replace(">>", "")
    text = text.replace(r"\sqrt[3]", r"\cuberoot")
    for name, sign in ("cuberoot", "\u221b"), ("sqrt", "\u221a"):
        text = replace_command(text, name, 1, lambda a: sign + (
            a if re.fullmatch(r"\w+", a) else "(" + a + ")"))
    return text


class Converter:
    KINDS = {"figure": "Figure", "table": "Table", "listing": "Listing"}

    def __init__(self, labels, acronyms):
        self.labels, self.acronyms = labels, acronyms
        self.pictures, self.listings = Pictures(), 0
        self.used, self.known = set(), set()     # in the book, and already explained
        self.chapter_number = 0
        self.appendix_number = 0

    def chapter(self, name, appendix, text):
        # 1. What must not be touched by the rest: listings and pictures
        text = re.sub(r"\\begin\{minted\}(?:\[([^\]]*)\])?\{(\w+)\}\n(.*?)"
                      r"\\end\{minted\}", self.listing, text, flags=re.S)
        text = re.sub(r"(?m)(?<!\\)%.*\n[ \t]*", "", self.keep_pictures(text))
        text = re.sub(r"\\\[(.*?)\\\]", lambda m: self.picture(
            r"$\displaystyle " + m[1].strip() + "$\n"), text, flags=re.S)
        text = re.sub(r"\\begin\{(align|gather)\*\}(.*?)\\end\{\1\*\}", lambda m: self.picture(
            r"$\displaystyle\begin{" + m[1] + "ed}" + m[2].strip() + r"\end{" + m[1]
            + "ed}$\n"), text, flags=re.S)
        text = re.sub(r"(?<!\\)\$((?:\\.|[^$\\])+)\$", self.formula, text, flags=re.S)
        # 2. Commands that only matter on paper
        text = re.sub(r"\\Needspace\{[^}]*\}|\\needspace\{[^}]*\}|\\(clearpage|newpage|"
                      r"cleardoublepage|begingroup|endgroup|phantomsection|allowbreak|"
                      r"raggedright|centering|small|footnotesize|scriptsize|par)(?![A-Za-z])",
                      "", text)
        text = replace_command(text, "setlength", 2, lambda *a: "")
        text = replace_command(text, "addcontentsline", 3, lambda *a: "")
        text = replace_command(text, "markboth", 2, lambda *a: "")
        text = replace_command(text, "mbox", 1, lambda a: a)
        text = text.replace(r"\LaTeX{}", "LaTeX").replace(r"\,\%", "\u202f\\%")
        # 3. Acronyms
        text = re.sub(r"\\(gls|glspl|Gls|acrfull|acrshort|glsunset|glsreset)\{([^}]*)\}",
                      self.acronym, text)
        # 4. Tables, captions, headings, links
        text = self.tables(text)
        text = self.floats(text)
        text = self.headings(text, name, appendix)
        text = re.sub(r"(?:\b(Chapter|Section|Figure|Table|Listing|Appendix)~)?"
                      r"\\ref\{([^}]*)\}", self.reference, text)
        return text

    def listing(self, m):
        self.listings += 1
        (OUT / f"code/{self.listings}.html").write_text(
            listing_html(m[1] or "", m[2], m[3]), "utf-8")
        return ("\n\\begin{verbatim}\n@@LISTING " + str(self.listings)
                + "@@\n\\end{verbatim}\n")

    def keep_pictures(self, text):
        """Takes out the drawings, with the macros and styles that they use."""
        styles = [m.start() for m in re.finditer(r"\\tikzset(?=\{)", text)]
        self.pictures.styles = "".join(
            "\\tikzset{" + braces(text, at + len("\\tikzset"))[0] + "}" for at in styles)
        text = replace_command(text, "tikzset", 1, lambda a: "")
        out, at = [], 0
        for m in re.finditer(r"\\newcommand\{(\\\w+)\}", text):
            count, end = option(text, m.end())
            body, end = braces(text, end)
            self.pictures.styles += f"\\newcommand{{{m[1]}}}[{count}]{{{body}}}%\n"
            out.append(text[at:m.start()])
            at = end
        text = "".join(out) + text[at:]
        # Drawings that are made wider or narrower keep the command that does it
        text = self.whole(text, r"\\(?:resizebox\{[^}]*\}\{!\}|adjustbox\{[^}]*\})(?=\{)")
        text = self.whole(text, r"\\cipherstrip\{\w+\}(?=\{)")
        text = self.whole(text, r"\\foreach \\f/\\t in \{[^}]*\} (?=\{)",
                          # subcaptions work only in something that calls itself a figure
                          r"\begin{minipage}{\textwidth}"
                          r"\expandafter\def\csname @captype\endcsname{figure}%s"
                          r"\end{minipage}")
        return re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}\n?",
                      lambda m: self.picture(m[0]), text, flags=re.S)

    def whole(self, text, pattern, frame="%s"):
        """One picture from a command and the group after it."""
        out, at = [], 0
        while m := re.compile(pattern).search(text, at):
            _, end = braces(text, m.end())
            out += [text[at:m.start()], self.picture(
                frame.replace("%s", text[m.start():end]) + "%\n")]
            at = end
        return "".join(out) + text[at:]

    def picture(self, latex):
        n = self.pictures.add(latex)
        return f"\n\n\\includegraphics{{img/{n}.png}}\n\n"

    def formula(self, m):
        if "pmatrix" in m[1]:
            return self.picture(r"$\displaystyle " + m[1].strip() + "$\n")
        return "$" + simple_formula(m[1]) + "$"

    def acronym(self, m):
        command, key = m[1], m[2]
        short, long = self.acronyms[key]
        end = "s" if command == "glspl" else ""
        if command == "glsreset":
            self.known.discard(key)
            return ""
        if command == "glsunset":
            self.known.add(key)
            return ""
        self.used.add(key)
        if command == "acrshort":
            return short
        if command == "acrfull":
            return f"{long} ({short})"
        if key in self.known:
            return short + end
        self.known.add(key)
        if command == "Gls":
            long = long[0].upper() + long[1:]
        return f"{long}{end} ({short}{end})"

    @staticmethod
    def tables(text):
        """Plain columns, and one line under the header instead of two."""
        text = re.sub(r"\\begin\{tabularx\}\{[^}]*\}", r"\\begin{tabular}", text)
        text = text.replace(r"\end{tabularx}", r"\end{tabular}")
        out, at = [], 0
        for m in re.finditer(r"\\begin\{tabular\}(?=\{)", text):
            spec, end = braces(text, m.end())
            spec = re.sub(r">\{[^{}]*\}", lambda a: "R" if "raggedleft" in a[0]
                          else "C" if "centering" in a[0] else "", spec)
            spec = re.sub(r"p\{[^}]*\}", "l", spec)
            spec = spec.replace("X", "l").replace("Rl", "r").replace("Cl", "c")
            if not re.fullmatch(r"[lrc]+", spec):
                fail("a table has columns that are not known: " + spec)
            out += [text[at:m.start()], r"\begin{tabular}{" + spec + "}"]
            at = end
        text = "".join(out) + text[at:]
        return re.sub(r"\\hline\s*\\hline", r"\\hline", text)

    def floats(self, text):
        """A box with the caption on top, as in the PDF."""
        def caption(kind, title, label):
            number = self.labels.get(label) or fail("unknown label " + label)
            return (f"\\label{{{label}}}\\textbf{{{self.KINDS[kind]}~{number}:}} "
                    f"{title.strip()}\n\n")

        def box(m):
            kind, body = m[1], m[2]
            start = body.index(r"\caption") + len(r"\caption")
            title, end = braces(body, start)
            label = re.search(r"\\label\{([^}]*)\}", body[end:])
            # A few figures have the caption under the drawing
            rest = (body[:body.index(r"\caption")] + "\n"
                    + body[end:].replace(label[0], "", 1))
            return (f"\n\\begin{{{kind}box}}\n" + caption(kind, title, label[1])
                    + rest.strip() + f"\n\\end{{{kind}box}}\n")

        text = re.sub(r"\\begin\{(figure|table|listing)\}(?:\[\w+\])?(.*?)"
                      r"\\end\{\1\}", box, text, flags=re.S)
        out, at = [], 0
        for m in re.finditer(r"\\captionof\{listing\}(?=\{)", text):
            title, end = braces(text, m.end())
            rest = re.compile(r"\s*\\label\{([^}]*)\}\s*(\\begin\{verbatim\}.*?"
                              r"\\end\{verbatim\})", re.S).match(text, end)
            if not rest:
                fail("a long listing without label or code: " + title)
            out += [text[at:m.start()], "\n\\begin{listingbox}\n",
                    caption("listing", title, rest[1]), rest[2],
                    "\n\\end{listingbox}\n"]
            at = rest.end()
        return "".join(out) + text[at:]

    def headings(self, text, name, appendix):
        """Writes the number into each heading, and compares it with the PDF.

        A chapter is a \\section in the PDF (class article), and a \\chapter here."""
        levels = {"section": "chapter", "subsection": "section",
                  "subsubsection": "subsection", "paragraph": "subsubsection",
                  "subparagraph": "paragraph"}
        counters, chapter = [0, 0], None

        def heading(m):
            nonlocal chapter
            level, star = levels[m[1]], m[2]
            title, end = braces(m.string, m.end())
            label = re.compile(r"\s*\\label\{([^}]*)\}").match(m.string, end)
            if level == "chapter" and not star:
                if appendix:
                    self.appendix_number += 1
                    chapter = chr(64 + self.appendix_number)
                    prefix = f"Appendix {chapter}. "
                else:
                    self.chapter_number += 1
                    chapter = str(self.chapter_number)
                    prefix = f"{chapter}. "
                number = chapter
            elif star or level in ("subsubsection", "paragraph"):
                number = prefix = ""
            else:
                if level == "section":
                    counters[:] = [counters[0] + 1, 0]
                    number = f"{chapter}.{counters[0]}"
                else:
                    counters[1] += 1
                    number = f"{chapter}.{counters[0]}.{counters[1]}"
                prefix = number + " "
            if label and self.labels.get(label[1]) != number:
                fail(f"{name}: {label[1]} is {self.labels.get(label[1])} in the PDF, "
                     f"but {number} here")
            tail = label[0].strip() if label else ""
            return f"\\{level}{{{prefix}{title}}}{tail}", label.end() if label else end

        out, at = [], 0
        for m in re.finditer(r"\\((?:sub){0,2}section|(?:sub)?paragraph)(\*?)(?=\{)",
                             text):
            new, end = heading(m)
            out += [text[at:m.start()], new, "\n\n" if "paragraph" in m[1] else ""]
            at = end
        return "".join(out) + text[at:]

    def reference(self, m):
        number = self.labels.get(m[2]) or fail("unknown label " + m[2])
        word = m[1] + "~" if m[1] else ""
        return f"\\hyperref[{m[2]}]{{{word}{number}}}"

    def acronym_list(self):
        rows = sorted((self.acronyms[k] for k in self.used), key=lambda r: r[0].lower())
        return "\\chapter{Acronyms}\n\n\\begin{description}\n" + "\n".join(
            f"\\item[{short}] {long}" for short, long in rows) + "\n\\end{description}\n"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "code").mkdir(parents=True)
    labels, aux = read_labels()
    book = Converter(labels, read_acronyms())
    chapters = [book.chapter(*c) for c in read_sources()]
    text = book.acronym_list() + "\n" + "\n\n".join(chapters)
    (OUT / "book.tex").write_text(text, "utf-8")

    book.pictures.draw(aux)
    run(["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m", "-r180",
         "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4", "-dFirstPage=1", "-dLastPage=1",
         f"-sOutputFile={OUT}/cover.png", "main.pdf"])
    (OUT / "highlight.css").write_text(FORMATTER.get_style_defs("pre.code"), "utf-8")

    title = (ROOT / "preamble/title.tex").read_text("utf-8")
    author = re.search(r"\\author\{(\w+), ([^\\\n]*(?:\\'\w[^\\\n]*)?)", title)
    first = re.sub(r"\\'(\w)", lambda m: m[1] + "\u0301", author[2])
    version = os.environ.get("BOOK_VERSION", "")
    meta = {
        "title": "Java Security",
        "subtitle": "Study Notes, Volume 1",
        "author": f"{first} {author[1]}",
        "date": datetime.date.today().isoformat(),
        "lang": "en-GB",
        "rights": "CC BY-NC 4.0. " + ("Version " + version if version else "Draft"),
        "identifier": "https://github.com/bytemania/java-security-notes",
        "toc-title": "Contents",
    }
    (OUT / "metadata.yaml").write_text(json.dumps(meta, ensure_ascii=False), "utf-8")
    print(f"_ebook: {len(chapters)} chapters, {book.listings} listings, "
          f"{len(book.pictures.pages)} pictures, {len(book.used)} acronyms")


if __name__ == "__main__":
    main()
