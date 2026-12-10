import type { Polygon, MultiPolygon } from "geojson";
import type {
  EditVersionFeatureCollection,
  EditVersionAssociation,
} from "./edit_version/editVersionMap";
import { isFeatureGeometry } from "./geojson";
import { isPositiveSafeInteger } from "./numbers";
import {
  isXY,
  nonempty,
  record,
  ProtocolError,
} from "./workspace/workspace-edit";

export type NetworkFeatureCollection = EditVersionFeatureCollection;
export type OfficialNetwork = {
  id: string;
  code: string;
  networkRevision: number;
  network: NetworkFeatureCollection;
  associations: EditVersionAssociation[];
};
export type WorkOrderSketchRevision = {
  id: string;
  revision: number;
  featureId: string;
  vertexIndex: number;
  target: [number, number];
  srid: 4326;
};
export type WorkOrderPreview = {
  workOrderId: string;
  status: "assigned" | "in_progress";
  defaultStateId: string;
  baseNetworkRevision: number;
  aoi: Polygon | MultiPolygon;
  features: NetworkFeatureCollection;
  associations: EditVersionAssociation[];
  sketch: WorkOrderSketchRevision | null;
};

function collectValidatedNetworkFeatureIds(
  featureCollection: unknown,
): Set<string> {
  if (
    !record(featureCollection) ||
    featureCollection.type !== "FeatureCollection" ||
    !Array.isArray(featureCollection.features)
  )
    throw new ProtocolError();
  const networkFeatureIds = new Set<string>();
  for (const networkFeature of featureCollection.features) {
    if (
      !record(networkFeature) ||
      networkFeature.type !== "Feature" ||
      !nonempty(networkFeature.id) ||
      networkFeatureIds.has(networkFeature.id) ||
      !isFeatureGeometry(networkFeature.geometry) ||
      !record(networkFeature.properties) ||
      !nonempty(networkFeature.properties.assetCode) ||
      !nonempty(networkFeature.properties.featureType)
    )
      throw new ProtocolError();
    networkFeatureIds.add(networkFeature.id);
  }
  return networkFeatureIds;
}

function validateNetworkAssociations(
  associations: unknown,
  networkFeatureIds: Set<string>,
) {
  if (
    !Array.isArray(associations) ||
    !associations.every(
      (association) =>
        record(association) &&
        nonempty(association.id) &&
        nonempty(association.fromFeatureId) &&
        networkFeatureIds.has(association.fromFeatureId) &&
        nonempty(association.toFeatureId) &&
        networkFeatureIds.has(association.toFeatureId) &&
        nonempty(association.associationType) &&
        isPositiveSafeInteger(association.version),
    )
  )
    throw new ProtocolError();
}

export function parseOfficialNetwork(
  officialNetwork: unknown,
  requestedFeederId: string,
): OfficialNetwork {
  if (
    !record(officialNetwork) ||
    officialNetwork.id !== requestedFeederId ||
    !nonempty(officialNetwork.code) ||
    !isPositiveSafeInteger(officialNetwork.networkRevision)
  )
    throw new ProtocolError();
  validateNetworkAssociations(
    officialNetwork.associations,
    collectValidatedNetworkFeatureIds(officialNetwork.network),
  );
  return officialNetwork as OfficialNetwork;
}

export function parseWorkOrderPreview(
  workOrderPreview: unknown,
  requestedWorkOrderId: string,
): WorkOrderPreview {
  if (
    !record(workOrderPreview) ||
    workOrderPreview.workOrderId !== requestedWorkOrderId ||
    !["assigned", "in_progress"].includes(String(workOrderPreview.status)) ||
    !nonempty(workOrderPreview.defaultStateId) ||
    !isPositiveSafeInteger(workOrderPreview.baseNetworkRevision) ||
    !isFeatureGeometry(workOrderPreview.aoi) ||
    !["Polygon", "MultiPolygon"].includes(workOrderPreview.aoi.type)
  )
    throw new ProtocolError();
  const networkFeatureIds = collectValidatedNetworkFeatureIds(
    workOrderPreview.features,
  );
  validateNetworkAssociations(workOrderPreview.associations, networkFeatureIds);
  const sketchRevision = workOrderPreview.sketch;
  if (
    sketchRevision !== null &&
    (!record(sketchRevision) ||
      !nonempty(sketchRevision.id) ||
      !isPositiveSafeInteger(sketchRevision.revision) ||
      !isPositiveSafeInteger(sketchRevision.vertexIndex) ||
      !nonempty(sketchRevision.featureId) ||
      !networkFeatureIds.has(sketchRevision.featureId) ||
      sketchRevision.srid !== 4326 ||
      !isXY(sketchRevision.target))
  )
    throw new ProtocolError();
  return workOrderPreview as WorkOrderPreview;
}
