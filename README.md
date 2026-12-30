# Insurance Claims AI Assistant

Hi, I am Rahul Chava. I work as an AI Data Engineer and I am building
small personal projects to practice AI engineering.

This is one of those projects. It is not a company project, and I did
not use any company or customer data. The policy documents in
`sample_docs/` are simple sample documents written by me.

## Problem

Insurance teams read many policy and claims documents every day.
Finding one small answer, like which documents are needed for a claim,
takes time if you search manually.

## What I built

A small assistant in Python. You ask a question, it searches the sample
documents, and it answers from the matching part of the document. It
also shows the source file name, so you can check the answer yourself.

If the answer is not in the documents, it clearly says:

> I do not know from these documents.

I kept it this way on purpose. A wrong confident answer is worse than
saying I do not know, especially in insurance work.

Every question and answer is also saved in a small SQLite table. This
is similar to how we log questions in real projects to check quality
later.

## How it works

1. Read the sample documents from `sample_docs/`.
2. Split each document into small chunks of a few sentences.
3. Score each chunk against the question using simple TF-IDF style
   word scoring. Rare, useful words get more weight.
4. Return the best chunk as the answer, with its source file name.
5. Save the question, answer, and source in SQLite.

This is the retrieval part of RAG (Retrieval Augmented Generation).
In a bigger version, the retrieved chunk would go to an LLM like
ChatGPT to write the final answer in simple words, and embeddings
would replace the word scoring for search. I wanted to first build
and understand the base steps clearly, without any API key, so anyone
can run this code.

## Run it

You only need Python 3. No extra packages.

```bash
python3 claims_assistant.py "What documents are needed for a vehicle claim?"
python3 claims_assistant.py "Is normal wear and tear covered?"
python3 claims_assistant.py "In how many days should I report an incident?"
```

## Run the tests

```bash
python3 -m unittest test_claims_assistant.py -v
```

The tests check the document loading, three sample questions, the
"I do not know" case for an outside question, and the SQLite log.

## Sample questions to try

- What documents are needed for a vehicle claim?
- What is not covered in this sample policy?
- In how many days should I report an incident?
- When will payment reach my bank account after approval?
- What is the capital of France? (outside question, should say I do not know)

## What I learned

- Chunking matters. If chunks are too big, the answer has extra noise.
  If they are too small, the meaning is lost.
- Showing the source builds trust. The user can verify the answer.
- Saying "I do not know" is an important feature, not a failure.
- Logging questions in SQL helps find weak areas later.

## Next steps I want to try

- Use embeddings for search instead of word scoring.
- Add an LLM step to rewrite the answer in simple words.
- Add a small screen with Streamlit.

## How I explain this in an interview

"This is my personal insurance project. I used sample policy documents
written by me, no company or customer data. The assistant splits the
documents into small chunks, searches for the chunk that matches the
question, and answers from that chunk with the source file name. If
the answer is not in the documents, it says I do not know. This is
the retrieval base of RAG. Next I want to add embeddings and an LLM
for the final answer."
