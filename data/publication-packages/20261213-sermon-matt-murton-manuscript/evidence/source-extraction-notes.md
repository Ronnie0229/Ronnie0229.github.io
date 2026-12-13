# Source extraction notes

- PDF text layer is Chinese; no English translation step is applicable.
- Pages 1–5 contain extractable Chinese text; page 6 is a visually inspected blank trailing page.
- The first English-only extraction candidate (261 characters) was rejected as a language-mismatched artifact; the complete Chinese text layer (8,767 raw characters) is the source basis.
- source-extraction-full.txt retains title and section labels; source-extraction.txt is the semantic body denominator, with title/section labels separately bound in structure-audit.json.
- Bullet glyphs and PDF soft-wrap spacing were normalized as layout only; all 178 semantic source records are accounted for in the final coverage PASS.
- Speaker notes, optional examples, prayer, response invitation, ending and Next Base Card content remain in the candidate.
