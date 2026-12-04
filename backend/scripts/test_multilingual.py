"""Compare the current English-only model with a multilingual one on Hindi and
Urdu queries. Changes nothing in the database."""
from sentence_transformers import SentenceTransformer, util

SCHEMES = {
    "PMKVY (skill training for unemployed youth)": "Short-term skill training with certification for unemployed youth and young jobseekers.",
    "PM-KISAN (farmer income support)": "Income support for eligible farmer families, paid in instalments directly to bank accounts.",
    "NSAP (old age pension)": "Central pension support for elderly people from below-poverty-line households.",
    "AB PM-JAY (health insurance)": "Cashless hospital cover for eligible families at empanelled hospitals.",
    "National Scholarship Portal": "One portal for many scholarships for school and college students.",
}

QUERIES = [
    ("Hindi: help for unemployed youth", "बेरोजगार युवाओं के लिए मदद", "PMKVY"),
    ("Hindi: money for farmers", "किसानों के लिए पैसे", "PM-KISAN"),
    ("Hindi: pension for the elderly", "बुजुर्गों के लिए पेंशन", "NSAP"),
    ("Hindi: health insurance for poor families", "गरीब परिवारों के लिए स्वास्थ्य बीमा", "AB PM-JAY"),
    ("Urdu: help for farmers", "کسانوں کے لیے مدد", "PM-KISAN"),
    ("English: scholarship for students", "scholarship for students", "National Scholarship"),
]

names = list(SCHEMES)
texts = list(SCHEMES.values())

for model_name in (
    "sentence-transformers/all-MiniLM-L6-v2",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
):
    print(f"\n=== {model_name} ===")
    model = SentenceTransformer(model_name)
    print("vector size:", model.get_sentence_embedding_dimension())
    doc_vecs = model.encode(texts, normalize_embeddings=True)
    right = 0
    for label, query, expected in QUERIES:
        q = model.encode(query, normalize_embeddings=True)
        scores = util.cos_sim(q, doc_vecs)[0]
        best = int(scores.argmax())
        ok = expected.lower() in names[best].lower()
        right += ok
        print(f"{'OK ' if ok else 'BAD'} {label} -> {names[best]} ({float(scores[best]):.2f})")
    print(f"correct: {right} of {len(QUERIES)}")
