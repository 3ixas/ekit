import { useState } from "react";
import { CityPicker, type City } from "./CityPicker.tsx";

type Props = { search: (text: string) => Promise<City[]>; onSubmit: (trip: { from: City; to: City }) => void };

export function TripForm({ search, onSubmit }: Props) {
  const [from, setFrom] = useState<City>();
  const [to, setTo] = useState<City>();
  const [tried, setTried] = useState(false);
  return (
    <form onSubmit={(event) => { event.preventDefault(); setTried(true); if (from && to) onSubmit({ from, to }); }}>
      <CityPicker label="From" search={search} onPick={setFrom} error={tried && !from ? "Pick where you start" : undefined} />
      <CityPicker label="To" search={search} onPick={setTo} error={tried && !to ? "Pick where you're going" : undefined} />
      <button type="submit">Find trips</button>
    </form>
  );
}
