# second-model-review-check

A second AI model reviewed the first one's work and said PASS. This repository answers one question: may you use that PASS?

## The problem

A review by a second model is a good idea. But a long answer arrives as a stream. It can stop early, come twice, or lose its end, and the tool that ran it may still report success. In one week of heavy use I logged seven failed review runs. Every one of them ended with exit status 0.

A cut-off answer that begins with "PASS" is not a pass.

## Six checks before a PASS counts

1. **Complete?** The answer ends with a fixed marker. No marker, no answer.
2. **Well formed?** One JSON object with fixed fields. Nobody repairs a broken answer by hand.
3. **What did it read?** The packet is frozen, and the answer names every file it read, with its hash. A pass on one file is a pass on one file.
4. **Independent?** The reviewer did not write the change and does not see the author's reasoning.
5. **What if it fails?** Decided before it happens: a failed run is logged, run again on the same packet a fixed number of times, and never counted as a pass.
6. **Who reconciles?** Every finding gets an answer: fixed, rejected with a reason, or open. You decide, not the model.

The tool checks 1 to 3. Checks 4 to 6 are yours.

## Try it in one minute

Python 3.9 or newer, no other packages.

```
python3 tools/check_review.py examples/packet examples/answers/complete.txt
python3 tools/check_review.py examples/packet examples/answers/cut-off.txt
python3 tools/check_review.py examples/packet examples/answers/one-file-of-three.txt
```

Only the first one is usable. Files that the computer makes by itself in the packet (`__pycache__/*.pyc`, `.pytest_cache`, `.DS_Store`) are not counted, and the tool names them. Exit code 0 means that the verdict may be used, 1 means that it may not. The tool never says that the code is good. It says that the answer is whole and what it covers.

## What is in this repository

| Path | What it is |
|---|---|
| `skills/second-model-review-check/SKILL.md` | The method as a skill for an AI assistant |
| `templates/review-prompt.md` | The prompt for the reviewer, with the answer format and the end marker |
| `templates/failure-log.tsv` | A log for failed runs |
| `tools/check_review.py` | Checks one answer against the frozen packet |
| `examples/packet`, `examples/answers` | A small packet and ten answers: two that may be used, eight that may not |
| `examples/planted` | The same packet with one planted mistake that the tests do not see |
| `templates/planted-mistake.md` | How to find out whether a reviewer is bluffing |
| `tests/` | `python3 -m unittest discover tests` |

It works with any two models. No vendor is assumed.

## Install the skill

Copy `skills/second-model-review-check` into the skills directory your assistant reads. For Claude Code that is `~/.claude/skills/` for all your projects, or `.claude/skills/` inside one project.

## Limits

- A complete answer can still be wrong. The reviewer is a model too.
- A model can claim that it read a file. The hash shows that it was given the file and could copy its hash, not that it understood it. For that, plant a mistake now and then: `templates/planted-mistake.md`.
- A failed run costs a full rerun.

## Where it comes from

The method comes from the day-to-day work of building a high-reliability system with AI coding agents, where a second model reviews the first. The files here were written new for this repository, and the examples are made up.

## Who wrote it

Thomas Lee, United Kingdom, with the help of AI tools. The video about this project: [7 AI Code Reviews Failed. Every One Said "Success"](https://www.youtube.com/watch?v=kEOFxozIJPk). More videos on YouTube: [@tomforce](https://www.youtube.com/@tomforce). More small tools from the same work: [github.com/tforcepower](https://github.com/tforcepower?tab=repositories).

## Licence

MIT. See [LICENSE](LICENSE).
