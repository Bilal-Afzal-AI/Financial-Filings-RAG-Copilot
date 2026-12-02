import { search } from "../../../lib/search";

export const runtime = "nodejs";
export const maxDuration = 30;

// very small in-memory rate limit (per server instance) to protect the demo
const hits = new Map();
function limited(ip) {
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < 60_000);
  recent.push(now);
  hits.set(ip, recent);
  return recent.length > 30;
}

// Optional: if a valid GEMINI_API_KEY is configured, add a short grounded summary.
async function summarize(question, passages) {
  const key = process.env.GEMINI_API_KEY;
  if (!key || !passages.length) return null;
  const model = process.env.GEMINI_MODEL || "gemini-2.5-flash";
  const evidence = passages
    .map((p, i) => `[${i + 1}] ${p.company} ${p.form} (${p.date})\n${p.text}`)
    .join("\n\n");
  const prompt = `Answer the question using ONLY the SEC filing excerpts below. Cite excerpts like [1]. If they are not enough, say so. Be concise (max 120 words). No investment advice.\n\nQuestion: ${question}\n\nExcerpts:\n${evidence}`;
  try {
    const res = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": key },
        body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }),
        signal: AbortSignal.timeout(15000),
      }
    );
    if (!res.ok) return null;
    const data = await res.json();
    return data?.candidates?.[0]?.content?.parts?.[0]?.text?.trim() || null;
  } catch {
    return null;
  }
}

export async function POST(req) {
  const ip = req.headers.get("x-forwarded-for")?.split(",")[0] || "local";
  if (limited(ip)) {
    return Response.json({ error: "Too many requests. Please wait a minute." }, { status: 429 });
  }
  let body;
  try {
    body = await req.json();
  } catch {
    return Response.json({ error: "Invalid request." }, { status: 400 });
  }
  const question = String(body?.question || "").trim().slice(0, 300);
  const ticker = body?.ticker ? String(body.ticker).toUpperCase().slice(0, 6) : undefined;
  if (question.length < 3) {
    return Response.json({ error: "Please enter a question." }, { status: 400 });
  }
  const { results, detected } = search(question, { ticker, limit: 5 });
  const summary = await summarize(question, results);
  return Response.json({ question, summary, detected, results });
}
