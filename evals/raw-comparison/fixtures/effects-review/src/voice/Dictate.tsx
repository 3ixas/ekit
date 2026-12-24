import { Mic } from "lucide-react";
import { useState } from "react";

export function Dictate({ onStream }: { onStream: (stream: MediaStream) => void }) {
  const [isRecording, setIsRecording] = useState(false);
  const start = async () => {
    onStream(await navigator.mediaDevices.getUserMedia({ audio: true }));
    setIsRecording(true);
  };
  return (
    <button onClick={start} aria-pressed={isRecording}>
      <Mic /> {isRecording ? "Listening…" : "Ask out loud"}
    </button>
  );
}
