#!/usr/bin/env python3
"""check_review.py PACKET_FOLDER ANSWER_FILE

May this review answer be used? It must be one whole answer (end marker last, once), one JSON object with the fixed
fields, and it must name every file of the packet either as read, with the right SHA-256, or as not read.
Exit code 0: the verdict may be used, for the files listed. Exit code 1: it may not. The tool never judges the code.
"""
import hashlib
import json
import os
import sys

END = "<<END-OF-REVIEW>>"
VERDICTS = ("PASS", "PASS_WITH_NOTES", "BLOCKING")
FIELDS = {"verdict": str, "findings": list, "files_read": dict, "files_not_read": list}


def made_by_the_computer(path):
    """Files that nobody wrote: compiled Python, the cache of pytest, the folder notes of macOS. Everything else counts,
    also a hidden file, and also a file that somebody put into __pycache__ by hand."""
    parts = path.split("/")
    return parts[-1] == ".DS_Store" or ".pytest_cache" in parts[:-1] \
        or "__pycache__" in parts[:-1] and parts[-1].endswith((".pyc", ".pyo"))


def packet(folder, left_out=None):
    """The files of the packet with their SHA-256. left_out, a list, takes the names of the files that are not counted."""
    found = {}
    for base, _, names in os.walk(folder):
        for name in names:
            path = os.path.join(base, name)
            short = os.path.relpath(path, folder).replace(os.sep, "/")
            if made_by_the_computer(short):
                if left_out is not None:
                    left_out.append(short)
                continue
            with open(path, "rb") as f:
                found[short] = hashlib.sha256(f.read()).hexdigest()
    return found


def one_object(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("a field stands twice")
    return dict(pairs)


def problems(files, raw):
    """(list of problems, the answer or None)"""
    if raw.count(END) == 0:
        return ["the end marker is missing: the answer was cut off"], None
    if raw.count(END) > 1:
        return ["the end marker stands more than once: two answers in one stream"], None
    body, rest = raw.split(END)
    if rest.strip():
        return ["there is text behind the end marker"], None
    try:
        answer = json.loads(body, object_pairs_hook=one_object)
    except ValueError as e:
        return [f"not one JSON object: {e}"], None
    if not isinstance(answer, dict):
        return ["not one JSON object"], None
    bad = [f"field {k} is missing or has the wrong type" for k, t in FIELDS.items() if not isinstance(answer.get(k), t)]
    if bad:
        return bad, None
    if answer["verdict"] not in VERDICTS:
        bad.append(f"unknown verdict {answer['verdict']!r}")
    if answer["verdict"] == "PASS" and answer["findings"]:
        bad.append("PASS, but there are findings")
    if answer["verdict"] == "BLOCKING" and not answer["findings"]:
        bad.append("BLOCKING, but there is no finding")
    for name, value in answer["files_read"].items():
        if name not in files:
            bad.append(f"says it read {name}, which is not in the packet")
        elif value != files[name]:
            bad.append(f"the hash of {name} is not the one of the packet")
    named = set(answer["files_read"]) | {str(x) for x in answer["files_not_read"]}
    bad += [f"says nothing about {name}" for name in sorted(set(files) - named)]
    if not answer["files_read"]:
        bad.append("no file was read")
    return bad, answer


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    left_out = []
    try:
        files = packet(argv[0], left_out)
        with open(argv[1], encoding="utf-8") as f:
            raw = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"NOT USABLE: {e}")
        return 1
    if left_out:
        print(f"Not counted, made by the computer: {', '.join(sorted(left_out))}")
    if not files:
        print("NOT USABLE: the packet is empty")
        return 1
    bad, answer = problems(files, raw)
    if bad:
        print("NOT USABLE")
        for line in bad:
            print("  - " + line)
        return 1
    read = sorted(answer["files_read"])
    whole = len(read) == len(files) or answer["verdict"] == "BLOCKING"
    print(f"{'USABLE' if whole else 'NOT USABLE AS A PASS'}: {answer['verdict']}, findings {len(answer['findings'])}, for {len(read)} of {len(files)} files")
    for name in sorted(files):
        print(f"  {'read    ' if name in read else 'NOT READ'}  {name}")
    if len(read) < len(files):
        print("The verdict covers only the files that were read.")
    return 0 if whole else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
