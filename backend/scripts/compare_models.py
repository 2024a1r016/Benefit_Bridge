"""Compare embedding models on the real schemes. Changes nothing."""
from sentence_transformers import SentenceTransformer, util
from sqlalchemy import select

from app.ai.embeddings import scheme_text
from app.db.session import SessionLocal
from app.models import Scheme

# (label, query, acceptable slug fragments; empty = should NOT match anything)
CASES = [
    ("EN unemployed youth", "help for unemployed young people", ("pmkvy", "ddu-gky", "national-career", "apprentice")),
    ("HI unemployed youth", "बेरोजगार युवाओं के लिए मदद", ("pmkvy", "ddu-gky", "national-career", "apprentice")),
    ("EN farmers money", "money for farmers", ("kisan", "fasal", "kusum")),
    ("HI farmers money", "किसानों के लिए पैसे", ("kisan", "fasal", "kusum")),
    ("EN old age pension", "pension for old age", ("nsap", "atal", "old-age", "shram", "maandhan")),
    ("HI old age pension", "बुजुर्गों के लिए पेंशन", ("nsap", "atal", "old-age", "shram", "maandhan")),
    ("EN health insurance", "health insurance for poor families", ("pmjay", "sehat", "himayat")),
    ("HI health insurance", "गरीब परिवारों के लिए स्वास्थ्य बीमा", ("pmjay", "sehat")),
    ("UR farmers help", "کسانوں کے لیے مدد", ("kisan", "fasal", "kusum")),
    ("EN scholarship", "scholarship for students", ("scholarship", "yasasvi", "pmsss", "post-matric")),
    ("NEG pizza EN", "best pizza in delhi", ()),
    ("NEG pizza HI", "दिल्ली में सबसे अच्छा पिज़्ज़ा", ()),
    ("NEG movie EN", "which movie to watch tonight", ()),
    ("NEG weather HI", "आज का मौसम कैसा है", ()),
]

MODELS = [
    ("current multilingual MiniLM", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "", ""),
    ("multilingual e5-small", "intfloat/multilingual-e5-small", "query: ", "passage: "),
    ("old English-only MiniLM", "sentence-transformers/all-MiniLM-L6-v2", "", ""),
]

with SessionLocal() as db:
    schemes = list(db.scalars(select(Scheme).where(Scheme.is_active.is_(True))).all())
slugs = [s.slug for s in schemes]
texts = [scheme_text(s) for s in schemes]

for label, name, qp, dp in MODELS:
    print(f"\n=== {label} ===")
    model = SentenceTransformer(name)
    docs = model.encode([dp + t for t in texts], normalize_embeddings=True)
    good = total = 0
    pos_scores, neg_scores = [], []
    for case, query, accept in CASES:
        q = model.encode(qp + query, normalize_embeddings=True)
        sc = util.cos_sim(q, docs)[0]
        i = int(sc.argmax())
        score = float(sc[i])
        if accept:
            total += 1
            ok = any(a in slugs[i] for a in accept)
            good += ok
            if ok:
                pos_scores.append(score)
            print(f"{'OK ' if ok else 'BAD'} {case:22s} {score:.2f}  {slugs[i]}")
        else:
            neg_scores.append(score)
            print(f"    {case:22s} {score:.2f}  {slugs[i]}   (should be low)")
    lowest_ok = min(pos_scores) if pos_scores else 0
    highest_neg = max(neg_scores) if neg_scores else 0
    print(f"correct: {good} of {total}")
    print(f"lowest correct score {lowest_ok:.2f}, highest off-topic score {highest_neg:.2f}")
    print("clean cut-off possible" if lowest_ok > highest_neg else "NO clean cut-off (overlap)")
