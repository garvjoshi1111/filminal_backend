import math

PRE_PROD_SIGNALS: list[tuple[str, float]] = [
    ("pre-production", 1.0),
    ("pre-prod", 1.0),
    ("in development", 0.85),
    ("greenlit", 0.85),
    ("greenlighted", 0.85),
    ("casting call", 0.9),
    ("open casting", 0.9),
    ("audition", 0.85),
    ("attached to direct", 0.8),
    ("attached to star", 0.75),
    ("set to direct", 0.8),
    ("set to star", 0.75),
    ("location scout", 0.8),
    ("scouting locations", 0.8),
    ("hiring crew", 0.8),
    ("seeking crew", 0.8),
    ("crew hiring", 0.8),
    ("production designer", 0.7),
    ("script development", 0.7),
    ("screenplay in development", 0.75),
    ("budget approved", 0.75),
    ("production deal", 0.7),
    ("slated to begin", 0.8),
    ("scheduled to shoot", 0.8),
    ("start of principal photography", 0.85),
    ("begins production", 0.85),
    ("seeking lead", 0.75),
    ("looking for cast", 0.75),
]

NON_PRE_PROD_SIGNALS: list[tuple[str, float]] = [
    ("wrapped", -1.0),
    ("wrap party", -1.0),
    ("post-production", -1.0),
    ("in post", -1.0),
    ("currently in post", -1.0),
    ("editing", -0.8),
    ("visual effects", -0.6),
    ("sound mix", -0.7),
    ("color grade", -0.7),
    ("now playing", -1.0),
    ("in theaters", -1.0),
    ("released", -0.9),
    ("box office", -0.9),
    ("theatrical release", -1.0),
    ("streaming now", -0.9),
    ("available on", -0.7),
    ("world premiere", -0.9),
    ("premiere", -0.7),
    ("currently filming", -0.75),
    ("filming underway", -0.8),
    ("on set", -0.65),
    ("principal photography underway", -0.85),
    ("production wrapping", -0.9),
]

UNCERTAIN_LOW = 0.38
UNCERTAIN_HIGH = 0.62


def run(text: str) -> dict:
    lower = text.lower()
    matched_pre: list[str] = []
    matched_neg: list[str] = []
    raw = 0.0

    for phrase, weight in PRE_PROD_SIGNALS:
        if phrase in lower:
            raw += weight
            matched_pre.append(phrase)

    for phrase, weight in NON_PRE_PROD_SIGNALS:
        if phrase in lower:
            raw += weight
            matched_neg.append(phrase)

    signals = matched_pre + [f"~{s}" for s in matched_neg]
    confidence = round(_sigmoid(raw * 1.5), 3)
    is_pre = confidence > 0.5
    uncertain = not signals or (UNCERTAIN_LOW < confidence < UNCERTAIN_HIGH)

    return {
        "stage": "pre-production" if is_pre else ("post-production" if confidence < 0.25 else "production"),
        "is_pre_production": is_pre,
        "confidence_score": confidence,
        "signals": signals,
        "method": "uncertain" if uncertain else "heuristic",
        "production_name": None,
    }


def _sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))
