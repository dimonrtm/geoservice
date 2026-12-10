import { flushPromises, mount } from "@vue/test-utils";
import { expect, it, vi } from "vitest";
import WorkOrderPreviewView from "./WorkOrderPreview.vue";
import {
  fetchWorkOrderPreview,
  fetchWorkOrderSketchImage,
} from "@/api/networkRead";
import type { WorkOrderPreview } from "@/contracts/networkRead";

vi.mock("@/components/map/NetworkReadMap.vue", () => ({
  default: { name: "NetworkReadMap", template: "<div />" },
}));
vi.mock("@/api/networkRead", () => ({
  fetchWorkOrderPreview: vi.fn(),
  fetchWorkOrderSketchImage: vi.fn(),
}));
it("ignores the previous order response after selection changes", async () => {
  let resolvePreviousWorkOrderPreview!: (
    workOrderPreview: WorkOrderPreview,
  ) => void;
  vi.mocked(fetchWorkOrderPreview)
    .mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          resolvePreviousWorkOrderPreview = resolve;
        }),
    )
    .mockRejectedValueOnce(new Error("absent"));
  const workOrderPreviewView = mount(WorkOrderPreviewView, {
    props: { workOrderId: "a" },
    global: { stubs: { NetworkReadMap: true } },
  });
  await workOrderPreviewView.setProps({ workOrderId: "b" });
  await flushPromises();
  resolvePreviousWorkOrderPreview({ workOrderId: "a" } as WorkOrderPreview);
  await flushPromises();
  expect(
    workOrderPreviewView.findComponent({ name: "NetworkReadMap" }).exists(),
  ).toBe(false);
  expect(workOrderPreviewView.get("[role=alert]").text()).toMatch(/наряд/i);
});

it.each(["change order", "leave screen"])(
  "discards a late sketch download on %s",
  async (navigationAction) => {
    const sketch = {
      id: "sketch",
      revision: 1,
      featureId: "line",
      vertexIndex: 1,
      srid: 4326 as const,
      target: [65.525, 44.8215] as [number, number],
    };
    vi.mocked(fetchWorkOrderPreview).mockResolvedValue({
      workOrderId: "a",
      status: "assigned",
      sketch,
      defaultStateId: "snapshot",
      baseNetworkRevision: 1,
      associations: [],
      aoi: { type: "Polygon", coordinates: [] },
      features: { type: "FeatureCollection", features: [] },
    });
    let resolveSketchImageDownload!: (sketchImage: Blob) => void;
    vi.mocked(fetchWorkOrderSketchImage).mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          resolveSketchImageDownload = resolve;
        }),
    );
    const workOrderPreviewView = mount(WorkOrderPreviewView, {
      props: { workOrderId: "a" },
      global: { stubs: { NetworkReadMap: true } },
    });
    await flushPromises();
    expect(workOrderPreviewView.text()).toContain("65.525, 44.8215");
    await workOrderPreviewView.get("button").trigger("click");
    const sketchImageRequestSignal = vi.mocked(fetchWorkOrderSketchImage).mock
      .lastCall?.[2];
    expect(sketchImageRequestSignal?.aborted).toBe(false);
    if (navigationAction === "change order")
      await workOrderPreviewView.setProps({ workOrderId: "b" });
    else workOrderPreviewView.unmount();
    expect(sketchImageRequestSignal?.aborted).toBe(true);
    resolveSketchImageDownload(new Blob(["<svg/>"]));
    await flushPromises();
    if (navigationAction === "change order") {
      expect(workOrderPreviewView.find("img").exists()).toBe(false);
      workOrderPreviewView.unmount();
    }
  },
);
