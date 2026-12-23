import { useState } from "react";
import { ConfirmDialog } from "./ConfirmDialog.tsx";

type Props = { items: string[]; archive: (item: string) => number };

/** One dialog shared by every row. `archive` returns how many items are left. */
export function ArchiveList({ items, archive }: Props) {
  const [target, setTarget] = useState<string | null>(null);
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>
          {item} <button type="button" onClick={() => setTarget(item)}>Archive {item}</button>
        </li>
      ))}
      <ConfirmDialog
        open={target !== null}
        title={`Archive ${target}?`}
        confirmLabel="Archive"
        onConfirm={() => target !== null && archive(target)}
        onClose={() => setTarget(null)}
      />
    </ul>
  );
}
