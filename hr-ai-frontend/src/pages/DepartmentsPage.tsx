import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Building2, Plus, Trash2 } from "lucide-react";
import { departmentsApi } from "../api/departments";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";
import { apiErrorMessage } from "../api/client";

export default function DepartmentsPage() {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  const list = useQuery({ queryKey: ["departments"], queryFn: departmentsApi.list });

  const create = useMutation({
    mutationFn: departmentsApi.create,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["departments"] }); setOpen(false); setName(""); setDescription(""); },
  });
  const remove = useMutation({
    mutationFn: departmentsApi.remove,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["departments"] }),
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Departments</h1>
          <p className="text-sm text-ink-500">Organise your teams into departments.</p>
        </div>
        <Button onClick={() => setOpen(true)}><Plus size={16} /> New department</Button>
      </div>

      <div className="card">
        {list.isLoading ? (
          <Spinner />
        ) : list.data?.length === 0 ? (
          <EmptyState icon={<Building2 size={20} />} title="No departments yet" description="Create your first department." action={<Button onClick={() => setOpen(true)}><Plus size={16}/>New department</Button>} />
        ) : (
          <ul className="divide-y divide-ink-100">
            {list.data?.map((d) => (
              <li key={d.id} className="flex items-center justify-between px-4 py-3">
                <div>
                  <p className="text-sm font-medium text-ink-900">{d.name}</p>
                  <p className="text-xs text-ink-500">{d.description || "No description"}</p>
                </div>
                <Button variant="ghost" onClick={() => { if (confirm("Delete department?")) remove.mutate(d.id); }}>
                  <Trash2 size={15} />
                </Button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <Modal
        open={open}
        onClose={() => setOpen(false)}
        title="New department"
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button>
            <Button loading={create.isPending} onClick={() => create.mutate({ name, description })}>Create</Button>
          </>
        }
      >
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}
        <div className="space-y-3">
          <Input label="Name" value={name} onChange={(e) => setName(e.target.value)} />
          <Input label="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        </div>
      </Modal>
    </div>
  );
}