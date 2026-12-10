import React, { useState } from "react";
import axios from "axios";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [query, setQuery] = useState("");
  const [subject, setSubject] = useState("");
  const [year, setYear] = useState("");
  const [results, setResults] = useState([]);
  const [message, setMessage] = useState("Search research topics in natural language.");
  const [loading, setLoading] = useState(false);

  async function search(e) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true); setMessage("");
    try {
      const { data } = await axios.get(`${API}/api/search`, {
        params: { q: query, subject: subject || undefined, year: year || undefined }
      });
      setResults(data.results);
      setMessage(`${data.count} result(s)`);
    } catch {
      setMessage("Could not reach the search API. Check that Docker Compose is running.");
      setResults([]);
    } finally { setLoading(false); }
  }

  return <main>
    <header><div className="brand">NRPSE</div><span>National Research Paper Search Engine</span></header>
    <section className="hero">
      <p className="eyebrow">INDIAN RESEARCH • ONE SEARCH</p>
      <h1>Find research by <em>meaning</em>, not just keywords.</h1>
      <p>Explore research metadata and abstracts from connected Indian repositories.</p>
      <form onSubmit={search}>
        <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Try: machine learning in agriculture" />
        <button disabled={loading}>{loading ? "Searching..." : "Search papers"}</button>
        <div className="filters">
          <select value={subject} onChange={e => setSubject(e.target.value)}>
            <option value="">All subjects</option><option>Agriculture</option><option>Computer Science</option><option>Energy</option>
          </select>
          <select value={year} onChange={e => setYear(e.target.value)}>
            <option value="">Any year</option>{[2025,2024,2023,2022].map(y => <option key={y}>{y}</option>)}
          </select>
        </div>
      </form>
    </section>
    <section className="results">
      <div className="result-head"><h2>Search results</h2><span>{message}</span></div>
      {results.map(p => <article className="paper" key={p.id}>
        <div className="meta">{p.subject} · {p.year} · {p.document_type}</div>
        <h3>{p.title}</h3><p>{p.abstract}</p>
        <footer>{(p.authors || []).join(", ")} <span>{p.institution}</span></footer>
      </article>)}
      {!results.length && <div className="empty">Your results will appear here.</div>}
    </section>
    <small className="disclaimer">Prototype demo. Coverage and relevance depend on connected sources and validated embeddings.</small>
  </main>;
}
