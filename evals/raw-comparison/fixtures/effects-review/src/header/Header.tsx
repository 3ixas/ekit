export function Header() {
  return (
    <header className="flex items-center gap-2 border-b p-3">
      <a href="/">Study helper</a>
      <a href="/pricing" className="rounded-lg bg-black px-3 py-2 text-white">Get Pro</a>
      <a href="/gift" className="rounded-lg bg-black px-3 py-2 text-white">Gift Pro</a>
    </header>
  );
}
