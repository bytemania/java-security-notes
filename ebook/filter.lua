-- Puts the listings and pictures of prepare.py into the book (used by pandoc).

local function read(path)
  local file = assert(io.open("_ebook/" .. path, "r"))
  local text = file:read("a")
  file:close()
  return text
end

local widths = pandoc.json.decode(read("widths.json"))

function CodeBlock(block)
  local number = block.text:match("^@@LISTING (%d+)@@$")
  if number then
    return pandoc.RawBlock("html", read("code/" .. number .. ".html"))
  end
end

-- As wide as in the PDF, measured in letters, but never wider than the screen
function Image(image)
  local name = image.src:match("img/(%d+%.png)$")
  if name then
    image.attributes = { style = "width: " .. widths[name] .. "em" }
    image.classes = { "drawing" }
    image.caption = { pandoc.Str("Formula") }
    return image
  end
end

-- Small formulas become plain letters with <em>, <sup> and <sub>. MathML would show
-- its LaTeX source in a MOBI. The large formulas are pictures already.
function Math(math)
  local source = math.text:gsub("\\,", "\u{202f}"):gsub("\\%%", "%%")
  local doc = pandoc.Pandoc({ pandoc.Plain({ pandoc.Math("InlineMath", source) }) })
  local text = pandoc.write(doc, "html", { html_math_method = "plain", wrap_text = "none" })
  text = text:gsub('^<span class="math inline">(.*)</span>%s*$', "%1")
  text = text:gsub("</em><em>", "")                -- a word, not single letters
  if text:find("\\") or text:find("%$") then
    error("this formula is too complex for the e-book: " .. math.text)
  end
  return pandoc.RawInline("html", text)
end

-- The caption of a figure is also the text for readers who cannot see the picture
function Div(div)
  if div.classes:includes("figurebox") then
    local caption = pandoc.utils.stringify(div.content[1])
    return div:walk({ Image = function(image)
      image.caption = { pandoc.Str(caption) }
      return image
    end })
  end
end

return { { CodeBlock = CodeBlock, Image = Image, Math = Math }, { Div = Div } }
