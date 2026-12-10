import { http } from "./http";
import {
  parseOfficialNetwork,
  parseWorkOrderPreview,
  type WorkOrderSketchRevision,
} from "@/contracts/networkRead";

export async function fetchOfficialNetwork(
  feederId: string,
  signal: AbortSignal,
) {
  const { data: officialNetwork } = await http.get<unknown>(
    `/api/v1/official-network/feeders/${encodeURIComponent(feederId)}`,
    { signal },
  );
  return parseOfficialNetwork(officialNetwork, feederId);
}
export async function fetchWorkOrderPreview(
  workOrderId: string,
  signal: AbortSignal,
) {
  const { data: workOrderPreview } = await http.get<unknown>(
    `/api/v1/work-orders/${encodeURIComponent(workOrderId)}/preview`,
    { signal },
  );
  return parseWorkOrderPreview(workOrderPreview, workOrderId);
}
export async function fetchWorkOrderSketchImage(
  workOrderId: string,
  sketchRevision: WorkOrderSketchRevision,
  signal: AbortSignal,
): Promise<Blob> {
  const { data: sketchImage } = await http.get<Blob>(
    `/api/v1/work-orders/${encodeURIComponent(workOrderId)}/sketches/${encodeURIComponent(sketchRevision.id)}/revisions/${sketchRevision.revision}`,
    { signal, responseType: "blob" },
  );
  if (
    !(sketchImage instanceof Blob) ||
    sketchImage.type.split(";")[0] !== "image/svg+xml"
  )
    throw new Error("Не удалось прочитать эскиз.");
  return sketchImage;
}
