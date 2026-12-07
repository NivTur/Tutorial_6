---
name: glossary-check
description: Check a file against GLOSSARY.md and list every _Avoid_ word it uses. Use when I ask to check or review the wording of a file against the glossary or our terms. Not for adding or changing terms, and not for code or tests.
---

# Check a file against the glossary

1. Read `GLOSSARY.md`. For each term, note its `_Avoid_` words.
2. Read the file the user named. If they named none, ask which file.
3. Find every `_Avoid_` word in that file.
4. Reply with ONE table and nothing before it:

   | line | found | use instead |

5. Under the table, one line: `<n> words to fix in <file>.`

Do not edit, create or delete any file.
