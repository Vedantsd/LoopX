import { useEffect, useState } from 'react';
import { checkHealth, cleanText } from './api';

const SAMPLE_TEXT = `<h2>Project Requirements</h2>
<p>LoopX must accept raw textual inputs and normalize them cleanly in Python.\u200b</p>
• Strip HTML tags and invisible characters
• Normalize “smart quotes” and — dashes


• Compact extra blank lines   and   trailing spaces`;

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking');
  const [rawText, setRawText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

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
    try {
      const data = await cleanText(rawText);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-badge">LoopX</span>
          <h1>Text Input &amp; Python Cleaning</h1>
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
            <h2>Input Text</h2>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => setRawText(SAMPLE_TEXT)}
            >
              Load Sample
            </button>
          </div>

          <form onSubmit={handleSubmit} className="input-form">
            <textarea
              rows={14}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Paste or type raw text here..."
              required
            />
            <div className="form-actions">
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  setRawText('');
                  setResult(null);
                  setError('');
                }}
              >
                Clear
              </button>
              <button type="submit" className="btn-primary" disabled={isProcessing}>
                {isProcessing ? 'Processing...' : 'Clean Text'}
              </button>
            </div>
          </form>
        </section>

        <section className="panel">
          <div className="panel-header">
            <h2>Cleaned Output</h2>
          </div>

          {!result ? (
            <div className="empty-state">
              Submit text on the left to clean it in Python.
            </div>
          ) : (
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
        </section>
      </main>
    </div>
  );
}
