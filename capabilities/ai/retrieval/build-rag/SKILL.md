---
name: build-rag
description: "Sets up a system that answers from one's own documents: ingestion, chunking, vectors, permissions, citations and abstention, starting with the simplest. Use it to build a chat over documents, an internal search or to add embeddings to a product (vector database, retrieval)."
---

# Build a RAG

## Is it needed?

If everything fits in the context, put it all in. If the answer is a calculation or an exact record, query the database. If the agent can search files, try text search first. RAG pays off with lots of changing text and natural-language questions.

## 1. Gather 30 real questions

With the document that answers each. Include some without an answer and others the person may not see. Without this you will not know if you improve.

## 2. Ingestion

- Extract keeping titles, tables, page and version. Check a sample by hand: most errors are born here.
- Chunk by meaningful sections and add to each chunk its heading path. Decide the size by measuring.
- Store origin, date, permissions, digest and version of the embedding model.
- Remove duplicates and expired documents.
- Treat documents as **untrusted**: they may hold hidden instructions.

## 3. Search

1. Words (BM25) as baseline.
2. Vectors with a model that performs well **in your language**.
3. A mix of both and, if needed, reranking.
4. **Filter permissions before searching**, using the verified identity, not the one stated in the text.

A relational database with a vector extension is enough in most cases. A specialised one is justified by volume or demanding filters.

## 4. Answer

Pass few fragments, the best ones, with their origin. Ask it to answer only from them, cite each claim and say “not stated” when they fall short. Check that the citation **supports** the sentence: a citation may exist and not say that. If two documents disagree, show both with their dates.

## 5. Maintain

- Additions, changes and **deletions** reach the index. Measure the delay.
- Changing the embedding model means reindexing everything: prepare the new index alongside and switch at once.
- A revoked permission must also take effect in caches.
- Log unanswered questions. They usually point to a missing document.

## Order of improvements

Clean data → chunking → hybrid search → reranking → query rewriting → agents or graphs. Measure after each step and stop when it is enough.
