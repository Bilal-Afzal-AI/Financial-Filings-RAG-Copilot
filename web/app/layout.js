import "./globals.css";

export const metadata = {
  title: "Financial Filings RAG Copilot",
  description:
    "Ask questions about SEC 10-K filings of 11 major companies and get answers with source citations.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
