import MiniSearch from "minisearch";
import chunks from "../data/chunks.json";

export const COMPANIES = {
  AAPL: ["apple", "iphone", "ipad", "mac"],
  AMZN: ["amazon", "aws"],
  GOOGL: ["alphabet", "google", "youtube"],
  META: ["meta", "facebook", "instagram"],
  MSFT: ["microsoft", "azure"],
  NVDA: ["nvidia"],
  TSLA: ["tesla"],
  JPM: ["jpmorgan", "jp morgan", "chase"],
  BAC: ["bank of america", "bofa"],
  GS: ["goldman", "goldman sachs"],
  MS: ["morgan stanley"],
};

export const COMPANY_NAMES = {
  AAPL: "Apple",
  AMZN: "Amazon",
  GOOGL: "Alphabet",
  META: "Meta",
  MSFT: "Microsoft",
  NVDA: "NVIDIA",
  TSLA: "Tesla",
  JPM: "JPMorgan Chase",
  BAC: "Bank of America",
  GS: "Goldman Sachs",
  MS: "Morgan Stanley",
};

const STOP = new Set(
  "a an and are as at be by for from has have how in is it its of on or that the their this to was were what when which who why will with does do did about into than then them they our your".split(
    " "
  )
);

function build() {
  const index = new MiniSearch({
    fields: ["x"],
    storeFields: ["t", "d", "f", "i", "x"],
    idField: "id",
    processTerm: (term) => {
      const t = term.toLowerCase();
      return STOP.has(t) ? null : t;
    },
    searchOptions: { prefix: false, fuzzy: false, combineWith: "OR" },
  });
  index.addAll(chunks);
  return index;
}

// Built once per server instance and reused between requests.
const g = globalThis;
function getIndex() {
  if (!g.__filingIndex) g.__filingIndex = build();
  return g.__filingIndex;
}

export function detectTicker(question) {
  const q = question.toLowerCase();
  const hits = [];
  for (const [ticker, names] of Object.entries(COMPANIES)) {
    if (new RegExp(`\\b${ticker.toLowerCase()}\\b`).test(q) || names.some((n) => q.includes(n))) {
      hits.push(ticker);
    }
  }
  return hits;
}

export function search(question, { ticker, limit = 5 } = {}) {
  const index = getIndex();
  const tickers = ticker ? [ticker] : detectTicker(question);
  const filter = tickers.length ? (r) => tickers.includes(r.t) : undefined;
  const results = index.search(question, { filter, boost: {}, bm25: { k: 1.2, b: 0.75, d: 0.5 } });

  // keep at most 2 passages per filing so one long filing doesn't dominate
  const perFiling = {};
  const out = [];
  for (const r of results) {
    perFiling[r.t] = (perFiling[r.t] || 0) + 1;
    if (tickers.length !== 1 && perFiling[r.t] > 2) continue;
    out.push({
      ticker: r.t,
      company: COMPANY_NAMES[r.t] || r.t,
      form: r.f,
      date: r.d,
      passage: r.i,
      text: r.x,
      score: Math.round(r.score * 10) / 10,
      terms: r.queryTerms || [],
    });
    if (out.length >= limit) break;
  }
  return { results: out, detected: tickers };
}

export const STATS = { passages: chunks.length, companies: Object.keys(COMPANY_NAMES).length };
