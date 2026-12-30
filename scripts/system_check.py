import os, glob, importlib, pymupdf
for m in ["agno","chromadb","mcp","streamlit","fastapi"]: importlib.import_module(m); print("OK",m)
assert len(glob.glob("data/datasets/*.csv"))==6
pdfs=glob.glob("data/knowledge_base/*.pdf"); assert len(pdfs)==8 and all(len(pymupdf.open(f))==40 for f in pdfs)
print("OK 6 datasets, 8 PDFs of 40 pages")
