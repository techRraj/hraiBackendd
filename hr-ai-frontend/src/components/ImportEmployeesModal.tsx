import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Download, Upload } from "lucide-react";
import { api, apiErrorMessage } from "../api/client";
import { Button } from "./ui/Button";
import { Modal } from "./ui/Modal";

export function ImportEmployeesModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const qc = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<{ ok: number; errors: { row: number; error: string; email?: string }[] } | null>(null);
  const [err, setErr] = useState("");

  const upload = useMutation({
    mutationFn: async () => {
      const fd = new FormData();
      fd.append("file", file!);
      return (await api.post("/employees/import/csv", fd, { headers: { "Content-Type": "multipart/form-data" } })).data;
    },
    onSuccess: (data) => { setResult(data); qc.invalidateQueries({ queryKey: ["employees"] }); },
    onError: (e) => setErr(apiErrorMessage(e)),
  });

  const downloadTemplate = async () => {
    const res = await api.get("/employees/import/template", { responseType: "blob" });
    const url = URL.createObjectURL(res.data as Blob);
    const a = document.createElement("a");
    a.href = url; a.download = "employee_template.csv";
    document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <Modal open={open} onClose={() => { onClose(); setFile(null); setResult(null); setErr(""); }} title="Import employees from CSV"
      footer={<>
        <Button variant="secondary" onClick={() => { onClose(); setFile(null); setResult(null); setErr(""); }}>Close</Button>
        <Button disabled={!file} loading={upload.isPending} onClick={() => upload.mutate()}>
          <Upload size={15} /> Upload
        </Button>
      </>}>
      <div className="space-y-3">
        <Button variant="secondary" onClick={downloadTemplate}>
          <Download size={15} /> Download template
        </Button>

        <label className="block cursor-pointer rounded-lg border-2 border-dashed border-ink-200 bg-ink-50 px-4 py-6 text-center hover:border-brand-400">
          <Upload size={20} className="mx-auto text-ink-400" />
          <p className="mt-2 text-sm font-medium text-ink-700">{file ? file.name : "Choose a CSV file"}</p>
          <input type="file" accept=".csv" className="hidden" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </label>

        {err && <p className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{err}</p>}

        {result && (
          <div className="space-y-2">
            <p className="rounded-md bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
              Imported {result.ok} employees successfully.
            </p>
            {result.errors.length > 0 && (
              <div className="max-h-60 overflow-y-auto rounded-md border border-amber-200 bg-amber-50">
                <p className="border-b border-amber-200 px-3 py-2 text-xs font-medium text-amber-800">
                  {result.errors.length} row(s) failed
                </p>
                <ul className="divide-y divide-amber-200">
                  {result.errors.map((e, i) => (
                    <li key={i} className="px-3 py-2 text-xs text-amber-900">
                      Row {e.row}{e.email ? ` (${e.email})` : ""}: {e.error}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </Modal>
  );
}