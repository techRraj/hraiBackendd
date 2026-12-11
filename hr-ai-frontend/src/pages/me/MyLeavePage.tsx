// src/pages/me/MyLeavePage.tsx
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { api } from "../../api/client";
import { Spinner } from "../../components/ui/Spinner";
import { Link } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Badge } from "../../components/ui/Badge";
import { Modal } from "../../components/ui/Modal";
import { Input } from "../../components/ui/Input";

interface LeaveRecord {
  id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  status: "pending" | "approved" | "rejected";
  reason?: string;
}

export default function MyLeavePage() {
  const qc = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [form, setForm] = useState({
    leave_type: "Sick",
    start_date: "",
    end_date: "",
    reason: ""
  });

  const q = useQuery<LeaveRecord[]>({ 
    queryKey: ["me-leave"], 
    queryFn: meApi.leaves 
  });

  const createLeave = useMutation({
    mutationFn: (data: any) => api.post("/leave", data).then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["me-leave"] });
      setIsModalOpen(false);
      setForm({ leave_type: "Sick", start_date: "", end_date: "", reason: "" });
    },
    onError: (err: any) => {
      // ✅ Show exact error from backend (e.g., "No employee record found")
      const msg = err.response?.data?.detail || "Failed to submit leave";
      alert(msg);
    }
  });

  if (q.isLoading) return <Spinner />;

  if (q.isError || !q.data) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-lg font-semibold text-ink-900">No Leave Records Found</h2>
        <p className="mt-2 text-sm text-ink-500 max-w-md">
          Your login account is not linked to an Employee record. This is normal for the super-admin system account.
        </p>
        <Link to="/" className="mt-4"><Button variant="secondary">Back to Dashboard</Button></Link>
      </div>
    );
  }

  const leaves = q.data;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-ink-900">My leave</h1>
        <Button onClick={() => setIsModalOpen(true)}>Request Leave</Button>
      </div>

      <div className="card p-5">
        {leaves.length === 0 ? (
          <p className="text-sm text-ink-500">No leave requests yet.</p>
        ) : (
          <ul className="divide-y divide-ink-100">
            {leaves.map((l) => (
              <li key={l.id} className="flex items-center justify-between py-3">
                <div>
                  <p className="text-sm font-medium text-ink-900">{l.leave_type}</p>
                  <p className="text-xs text-ink-500">{l.start_date} → {l.end_date}</p>
                  {l.reason && <p className="text-xs text-ink-400 italic mt-1">"{l.reason}"</p>}
                </div>
                <Badge tone={l.status === "approved" ? "green" : l.status === "rejected" ? "red" : "yellow"}>
                  {l.status}
                </Badge>
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Request Leave Modal */}
      <Modal 
        open={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        title="Request Leave"
        footer={
          <>
            <Button variant="secondary" onClick={() => setIsModalOpen(false)}>Cancel</Button>
            <Button 
              loading={createLeave.isPending} 
              onClick={() => {
                if (!form.start_date || !form.end_date) {
                  alert("Please select both start and end dates");
                  return;
                }
                // ✅ Only send these 3 fields - NO employee_id
                createLeave.mutate({
                  leave_type: form.leave_type,
                  start_date: form.start_date,
                  end_date: form.end_date,
                  reason: form.reason || ""
                });
              }}
            >
              Submit
            </Button>
          </>
        }
      >
        <div className="space-y-4">
          <div>
            <label className="label">Leave Type</label>
            <select 
              className="input" 
              value={form.leave_type}
              onChange={(e) => setForm({...form, leave_type: e.target.value})}
            >
              <option value="Sick">Sick Leave</option>
              <option value="Casual">Casual Leave</option>
              <option value="Earned">Earned Leave</option>
            </select>
          </div>
          <Input 
            label="Start Date" 
            type="date" 
            value={form.start_date}
            onChange={(e) => setForm({...form, start_date: e.target.value})}
          />
          <Input 
            label="End Date" 
            type="date" 
            value={form.end_date}
            onChange={(e) => setForm({...form, end_date: e.target.value})}
          />
          <div>
            <label className="label">Reason</label>
            <textarea 
              className="input h-24" 
              value={form.reason}
              onChange={(e) => setForm({...form, reason: e.target.value})}
              placeholder="Brief reason for leave..."
            />
          </div>
        </div>
      </Modal>
    </div>
  );
}