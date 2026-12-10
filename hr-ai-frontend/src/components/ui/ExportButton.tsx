import { Download } from "lucide-react";
import { useState } from "react";
import { api } from "../../api/client";
import { Button } from "./Button";

export function ExportButton({
  path,
  filename,
  label = "Export",
}: {
  path: string;
  filename: string;
  label?: string;
}) {
  const [busy, setBusy] = useState(false);

  const download = async () => {
    setBusy(true);
    try {
      const res = await api.get(path, { responseType: "blob" });
      const url = URL.createObjectURL(res.data as Blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } finally {
      setBusy(false);
    }
  };

  return (
    <Button variant="secondary" onClick={download} loading={busy}>
      <Download size={15} /> {label}
    </Button>
  );
}