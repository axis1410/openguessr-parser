import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function Health() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    const fetchHealth = async () => {
      try {
        const res = await fetch(`${API_URL}/health`);
        if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
        const data = await res.json();
        if (!cancelled) setHealth(data);
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    fetchHealth();
    return () => { cancelled = true; };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200">
      <div className="max-w-2xl mx-auto px-6 py-12">
        <h1 className="text-3xl font-semibold text-slate-900 dark:text-slate-100 mb-2">
          Server Health
        </h1>
        <p className="text-slate-600 dark:text-slate-400 mb-8">
          API base: {API_URL}
        </p>
        {loading && (
          <p className="text-slate-500">Checking…</p>
        )}
        {error && (
          <div className="rounded-xl border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20 p-6">
            <p className="font-medium text-red-700 dark:text-red-300">Error</p>
            <p className="text-sm text-red-600 dark:text-red-400 mt-1">{error}</p>
            <p className="text-xs text-slate-500 mt-2">Ensure the server is running and CORS allows this origin.</p>
          </div>
        )}
        {health && !loading && (
          <div className="rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 p-6 shadow-sm">
            <dl className="grid gap-3">
              <div className="flex justify-between">
                <dt className="text-slate-500">Status</dt>
                <dd>
                  <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-sm font-medium bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300">
                    <span className="w-2 h-2 rounded-full bg-green-500" />
                    {health.status}
                  </span>
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Version</dt>
                <dd className="font-mono">{health.version}</dd>
              </div>
            </dl>
          </div>
        )}
        <a
          href="/"
          className="mt-6 inline-block text-sm text-blue-600 dark:text-blue-400 hover:underline"
        >
          ← Back to parser
        </a>
      </div>
    </div>
  );
}
