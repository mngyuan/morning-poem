# Morning Poem

A daily sheet with one English poem and one Japanese poem (with ruby furigana, vocabulary and a hidden translation), published with GitHub Pages.

- `index.html` is the whole page. It loads `entries.json`.
- `entries.json` is built by Jekyll from every file in `_data/entries/`.
- Each morning a scheduled Claude task adds `_data/entries/YYYY-MM-DD.json` and pushes.

Japanese text uses `{漢字|かんじ}` for furigana, which the page renders as `<ruby>`.

Contemporary English poems appear as a short excerpt, a note and a link to the full poem. Only poems first published before 1929 are printed in full.

## Feedback and threads

- `feedback.md` is read by every run before it chooses poems. Add a dated line to steer the picks.
- An entry can carry `"thread": {"name", "n", "of", "prev"}` on `en` or `ja` when it continues a sequence from an earlier day. The page shows the thread and links back to the previous part.

## On this day and 黃曆

- `history`: `{"year", "text", "source", "url"}`, an on-this-day fact shown at the foot of the English column.
- `huangli` (shown at the top right, beside the date): the output of `python3 tools/huangli.py YYYY-MM-DD` (install `tools/requirements.txt` first). The 宜/忌 terms come from lunar_python, with readings and meanings from `tools/huangli_glossary.json`.
