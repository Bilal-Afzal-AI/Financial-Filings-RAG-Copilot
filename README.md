# Financial Filings RAG Copilot

**Live demo:** https://financial-filings-rag-copilot.vercel.app

Ask plain-English questions about SEC 10-K filings and get back the exact filing passages that answer them, with company, form and filing date for every result.

Annual reports run 100 to 200 pages of dense legal and financial text. This project turns them into a searchable, citation-first research tool. Every result points back to its source, so nothing is made up.

## What you can do

- Ask questions such as *"What are Apple's main supply chain risks?"* or *"How does NVIDIA discuss export restrictions on its chips?"*
- Get the most relevant passages, ranked, with the matching terms highlighted.
- Name a company in your question and the search narrows to it automatically, or pick one from the filter.
- Each result is labelled with its company, form type and filing date.

## Coverage

The latest 10-K filings (FY2025–26) of 11 large US companies, split into about 9,300 searchable passages:

| Tech | Banks |
|---|---|
| Apple (AAPL), Amazon (AMZN), Alphabet (GOOGL), Meta (META), Microsoft (MSFT), NVIDIA (NVDA), Tesla (TSLA) | JPMorgan Chase (JPM), Bank of America (BAC), Goldman Sachs (GS), Morgan Stanley (MS) |

## How it works

```
SEC EDGAR ──► ingestion/ ──► processed text ──► scripts/build_web_index.py ──► web/data/chunks.json
 (10-K HTML)   download +      (clean text)       drop XBRL/ToC noise,             (~9,300 passages)
               parse                              split into overlapping                 │
                                                  ~900-char passages                     ▼
                                                                           web/ (Next.js on Vercel)
                                                                           /api/ask: BM25 ranking,
                                                                           company detection,
                                                                           citations, optional
                                                                           Gemini summary
```

1. **Ingestion** (`ingestion/`): looks up tickers, downloads 10-K filings from SEC EDGAR and parses the HTML to text.
2. **Cleaning and chunking** (`scripts/build_web_index.py`): removes XBRL tags and table-of-contents noise, joins table fragments into readable lines, and splits each filing into overlapping passages that end on sentence boundaries.
3. **Retrieval** (`web/lib/search.js`): BM25 keyword ranking with MiniSearch, stop-word filtering, automatic company detection, and a cap on passages per filing so one long filing can't crowd out the rest.
4. **API** (`web/app/api/ask/route.js`): validates input, applies a per-IP rate limit and returns ranked passages with metadata.
5. **Grounded summary** (optional): when a `GEMINI_API_KEY` is set, the API asks Gemini for a short answer that uses only the retrieved passages and cites them as `[1]`, `[2]` and so on. Without a key, the app still works and shows the passages only.

The repository also contains a Python RAG pipeline (`indexing/`, `retrieval/`, `generation/`). It indexes the passages into Qdrant and generates answers with Gemini, and is the base for the semantic-search version on the roadmap.

## Tech stack

- **Web app:** Next.js 15, React 19, MiniSearch (BM25), deployed on Vercel
- **Data pipeline:** Python, BeautifulSoup and lxml, SEC EDGAR
- **RAG pipeline:** Qdrant vector database, Google Gemini, LangChain text splitters
- **Infrastructure:** Docker Compose (FastAPI backend, Streamlit, Qdrant, MongoDB) for local development

## Project structure

```
ingestion/       SEC EDGAR client, ticker lookup, filing download and HTML parsing
indexing/        chunking, embeddings, Qdrant indexer
retrieval/       vector search over Qdrant
generation/      Gemini client and grounded answer prompt
scripts/         pipeline entry points, including build_web_index.py for the web corpus
web/             Next.js app deployed on Vercel (UI + /api/ask)
app/, ui/        FastAPI and Streamlit scaffolding for the Docker setup
docker/          Dockerfiles for the backend and UI
```

## Run it locally

Requires Node.js 18+ and Python 3.10+.

```bash
# 1. (Optional) rebuild the passage corpus from the cleaned filings
python scripts/build_web_index.py

# 2. Start the web app
cd web
npm install
npm run dev
```

Open http://localhost:3000.

To turn on AI summaries, create `web/.env.local`:

```
GEMINI_API_KEY=your_key_here
# optional, defaults to gemini-2.5-flash
GEMINI_MODEL=gemini-2.5-flash
```

## Current limitations

- The live demo ranks passages by keywords (BM25), so a question phrased very differently from the filing text can miss relevant passages.
- AI-written summaries are switched off in the live demo until a Gemini API key is configured.
- Only one 10-K per company is included, so it can't yet compare years.

## Roadmap

- [ ] Semantic search with embeddings, combined with BM25 (hybrid retrieval)
- [ ] AI-written answers with inline citations in the live demo
- [ ] More filing types: 10-Q quarterly reports and 8-K current reports
- [ ] Side-by-side comparison across companies and years
- [ ] Retrieval and answer-quality evaluation with published results

## Disclaimer

For research and educational use only. Nothing here is investment advice. Filing data comes from the SEC's public EDGAR database.
