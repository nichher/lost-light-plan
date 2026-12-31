#!/usr/bin/env python3
"""Outside check for CODE_SHA256, run BEFORE any listed file is imported.

This file lives OUTSIDE the checked folder and is NOT named in CODE_SHA256.
It imports only the standard library, hashes CODE_SHA256 against an anchor
given on its own command line (copied by the operator from the public freeze
entry's code_sha256, never read from inside the folder), hashes every file
named in CODE_SHA256, and only then replaces itself (os.execve) with a fresh
interpreter running the target. On any difference it exits nonzero and
nothing is executed.

Usage:
  python3 -E -s -B launcher.py --code-sha256 HEX64 --root FOLDER \
      --require hide.py,freezevalues.py,seal.py,settings.py,drand_check.py,limit.py \
      -- hide.py [args...]
"""
import hashlib, os, re, stat, sys

def refuse(msg):
    sys.stderr.write("launcher: REFUSED: " + msg + "\n"); sys.exit(1)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def main(argv):
    # ---- parse our own arguments; everything after "--" is the target ----
    anchor = root = None; required = []
    i = 0
    while i < len(argv) and argv[i] != "--":
        if argv[i] == "--code-sha256" and i + 1 < len(argv):
            anchor = argv[i + 1]; i += 2
        elif argv[i] == "--root" and i + 1 < len(argv):
            root = argv[i + 1]; i += 2
        elif argv[i] == "--require" and i + 1 < len(argv):
            required = argv[i + 1].split(",") if argv[i + 1] else []; i += 2
        else:
            refuse("unknown or incomplete option: " + argv[i])
    if i >= len(argv) or i + 1 >= len(argv):
        refuse("no target after --")
    target, target_args = argv[i + 1], argv[i + 2:]
    if not anchor or not re.fullmatch(r"[0-9a-f]{64}", anchor):
        refuse("--code-sha256 must be 64 small hex (the freeze entry's code_sha256)")
    if not root:
        refuse("--root FOLDER is required")
    root = os.path.realpath(root)
    if not os.path.isdir(root):
        refuse("root is not a folder: " + root)
    # The launcher must not be inside the folder it checks, and the target
    # is named relative to the root, with no escape.
    me = os.path.realpath(__file__)
    if me == root or me.startswith(root + os.sep):
        refuse("launcher is inside the checked folder; keep it outside")
    if os.path.isabs(target) or "\\" in target or \
       any(p in ("", ".", "..") for p in target.split("/")):
        refuse("target must be a plain name inside the folder: " + target)

    # ---- CODE_SHA256 itself: regular file, no link, anchored from outside ----
    list_path = os.path.join(root, "CODE_SHA256")
    try:
        st = os.lstat(list_path)
    except OSError as e:
        refuse("cannot stat CODE_SHA256: " + str(e))
    if not stat.S_ISREG(st.st_mode):
        refuse("CODE_SHA256 is not a regular file (link or special file)")
    if sha256_file(list_path) != anchor:
        refuse("CODE_SHA256 hash differs from --code-sha256 anchor")
    with open(list_path, "rb") as f:
        raw = f.read()
    if not raw or not raw.endswith(b"\n") or b"\r" in raw:
        refuse("CODE_SHA256 must be non-empty, line-feed ended, no carriage returns")

    # ---- every named file: one form, byte order, no duplicate, no link,
    #      no path outside the folder, regular file, hash must match ----
    seen = []
    for line in raw[:-1].split(b"\n"):
        m = re.fullmatch(rb"([0-9a-f]{64})  ([^ \t][^\t]*[^ \t]|[^ \t])", line)
        if not m:
            refuse("CODE_SHA256 line not in the one form: " + repr(line[:80]))
        want, name_b = m[1].decode(), m[2]
        if name_b in seen:
            refuse("name stands twice in CODE_SHA256: " + name_b.decode("utf-8", "replace"))
        if seen and name_b < seen[-1]:
            refuse("CODE_SHA256 names out of byte order at: " + name_b.decode("utf-8", "replace"))
        seen.append(name_b)
        name = name_b.decode("utf-8", "surrogateescape")
        if os.path.isabs(name) or "\\" in name or \
           any(p in ("", ".", "..") for p in name.split("/")):
            refuse("name points outside the folder: " + name)
        path = root
        for part in name.split("/"):
            path = os.path.join(path, part)
            try:
                st = os.lstat(path)
            except OSError:
                refuse("named file missing: " + name)
            if stat.S_ISLNK(st.st_mode):
                refuse("named file is a link: " + name)
        if not stat.S_ISREG(st.st_mode):
            refuse("named file is not a regular file: " + name)
        if sha256_file(path) != want:
            refuse("file differs from CODE_SHA256: " + name)

    names = {n.decode("utf-8", "surrogateescape") for n in seen}
    for r in required:
        if r not in names:
            refuse("required program not named in CODE_SHA256: " + r)
    if target not in names:
        refuse("target not named in CODE_SHA256: " + target)
    # A stale/forged __pycache__ could be loaded instead of the checked
    # source; -B stops writing, this stops reading an old one.
    for dirpath, dirnames, filenames in os.walk(root):
        if "__pycache__" in dirnames or any(fn.endswith((".pyc", ".pyo")) for fn in filenames):
            refuse("bytecode cache present under the folder; delete it and re-run")

    # ---- all checks passed: fresh interpreter, scrubbed environment ----
    # -E ignores PYTHON* variables, -s drops the user site folder
    # (usercustomize), -B writes no bytecode. (-I is NOT used: it also
    # drops the script's own folder from sys.path, so hide.py could not
    # import the checked seal.py/settings.py/... next to it.)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("PYTHON") and k not in
           ("LD_PRELOAD", "LD_LIBRARY_PATH", "LD_AUDIT", "DYLD_INSERT_LIBRARIES")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.stderr.write("launcher: CODE_SHA256 and %d named files match the anchor; starting %s\n"
                     % (len(seen), target))
    os.chdir(root)
    os.execve(sys.executable,
              [sys.executable, "-E", "-s", "-B",
               os.path.join(root, target)] + target_args, env)

if __name__ == "__main__":
    main(sys.argv[1:])
