import { useEffect, useState } from 'react';
import { checkHealth, chunkAndVectorize, searchVectors } from './api';

const SAMPLE_TEXT = `<h2>Authentication & Security</h2>
<p>All REST API routes must validate JWT access tokens.\u200b</p>
• Rotate signing secrets via environment variables.
• Enforce rate limiting on login endpoints.

# Data Storage Architecture
• PostgreSQL persists user accounts, projects, and audit logs.
• Redis caches short-lived session locks and idempotency keys.

# Frontend Workflow
• React UI submits raw project documentation text to FastAPI.
• Chunks are vectorized and indexed for similarity search.`;

const DOC_TYPES = [
  { value: 'requirements', label: 'Requirements' },
  { value: 'tech_spec', label: 'Technical Spec' },
  { value: 'architecture', label: 'Architecture' },
  { value: 'notes', label: 'General Notes' },
];

const TABS = [
  { id: 'cleaned', label: 'Cleaned Text' },
  { id: 'chunks', label: 'Chunks & Vectors' },
  { id: 'search', label: 'Vector Search' },
];

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking');
  const [docTitle, setDocTitle] = useState('System Architecture Spec');
  const [docType, setDocType] = useState('architecture');
  const [chunkSize, setChunkSize] = useState(320);
  const [chunkOverlap, setChunkOverlap] = useState(50);
  const [rawText, setRawText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [activeTab, setActiveTab] = useState('chunks');

  const [searchQuery, setSearchQuery] = useState('');
  const [topK, setTopK] = useState(3);
  const [isSearching, setIsSearching] = useState(false);
  const [searchResult, setSearchResult] = useState(null);

  useEffect(() => {
    checkHealth()
      .then(() => setBackendStatus('online'))
      .catch(() => setBackendStatus('offline'));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!rawText.trim()) {
      setError('Please enter text to process.');
      return;
    }

    setIsProcessing(true);
    setSearchResult(null);
    try {
      const data = await chunkAndVectorize({
        doc_title: docTitle.trim() || 'Untitled Document',
        doc_type: docType,
        text: rawText,
        chunk_size: Number(chunkSize) || 400,
        chunk_overlap: Number(chunkOverlap) || 0,
      });
      setResult(data);
      setActiveTab('chunks');
    } catch (err) {
      setError(err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!result?.index_id || !searchQuery.trim()) return;

    setError('');
    setIsSearching(true);
    try {
      const data = await searchVectors({
        index_id: result.index_id,
        query: searchQuery.trim(),
        top_k: Number(topK) || 3,
      });
      setSearchResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-badge">LoopX</span>
          <div>
            <h1>Text Cleaning, Chunking &amp; Vectorization</h1>
            <p>Stage 2 Pipeline · Python Normalization · Section Chunking · TF-IDF Vector Index</p>
          </div>
        </div>
        <div className={`status-pill ${backendStatus}`}>
          <span className="status-dot" />
          API {backendStatus}
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <main className="workspace-grid">
        <section className="panel">
          <div className="panel-header">
            <h2>1. Input &amp; Chunking Config</h2>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => {
                setDocTitle('System Architecture Spec');
                setDocType('architecture');
                setRawText(SAMPLE_TEXT);
              }}
            >
              Load Sample
            </button>
          </div>

          <form onSubmit={handleSubmit} className="input-form">
            <div className="two-col">
              <label className="field-label">
                Document Title
                <input
                  type="text"
                  value={docTitle}
                  onChange={(e) => setDocTitle(e.target.value)}
                  placeholder="Document Title"
                  required
                />
              </label>

              <label className="field-label">
                Document Type
                <select value={docType} onChange={(e) => setDocType(e.target.value)}>
                  {DOC_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="two-col">
              <label className="field-label">
                Chunk Size (chars)
                <input
                  type="number"
                  min={100}
                  max={2000}
                  value={chunkSize}
                  onChange={(e) => setChunkSize(e.target.value)}
                />
              </label>

              <label className="field-label">
                Chunk Overlap (chars)
                <input
                  type="number"
                  min={0}
                  max={400}
                  value={chunkOverlap}
                  onChange={(e) => setChunkOverlap(e.target.value)}
                />
              </label>
            </div>

            <textarea
              rows={13}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Paste or type project requirements, specs, or architecture text..."
              required
            />

            <div className="form-actions">
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  setRawText('');
                  setResult(null);
                  setSearchResult(null);
                  setError('');
                }}
              >
                Clear
              </button>
              <button type="submit" className="btn-primary" disabled={isProcessing}>
                {isProcessing ? 'Processing...' : 'Clean, Chunk & Vectorize'}
              </button>
            </div>
          </form>
        </section>

        <section className="panel">
          <div className="panel-header">
            <h2>2. Pipeline Output</h2>
            {result && (
              <div className="meta-badges">
                <span className="chip">{result.chunks.length} chunks</span>
                <span className="chip">vocab {result.vocab_size}</span>
                <span className="chip">{result.index_id}</span>
              </div>
            )}
          </div>

          {!result ? (
            <div className="empty-state">
              Submit text on the left to clean it, split it into section-aware chunks, build TF-IDF vectors, and run similarity search.
            </div>
          ) : (
            <div className="stack-md">
              <nav className="tabs">
                {TABS.map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
                    onClick={() => setActiveTab(tab.id)}
                  >
                    {tab.label}
                  </button>
                ))}
              </nav>

              {activeTab === 'cleaned' && (
                <div className="stack-md">
                  <div className="stats-row">
                    <span>Original: {result.stats.original_length} chars</span>
                    <span>Cleaned: {result.stats.cleaned_length} chars</span>
                    <span>Removed: {result.stats.chars_removed} chars</span>
                    <span>HTML stripped: {result.stats.html_tags_stripped}</span>
                    <span>Invisible removed: {result.stats.invisible_chars_removed}</span>
                  </div>

                  {result.stats.operations_applied.length > 0 && (
                    <p className="muted">
                      {result.stats.operations_applied.join(' · ')}
                    </p>
                  )}

                  <pre className="code-block">{result.cleaned_text}</pre>
                </div>
              )}

              {activeTab === 'chunks' && (
                <div className="card-list">
                  {result.chunks.map((chunk) => (
                    <div key={chunk.chunk_id} className="info-card">
                      <div className="card-top">
                        <span className="mono-id">{chunk.chunk_id}</span>
                        <span className="chip">Section: {chunk.section}</span>
                        <span className="chip">{chunk.char_count} chars</span>
                        <span className="chip">Dim: {chunk.vector_dim}</span>
                      </div>
                      <p className="chunk-text">{chunk.content}</p>
                      {chunk.top_terms.length > 0 && (
                        <p className="muted">
                          Top vector terms: {chunk.top_terms.join(', ')}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {activeTab === 'search' && (
                <div className="stack-md">
                  <form onSubmit={handleSearch} className="search-form">
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Search indexed chunks (e.g., PostgreSQL audit logs)"
                      required
                    />
                    <input
                      type="number"
                      className="topk-input"
                      min={1}
                      max={10}
                      value={topK}
                      onChange={(e) => setTopK(e.target.value)}
                      title="Top K results"
                    />
                    <button type="submit" className="btn-primary" disabled={isSearching}>
                      {isSearching ? 'Searching...' : 'Search'}
                    </button>
                  </form>

                  {searchResult && (
                    <div className="card-list">
                      {searchResult.results.map((hit) => (
                        <div key={hit.chunk_id} className="info-card">
                          <div className="card-top">
                            <span className="mono-id">{hit.chunk_id}</span>
                            <span className="chip">Section: {hit.section}</span>
                            <span className="score-pill">Score: {hit.score}</span>
                          </div>
                          <p className="chunk-text">{hit.content}</p>
                          {hit.matched_terms.length > 0 && (
                            <p className="muted">
                              Matched terms: {hit.matched_terms.join(', ')}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
