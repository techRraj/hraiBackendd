import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Briefcase, Plus } from "lucide-react";
import { recruitmentApi } from "../api/recruitment";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";
import { apiErrorMessage } from "../api/client";

export default function RecruitmentPage() {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ title: "", description: "", location: "" });

  const jobs = useQuery({ queryKey: ["jobs"], queryFn: recruitmentApi.jobs });
  const create = useMutation({
    mutationFn: recruitmentApi.createJob,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["jobs"] }); setOpen(false); setForm({ title: "", description: "", location: "" }); },
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Recruitment</h1>
          <p className="text-sm text-ink-500">Post jobs and manage hiring.</p>
        </div>
        <Button onClick={() => setOpen(true)}><Plus size={16} /> New job</Button>
      </div>

      <div className="card">
        {jobs.isLoading ? (
          <Spinner />
        ) : jobs.data?.length === 0 ? (
          <EmptyState icon={<Briefcase size={20} />} title="No open positions" description="Create a job posting to start hiring." action={<Button onClick={() => setOpen(true)}><Plus size={16}/>New job</Button>} />
        ) : (
          <ul className="divide-y divide-ink-100">
            {jobs.data?.map((j) => (
              <li key={j.id} className="px-4 py-4">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-sm font-medium text-ink-900">{j.title}</p>
                    <p className="text-xs text-ink-500">{j.location || "Remote"} · {j.is_open ? "Open" : "Closed"}</p>
                    <p className="mt-2 line-clamp-2 text-sm text-ink-600">{j.description}</p>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="New job"
        footer={<>
          <Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button>
          <Button loading={create.isPending} onClick={() => create.mutate(form)}>Create</Button>
        </>}>
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}
        <div className="space-y-3">
          <Input label="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <Input label="Location" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
          <div>
            <label className="label">Description</label>
            <textarea className="input min-h-[120px]" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </div>
        </div>
      </Modal>
    </div>
  );
}