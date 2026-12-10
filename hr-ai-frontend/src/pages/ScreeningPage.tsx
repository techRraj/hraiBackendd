import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { FileUp, Upload, UserSearch } from "lucide-react";
import { screeningApi, type RankedApplication, type ScreeningResult } from "../api/screening";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";
import { EmptyState } from "../components/ui/EmptyState";
import { apiErrorMessage } from "../api/client";

const scoreTone = (n: number) =>
  n >= 70 ? "green" : n >= 40 ? "yellow" : "red";

export default function ScreeningPage() {
  const jobs = useQuery({ queryKey: ["screening-jobs"], queryFn: screeningApi.jobs });
  const [jobId, setJobId] = useState<number | undefined>();
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ScreeningResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [ranked, setRanked] = useState<RankedApplication[]>([]);

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [saveToDb, setSaveToDb] = useState(false);

  const onScore = async () => {
    if (!jobId || !file) return;
    setBusy(true); setError(""); setResult(null);
    try {
      const r = saveToDb
        ? await screeningApi.upload(jobId, name || file.name, email || "unknown@example.com", file)
        : await screeningApi.score(jobId, file);
      setResult(r);
    } catch (e) {
      setError(apiErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const onRank = async () => {
    if (!jobId) return;
    setBusy(true); setError("");
    try {
      setRanked(await screeningApi.rank(jobId));
    } catch (e) {
      setError(apiErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const mode = useQuery({ queryKey: ["ai-mode"], queryFn: screeningApi.aiMode });

  return (
    <div className="space-y-5">
      <p className="text-xs text-ink-500">
        Scoring mode: <span className="font-medium text-ink-700">{mode.data?.embedding_provider ?? "…"}</span>
      </p>
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Resume screening</h1>
        <p className="text-sm text-ink-500">
          Score resumes against a job and rank all candidates.
        </p>
      </div>

      <div className="card p-5">
        <label className="label">Job posting</label>
        <select
          className="input max-w-lg"
          value={jobId ?? ""}
          onChange={(e) => setJobId(e.target.value ? Number(e.target.value) : undefined)}
        >
          <option value="">Select a job…</option>
          {jobs.data?.map((j) => (
            <option key={j.id} value={j.id}>{j.title}</option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-ink-900">
            <FileUp size={16} /> Score a single resume
          </h2>

          <label
            className="flex cursor-pointer flex-col items-center justify-center rounded-lg border-2
                       border-dashed border-ink-200 bg-ink-50 px-6 py-8 text-center
                       transition hover:border-brand-400 hover:bg-brand-50/30"
          >
            <Upload size={22} className="text-ink-400" />
            <p className="mt-2 text-sm font-medium text-ink-700">
              {file ? file.name : "Click to upload a PDF, DOCX or TXT"}
            </p>
            <p className="mt-1 text-xs text-ink-500">Maximum 10 MB</p>
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              className="hidden"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>

          <label className="mt-3 flex items-center gap-2 text-xs text-ink-600">
            <input type="checkbox" checked={saveToDb} onChange={(e) => setSaveToDb(e.target.checked)} />
            Save as application in database
          </label>

          {saveToDb && (
            <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
              <Input placeholder="Candidate name" value={name} onChange={(e) => setName(e.target.value)} />
              <Input placeholder="Candidate email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
          )}

          <div className="mt-4 flex gap-2">
            <Button onClick={onScore} disabled={!jobId || !file || busy}>
              {busy ? <Spinner size="sm" className="mr-2" /> : null}
              Score resume
            </Button>
            <Button variant="secondary" onClick={onRank} disabled={!jobId || busy}>
              {busy ? <Spinner size="sm" className="mr-2" /> : <UserSearch size={15} className="mr-2" />}
              Rank all candidates
            </Button>
          </div>

          {error && (
            <p className="mt-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}

          {result && (
            <div className="mt-4 rounded-lg border border-ink-200 p-4">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-ink-900">{result.candidate_name || "Resume"}</p>
                <Badge tone={scoreTone(result.final_score) as any}>
                  {result.final_score.toFixed(1)} / 100
                </Badge>
              </div>
              <div className="mt-3 grid grid-cols-2 gap-3 text-xs">
                <div className="rounded bg-ink-50 p-2">
                  <p className="text-ink-500">Semantic</p>
                  <p className="font-semibold text-ink-900">{(result.semantic_score * 100).toFixed(1)}%</p>
                </div>
                <div className="rounded bg-ink-50 p-2">
                  <p className="text-ink-500">Keywords</p>
                  <p className="font-semibold text-ink-900">{(result.keyword_score * 100).toFixed(1)}%</p>
                </div>
              </div>
              {result.matched_keywords.length > 0 && (
                <div className="mt-3">
                  <p className="mb-1 text-xs font-medium text-ink-600">Matched keywords</p>
                  <div className="flex flex-wrap gap-1">
                    {result.matched_keywords.slice(0, 20).map((k) => (
                      <span key={k} className="rounded bg-brand-50 px-2 py-0.5 text-[11px] text-brand-700">
                        {k}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="card p-5">
          <h2 className="mb-3 text-sm font-semibold text-ink-900">Ranked candidates</h2>
          {ranked.length === 0 ? (
            <EmptyState
              icon={<UserSearch size={20} />}
              title="No ranking yet"
              description="Click 'Rank all candidates' to score everyone who applied to this job."
            />
          ) : (
            <ul className="divide-y divide-ink-100">
              {ranked.map((r, idx) => (
                <li key={r.application_id} className="flex items-center justify-between py-3">
                  <div className="flex items-center gap-3">
                    <span className="flex h-7 w-7 items-center justify-center rounded-full bg-ink-100 text-xs font-semibold text-ink-700">
                      {idx + 1}
                    </span>
                    <div>
                      <p className="text-sm font-medium text-ink-900">{r.candidate_name}</p>
                      <p className="text-xs text-ink-500">{r.candidate_email}</p>
                    </div>
                  </div>
                  <Badge tone={scoreTone(r.final_score) as any}>{r.final_score.toFixed(1)}</Badge>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}