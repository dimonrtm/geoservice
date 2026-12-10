import { mount, flushPromises } from "@vue/test-utils";
import { expect, it, vi } from "vitest";
import OfficialNetworkView from "./OfficialNetworkView.vue";
import { fetchOfficialNetwork } from "@/api/networkRead";

vi.mock("@/components/map/NetworkReadMap.vue", () => ({
  default: { name: "NetworkReadMap", template: "<div />" },
}));
vi.mock("@/api/networkRead", () => ({ fetchOfficialNetwork: vi.fn() }));
it("shows connected devices on either side of the selected line", async () => {
  const feederFeatures = ["L-003", "D-002", "D-003"].map((assetCode) => ({
    type: "Feature" as const,
    id: assetCode,
    properties: {
      assetCode,
      featureType: assetCode === "L-003" ? "line" : "device",
      name: assetCode,
    },
    geometry: { type: "Point" as const, coordinates: [65, 44] },
  }));
  vi.mocked(fetchOfficialNetwork).mockResolvedValue({
    id: "f",
    code: "f",
    networkRevision: 1,
    network: { type: "FeatureCollection", features: feederFeatures },
    associations: [
      {
        id: "1",
        fromFeatureId: "D-002",
        toFeatureId: "L-003",
        associationType: "connectivity",
        version: 1,
      },
      {
        id: "2",
        fromFeatureId: "L-003",
        toFeatureId: "D-003",
        associationType: "connectivity",
        version: 1,
      },
    ],
  });
  const officialNetworkView = mount(OfficialNetworkView, {
    props: { feederId: "f" },
    global: { stubs: { NetworkReadMap: true } },
  });
  await flushPromises();
  await officialNetworkView.get("select").setValue("L-003");
  expect(officialNetworkView.get("[data-test=connections]").text()).toContain(
    "D-002",
  );
  expect(officialNetworkView.get("[data-test=connections]").text()).toContain(
    "D-003",
  );
});
