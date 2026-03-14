import { useState, useCallback, useEffect } from "react";
import { Link } from "react-router-dom";

const STORAGE_KEY = "openguesser-json";
const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function Parser() {
  const [jsonInput, setJsonInput] = useState(() =>
    typeof localStorage !== "undefined" ? localStorage.getItem(STORAGE_KEY) ?? "" : ""
  );
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (jsonInput) localStorage.setItem(STORAGE_KEY, jsonInput);
  }, [jsonInput]);

  const parseWithBackend = useCallback(async (data) => {
    const res = await fetch(`${API_URL}/parse`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Parse failed");
    }
    return res.json();
  }, []);

  const handleParse = useCallback(async () => {
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const data = JSON.parse(jsonInput);
      const out = await parseWithBackend(data);
      setResult({
        coords: out.coords,
        city: out.city,
        state: out.state,
        country: out.country,
        url: out.url,
        embedUrl: out.embed_url,
      });
    } catch (err) {
      setError(err.message || "Invalid JSON");
    } finally {
      setLoading(false);
    }
  }, [jsonInput, parseWithBackend]);

  useEffect(() => {
    const onKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        if (jsonInput.trim()) handleParse();
      }
    };
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [jsonInput, handleParse]);

  const handleFileChange = useCallback(
    (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      setError(null);
      const reader = new FileReader();
      reader.onload = async (ev) => {
        const text = ev.target.result;
        setJsonInput(text);
        try {
          const data = JSON.parse(text);
          setLoading(true);
          const out = await parseWithBackend(data);
          setResult({
            coords: out.coords,
            city: out.city,
            state: out.state,
            country: out.country,
            url: out.url,
            embedUrl: out.embed_url,
          });
        } catch (err) {
          setError(err.message || "Invalid JSON");
        } finally {
          setLoading(false);
        }
      };
      reader.onerror = () => setError("Failed to read file");
      reader.readAsText(file);
      e.target.value = "";
    },
    [parseWithBackend]
  );

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200">
      <div className="max-w-4xl mx-auto px-6 py-12">
        <div className="flex justify-between items-center mb-2">
          <h1 className="text-3xl font-semibold text-slate-900 dark:text-slate-100">
            OpenGuesser Parser
          </h1>
          <Link
            to="/health"
            className="text-sm text-slate-500 hover:text-slate-700 dark:hover:text-slate-300"
          >
            Server health
          </Link>
        </div>
        <p className="text-slate-600 dark:text-slate-400 mb-6">
          Paste your OpenGuessr JSON to extract the location. Press Ctrl+Enter to parse.
        </p>

        <textarea
          value={jsonInput}
          onChange={(e) => setJsonInput(e.target.value)}
          placeholder='Paste OpenGuessr data here (e.g. [[0], [[[1]], ...]])'
          className="w-full h-64 px-4 py-3 rounded-lg border border-slate-200 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 font-mono text-sm resize-y focus:ring-2 focus:ring-slate-400 focus:border-transparent outline-none"
          spellCheck={false}
        />
        <div className="flex gap-3 mt-3 mb-8">
          <button
            type="button"
            onClick={handleParse}
            disabled={!jsonInput.trim() || loading}
            className="px-4 py-3 rounded-lg bg-slate-800 dark:bg-slate-200 text-white dark:text-slate-900 hover:bg-slate-700 dark:hover:bg-slate-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Parsing…" : "Parse"}
          </button>
          <label className={`cursor-pointer ${loading ? "opacity-50 pointer-events-none" : ""}`}>
            <span className="inline-flex items-center gap-2 px-4 py-3 rounded-lg bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 transition-colors">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
              </svg>
              Load from file
            </span>
            <input
              type="file"
              accept=".json,application/json"
              className="hidden"
              onChange={handleFileChange}
            />
          </label>
        </div>
        {error && (
          <div className="mb-6 p-4 rounded-lg bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300">
            {error}
          </div>
        )}

        {result && (
          <div className="space-y-6">
            {result.coords ? (
              <>
                <div className="rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 p-6 shadow-sm">
                  <h2 className="text-lg font-medium text-slate-900 dark:text-slate-100 mb-4">
                    Location
                  </h2>
                  <dl className="grid gap-3 text-sm">
                    <div className="flex justify-between">
                      <dt className="text-slate-500">Latitude</dt>
                      <dd className="font-mono">{result.coords[0].toFixed(6)}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-slate-500">Longitude</dt>
                      <dd className="font-mono">{result.coords[1].toFixed(6)}</dd>
                    </div>
                    {result.city && (
                      <div className="flex justify-between">
                        <dt className="text-slate-500">City</dt>
                        <dd>{result.city}</dd>
                      </div>
                    )}
                    {result.state && (
                      <div className="flex justify-between">
                        <dt className="text-slate-500">State</dt>
                        <dd>{result.state}</dd>
                      </div>
                    )}
                    {result.country && (
                      <div className="flex justify-between">
                        <dt className="text-slate-500">Country</dt>
                        <dd>{result.country}</dd>
                      </div>
                    )}
                  </dl>
                  {result.url && (
                    <a
                      href={result.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="mt-4 inline-flex items-center gap-2 text-sm text-blue-600 dark:text-blue-400 hover:underline"
                    >
                      Open in Google Maps
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                      </svg>
                    </a>
                  )}
                </div>

                <div className="rounded-xl overflow-hidden border border-slate-200 dark:border-slate-700 shadow-sm">
                  <iframe
                    src={result.embedUrl}
                    width="100%"
                    height="550"
                    style={{ border: 0 }}
                    allowFullScreen
                    loading="lazy"
                    referrerPolicy="no-referrer-when-downgrade"
                    title="Google Maps"
                  />
                </div>
              </>
            ) : (
              <p className="text-slate-500">No coordinates found in the data.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
