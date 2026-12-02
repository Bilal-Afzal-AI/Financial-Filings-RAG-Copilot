"use client";

import { useState } from "react";

const COMPANIES = [
  ["", "All companies"],
  ["AAPL", "Apple"],
  ["AMZN", "Amazon"],
  ["GOOGL", "Alphabet"],
  ["META", "Meta"],
  ["MSFT", "Microsoft"],
  ["NVDA", "NVIDIA"],
  ["TSLA", "Tesla"],
  ["JPM", "JPMorgan Chase"],
  ["BAC", "Bank of America"],
  ["GS", "Goldman Sachs"],
  ["MS", "Morgan Stanley"],
];

const EXAMPLES = [
  "What are Apple's main supply chain risks?",
  "How does Tesla describe competition in electric vehicles?",
  "What cybersecurity risks does JPMorgan disclose?",
  "How does NVIDIA discuss export restrictions on its chips?",
  "What does Amazon say about AWS growth and capital spending?",
];

const STOP = new Set(
  "a an and are as at be by for from has have how in is it its of on or that the their this to was were what when which who why will with does do did about into than then them they our your".split(" ")
);

function Highlight({ text, terms }) {
  const words = [...new Set(terms.map((t) => t.toLowerCase()).filter((t) => t.length > 2 && !STOP.has(t)))];
  if (!words.length) return text;
  const re = new RegExp(`\\b(${words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})\\b`, "gi");
  return text.split(re).map((part, i) =>
    i % 2 === 1 ? <mark key={i}>{part}</mark> : <span key={i}>{part}</span>
  );
}

export default function Home() {
  const [question, setQuestion] = useState("");
  const [ticker, setTicker] = useState("");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  async function ask(q, t) {
    const text = (q ?? question).trim();
    if (text.length < 3) return;
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text, ticker: (t ?? ticker) || undefined }),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.error || "Something went wrong.");
      setData(json);
    } catch (e) {
      setData(null);
      setError(e.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>Financial Filings RAG Copilot</h1>
      <p className="sub">
        Ask questions about the latest 10-K filings of 11 major companies. Every result shows the exact
        filing passage it came from, with company, form and filing date.
      </p>

      <form
        className="form"
        onSubmit={(e) => {
          e.preventDefault();
          ask();
        }}
      >
        <input
          type="text"
          value={question}
          maxLength={300}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g. What are Tesla's biggest risks?"
          aria-label="Your question"
        />
        <select value={ticker} onChange={(e) => setTicker(e.target.value)} aria-label="Company filter">
          {COMPANIES.map(([v, label]) => (
            <option key={v} value={v}>{label}</option>
          ))}
        </select>
        <button type="submit" disabled={loading}>{loading ? "Searching…" : "Ask"}</button>
      </form>

      <div className="chips">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            type="button"
            className="chip"
            onClick={() => {
              setQuestion(ex);
              setTicker("");
              ask(ex, "");
            }}
          >
            {ex}
          </button>
        ))}
      </div>
      <p className="note">Informational only, not investment advice.</p>

      {error && <p className="err" role="alert">{error}</p>}

      {data && (
        <section aria-live="polite">
          {data.summary && (
            <div className="card summary">
              <div className="meta"><span className="badge">AI summary</span></div>
              <div className="passage">{data.summary}</div>
            </div>
          )}
          {data.results.length === 0 && (
            <p className="empty">No matching passages found. Try different keywords.</p>
          )}
          {data.results.map((r, i) => (
            <article className="card" key={`${r.ticker}-${r.passage}`}>
              <div className="meta">
                <span className="badge">[{i + 1}] {r.ticker}</span>
                <span>{r.company} · {r.form} filed {r.date} · passage #{r.passage}</span>
              </div>
              <div className="passage"><Highlight text={r.text} terms={r.terms} /></div>
            </article>
          ))}
        </section>
      )}

      <footer>
        Source: SEC EDGAR 10-K filings (Apple, Amazon, Alphabet, Meta, Microsoft, NVIDIA, Tesla, JPMorgan,
        Bank of America, Goldman Sachs, Morgan Stanley). Search is keyword-ranked (BM25) over ~9,400 filing
        passages; semantic retrieval and AI-written answers are in progress.
      </footer>
    </main>
  );
}
