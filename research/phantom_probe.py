"""PM1 development-only input contract. No model, filesystem output or network."""
import hashlib
import json
import random
import numpy as np
import phantom_memory as pm

TASK = ("Two white beads turn steadily through a covered gap. The strip at the "
        "top is a lamp. Views in order: start, turn, return. Follow the bead "
        "initially on the right. At return is it above or below its partner? "
        "Reply with exactly ABOVE, BELOW or UNSURE.")
MODES = ("film", "end", "reverse", "moments", "blank")


def packet(film, mode):
    """Only prompt and optionally a grayscale array cross the proposed boundary."""
    if mode == "blank":
        return TASK, None
    if mode == "moments":
        z = pm.features(film)
        return (TASK + " Coordinates increase right and down. Each view gives "
                "normalized (xx-yy,2xy) central moments, followed by one lamp bit. "
                + json.dumps(z.round(5).tolist())), None
    if mode not in MODES:
        raise ValueError("Unknown modality")
    panels = film.copy()
    if mode == "end":
        panels[:2] = 0
    if mode == "reverse":
        panels = panels[[1, 0, 2]]
    # Preserve the three equally sized panels and separate them with gray gutters.
    gutter = np.full((64, 4), 96, dtype=np.uint8)
    sheet = np.hstack((panels[0], gutter, panels[1], gutter, panels[2]))
    return TASK, sheet.repeat(3, 0).repeat(3, 1)


def probe(respond):
    """Score only eight training examples. Reversal keeps the original scoring key."""
    jobs = [(seed, d, light, mode) for seed in pm.PARTS["train"][:2]
            for d, light in pm.PAIRS for mode in MODES]
    random.Random(7326000).shuffle(jobs)
    counts = {mode: dict(correct=0, wrong=0, unsure=0, invalid=0) for mode in MODES}
    receipt = hashlib.sha256()
    for seed, d, light, mode in jobs:
        film = pm.present(pm.frames(pm.pose(seed)), d, light)
        text, image = packet(film, mode)
        receipt.update(text.encode())
        if image is not None:
            receipt.update(image.tobytes())
        answer = respond(text, image)
        key = "BELOW" if d > 0 else "ABOVE"
        if type(answer) is not str or answer.strip() not in ("ABOVE", "BELOW", "UNSURE"):
            result = "invalid"
        elif answer.strip() == "UNSURE":
            result = "unsure"
        else:
            result = "correct" if answer.strip() == key else "wrong"
        counts[mode][result] += 1
    return dict(packets=receipt.hexdigest(), counts=counts)


if __name__ == "__main__":
    print("Training fixtures only. Constant UNSURE stub, no model call.")
    print(json.dumps(probe(lambda prompt, sheet: "UNSURE"), sort_keys=True))
