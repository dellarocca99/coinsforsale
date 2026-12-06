#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
siguiente_paso.py - Drives the execution of _plan.json one step at a time.

    python siguiente_paso.py --ver 1      # show step 1
    python siguiente_paso.py --hecho 3    # record step 3 as published, show step 4

--hecho writes every destination of the step into _posted.json with today's
date BEFORE printing the next step. Recording step by step, not at the end, is
what let the 10-09 batch resume exactly where it stopped after two pauses.

Output is compact on purpose: URL, groups to tick, the text as a JSON string
(escapes preserved, ready to type) and the photo paths.
"""

import io
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN_PATH = os.path.join(HERE, "_plan.json")
POSTED_PATH = os.path.join(HERE, "_posted.json")


def main():
    args = sys.argv[1:]
    with io.open(PLAN_PATH, encoding="utf-8") as f:
        pasos = json.load(f)["pasos"]

    if "--hecho" in args:
        k = int(args[args.index("--hecho") + 1])
        paso = pasos[k - 1]
        posted = {}
        if os.path.exists(POSTED_PATH):
            with io.open(POSTED_PATH, encoding="utf-8") as f:
                posted = json.load(f)
        hoy = datetime.now().strftime("%Y-%m-%d")
        for g in paso["destinos"]:
            posted.setdefault(g, {})[str(paso["idx"])] = hoy
        with io.open(POSTED_PATH, "w", encoding="utf-8") as f:
            json.dump(posted, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("REGISTRADO paso %d: %s -> %s"
              % (k, paso["moneda"], ", ".join(paso["destinos"])))
        siguiente = k + 1
    elif "--ver" in args:
        siguiente = int(args[args.index("--ver") + 1])
    else:
        siguiente = 1

    if siguiente > len(pasos):
        print("FIN: no quedan pasos.")
        return

    paso = pasos[siguiente - 1]
    print("PASO %d/%d | %s | base: %s"
          % (siguiente, len(pasos), paso["moneda"], paso["destinos_nombres"][0]))
    print("URL", paso["url"])
    print("AGREGAR", json.dumps(paso.get("agregar", []), ensure_ascii=False))
    print("TEXTO", json.dumps(paso["texto"], ensure_ascii=False))
    print("FOTOS", json.dumps(paso["fotos"], ensure_ascii=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    main()
