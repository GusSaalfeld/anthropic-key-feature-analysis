# Anthropic corpus: steps from web page to text

## Step 1: clean_html.py

- a. The clean_html script extracts the article from the page's html file.
- b. Keep the article head and body, throw out everything else.
- c. Within the article head and body, delete:
  - i. Table of contents
  - ii. The side panel (including related topics)
  - iii. Buttons, tab strips, code-block header bars and "Read more" containers
- d. Remove hidden-visibility styling, so that content the page hides by default is kept.

## Steps 2 & 3: to_txt.py

The to_txt.py script transforms the article from an html file into a txt file, ready for analysis. This happens in
two steps:

- e. **Step 2:** To_txt.py extracts the text from the article using BeautifulSoup as a parser:
  - i. The following elements are removed during extraction:
    - 1. Header details, media (images, videos), figures (note: the captions are kept), footnote markers, code and
      preformatted blocks, and reference sections.
  - ii. Line breaks are inserted around block elements, such as paragraphs, list items, headings. The line breaks
    keep elements on separate lines when the text is extracted.
- f. **Step 3:** To_txt.py uses line rules on the extracted text to:
  - i. Convert characters to ASCII. MAT requires plain ASCII text.
  - ii. Join split titles.
  - iii. Drop the following content:
    - 1. lines without any letters
    - 2. lines repeated back-to-back
    - 3. Table and chart fragments: a run of 3 or more short lines (≤ 4 words) without sentence punctuation
      (a full stop, question mark, exclamation mark or colon)
    - 4. Link lines ("Read the paper", "View the report")
    - 5. author bylines and "*equal contribution" lines in the first five lines
    - 6. "Originally published…" lines
    - 7. Drop the duplicate French translation of one bilingual article.

## Step 4: extraction audit

We ran an extraction audit that logs every line each rule removed from the 110 articles, and confirms that rerunning
the rules reproduces the analysed texts exactly.
