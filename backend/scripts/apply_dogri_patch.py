import shutil, sys
from pathlib import Path

apply = "--apply" in sys.argv
EDITS = {
    "app/services/retrieval.py": [
        ("from app.ai.embeddings import embed_text\n",
         "from app.ai.dogri_glossary import expand_query\nfrom app.ai.embeddings import embed_text\n"),
        ("    limit: int = 5,\n) ->", "    limit: int = 5,\n    expand: bool = True,\n) ->"),
        ("    query_vec = embed_text(query)\n",
         "    query_vec = embed_text(expand_query(query) if expand else query)\n"),
    ],
    "scripts/test_dogri.py": [
        ("from app.services.retrieval import retrieve_schemes\n",
         "from app.services.chat import MIN_SIMILARITY as CUTOFF\nfrom app.services.retrieval import retrieve_schemes\n"),
        ("CUTOFF = 0.45\n", ""),
        ('FILE = Path(__file__).resolve().parent / "queries_multilingual.txt"\n',
         'FILE = Path(__file__).resolve().parent / "queries_multilingual.txt"\nUSE_GLOSSARY = "--no-glossary" not in sys.argv\n'),
        ('    sys.stdout.reconfigure(encoding="utf-8")\n',
         '    sys.stdout.reconfigure(encoding="utf-8")\n    print("Dogri glossary:", "ON" if USE_GLOSSARY else "OFF")\n'),
        ("hits = retrieve_schemes(db, query, limit=3)",
         "hits = retrieve_schemes(db, query, limit=3, expand=USE_GLOSSARY)"),
    ],
}
results = {}
for path, edits in EDITS.items():
    text = Path(path).read_text(encoding="utf-8")
    for old, new in edits:
        if text.count(old) != 1:
            sys.exit(f"CANNOT PATCH {path}: expected exactly one match of {old[:55]!r}, found {text.count(old)}")
        text = text.replace(old, new)
    results[path] = text
    print(f"{path}: {len(edits)} edits OK")
if apply:
    for path, text in results.items():
        shutil.copy(path, path + ".bak")
        Path(path).write_text(text, encoding="utf-8")
    print("\nApplied. Backups saved as .bak next to each file.")
else:
    print("\nPreview only. Nothing was changed. Run with --apply to save.")
