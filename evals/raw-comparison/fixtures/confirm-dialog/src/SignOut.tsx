import { useState } from "react";
import { ConfirmDialog } from "./ConfirmDialog.tsx";

export function SignOut({ signOut }: { signOut: () => void }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>Sign out</button>
      <ConfirmDialog open={open} title="Sign out?" onConfirm={signOut} onClose={() => setOpen(false)} />
    </>
  );
}
