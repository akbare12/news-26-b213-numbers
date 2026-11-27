# main.py — make.fun news-image-20261126 entry runner (b213, silverstorm).
#
# Stdlib-only on purpose: the grader runs this in a bare environment with
# no third-party packages installed, so importing PIL or numpy here would
# fail the run. The picture itself is rendered at build time by gen.py
# (which uses PIL) and committed to the repo as entry.png; this script
# only copies that committed file into the grader's output directory.
#
# SPDX-License-Identifier: MIT

import os
import shutil


def main():
    # The grader sets MAKEFUN_OUTPUT_DIR; fall back to a local "out" dir
    # so the same command also works for a manual local check.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    # Source lives next to this script, inside the (read-only) repo copy.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    # Create the output directory if the grader has not made it yet.
    # NOTE: never chmod the output directory itself; only the file below.
    os.makedirs(out_dir, exist_ok=True)
    # Plain copy: shutil.copyfile keeps the destination readable (0644
    # under a normal umask) so a different user can read the output.
    # Do NOT use tempfile.mkstemp + os.replace here: mkstemp creates
    # mode 0600 files that the scorer cannot read. A plain copy also
    # keeps the run deterministic: same input bytes, same output bytes.
    shutil.copyfile(src, dst)
    # Guarantee the output file is world-readable regardless of umask.
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
