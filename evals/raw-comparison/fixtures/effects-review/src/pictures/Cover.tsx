import { ImageGeneration } from "img-fx";

/** The cover of a study guide. Drawing one takes about 20 seconds. */
export function Cover({ isGenerating, url }: { isGenerating: boolean; url?: string }) {
  return <ImageGeneration images={url ? [url] : []} paused={!isGenerating} />;
}
