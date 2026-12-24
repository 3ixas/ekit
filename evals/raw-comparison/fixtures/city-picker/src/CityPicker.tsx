import { useState } from "react";

export type City = { id: string; name: string; country: string; closed?: boolean };
type Props = {
  label: string;
  /** Cities with `closed` set are shown but can't be picked. */
  search: (text: string) => Promise<City[]>;
  onPick: (city: City) => void;
  error?: string;
};

export function CityPicker({ label, search, onPick, error }: Props) {
  const [text, setText] = useState("");
  const [cities, setCities] = useState<City[] | null>(null);
  const [loading, setLoading] = useState(false);

  async function change(next: string) {
    setText(next);
    if (next.trim() === "") return setCities(null);
    setLoading(true);
    setCities(await search(next));
    setLoading(false);
  }

  function pick(city: City) {
    if (city.closed) return;
    setText(city.name);
    setCities(null);
    onPick(city);
  }

  return (
    <div className="picker">
      <div className="picker-label">{label}</div>
      <input className={error ? "picker-input bad" : "picker-input"} placeholder="Search cities" value={text} onChange={(event) => change(event.target.value)} />
      <span className="picker-clear" onClick={() => { setText(""); setCities(null); }}>×</span>
      {loading && <div className="picker-spinner" />}
      {cities && (
        <div className="picker-list">
          {cities.map((city) => (
            <div key={city.id} className={city.closed ? "picker-row closed" : "picker-row"} onClick={() => pick(city)}>
              <b>{city.name}</b> <span>{city.country}</span>
            </div>
          ))}
          {cities.length === 0 && <div className="picker-none">No cities found</div>}
        </div>
      )}
      {error && <div className="picker-error">{error}</div>}
    </div>
  );
}
