import { useState } from "react";
import { ConfirmDialog } from "./ConfirmDialog.tsx";

type Props = {
  projectId: string;
  deleteProject: (id: string) => Promise<void>;
  onDeleted: (id: string) => void;
};

export function DeleteProject({ projectId, deleteProject, onDeleted }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>Delete project</button>
      <ConfirmDialog
        open={open}
        title="Delete this project?"
        confirmLabel="Delete"
        onConfirm={() => {
          deleteProject(projectId).then(() => onDeleted(projectId));
        }}
        onClose={() => setOpen(false)}
      />
    </>
  );
}
