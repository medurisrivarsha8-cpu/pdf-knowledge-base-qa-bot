# PDF and Knowledge-base Q&A Bot

## Overview
A fictional library and examination FAQ assistant demonstrating document ingestion, chunking, vector-style retrieval and grounded answers. All source data is synthetic.

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
python pdf_check.py
```

## RAG architecture
**Ingestion:** TXT/PDF -> extraction -> cleaning -> 40-word chunks with 10-word overlap -> vectorization -> records containing chunk text, source ID, filename, page and offset.

**Query:** question -> query vector -> cosine similarity -> top matching chunks -> grounded answer with source evidence.

**Stored between paths:** chunk text, vector representation, source ID, filename, page/chunk number and start offset.

## General versus grounded answer
General: leave policies commonly require advance notice and approval, but exact rules vary.
Grounded: retrieves the fictional leave policy/handbook, including the two-working-day planned-leave rule and class mentor review.

## PDF extraction
`pdf_check.py` creates an approved two-page fictional PDF and extracts both pages with PyPDF. Open the PDF and `outputs/extracted_text.txt` side by side, then complete `outputs/pdf_visual_check.txt`. Do not claim visual comparison until inspected.

## Chunking
For 100 words, window 40 and overlap 10, start offsets are 0, 30 and 60. The three chunks contain 40 words each; the final chunk ends at word 100. Overlap preserves context near boundaries.

## Embeddings and storage
Uses a bag-of-words count vector with cosine similarity. This is a transparent baseline, not a production semantic embedding model. Each JSON record includes source ID and page/chunk number.

## Evaluation
`main.py` writes actual results to `outputs/evaluation.csv`. Review failures and rerun after fixes. Tests include an empty query and unrelated query.

## Key observations
1. Lexical vectors can retrieve exact vocabulary matches but may miss paraphrases.
2. Ten-word overlap helps preserve context when a sentence crosses a chunk boundary.
3. Source and page metadata make retrieved content traceable.

## Limitation
This project does not call an LLM. It demonstrates retrieval and evidence-grounded response assembly locally without an API key. A production system could use semantic embeddings and an LLM.
