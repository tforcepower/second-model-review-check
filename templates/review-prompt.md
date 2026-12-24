# Prompt for the reviewing model

Fill in the three places in capitals. Send it with the frozen files and nothing else: not the author's explanation, not the chat.

---

You review a change that you did not write. You get the request and the files, and nothing about why the author thinks they are right.

Questions:
1. Does the change do what the request authorises, and nothing more?
2. What could go wrong and nobody would notice?
3. YOUR OWN QUESTION

Rules:
- Judge only what is in the files. If you need a file that is not here, name it in `files_not_read`.
- Every finding names the file, what is wrong, and what happens if it stays.
- BLOCKING: something wrong could pass unnoticed. PASS_WITH_NOTES: findings, but none of that kind. PASS: no finding.
- Answer with one JSON object and then the end marker. No text before it, none after it.

```
{
  "verdict": "PASS | PASS_WITH_NOTES | BLOCKING",
  "findings": [{"id": "F1", "file": "path", "what": "...", "why": "..."}],
  "files_read": {"path": "the SHA-256 given for that file in the list below"},
  "files_not_read": ["path"]
}
<<END-OF-REVIEW>>
```

Files and their SHA-256:

LIST FROM: find PACKET -type f -exec sha256sum {} +

CONTENT OF EACH FILE, WITH ITS PATH ABOVE IT
