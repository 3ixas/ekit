type Props = {
  open: boolean;
  title: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onClose: () => void;
};

export function ConfirmDialog({ open, title, confirmLabel = "Confirm", onConfirm, onClose }: Props) {
  if (!open) return null;
  return (
    <div role="dialog" aria-modal="true" aria-label={title}>
      <h2>{title}</h2>
      <button type="button" onClick={onClose}>Cancel</button>
      <button
        type="button"
        onClick={() => {
          onConfirm();
          onClose();
        }}
      >
        {confirmLabel}
      </button>
    </div>
  );
}
