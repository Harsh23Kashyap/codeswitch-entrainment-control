import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

ENG = ["the", "and", "yeah", "okay", "you", "know", "um", "uh", "right", "so"]
SPA = ["que", "pero", "sí", "pues", "la", "el", "claro", "eh", "no", "y"]


def write_cha(path, a, b, seed, n_utts=40):
    """Synthetic two-speaker CHAT file with one code-switched utterance per speaker."""
    rng = random.Random(seed)
    lines = ["@UTF8", "@Begin", f"@Participants:\t{a} Ann Speaker, {b} Bob Speaker, OSE Other Speaker"]
    for i in range(n_utts):
        spk = a if i % 2 == 0 else b
        words = [rng.choice(ENG) for _ in range(5)]
        if i < 2:
            words.append(rng.choice(SPA) + "@s:spa")
        lines.append(f"*{spk}:\t" + " ".join(words) + " .")
    lines.append("*OSE:\tignored words here .")
    lines.append("@End")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
