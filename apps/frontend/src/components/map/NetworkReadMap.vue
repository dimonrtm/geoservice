<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from "vue";
import { LngLatBounds, type MapMouseEvent } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { Position, Polygon, MultiPolygon } from "geojson";
import type {
  NetworkFeatureCollection,
  WorkOrderSketchRevision,
} from "@/contracts/networkRead";
import { useMapInstance } from "@/composables/map/useMapInstance";

const props = defineProps<{
  networkFeatureCollection: NetworkFeatureCollection;
  workArea?: Polygon | MultiPolygon;
  sketchRevision?: WorkOrderSketchRevision | null;
  selectedFeatureId?: string | null;
}>();
const emit = defineEmits<{ selectFeature: [featureId: string] }>();
const mapContainer = ref<HTMLDivElement | null>(null);
const { map, createMap, destroyMap } = useMapInstance(mapContainer, {
  version: 8,
  sources: {},
  layers: [
    {
      id: "background",
      type: "background",
      paint: { "background-color": "#edf3f4" },
    },
  ],
});
const mapLoadFailed = ref(false);
const isMapReady = ref(false);
let mapResizeObserver: ResizeObserver | undefined;

function extendBoundsWithCoordinates(
  bounds: LngLatBounds,
  coordinates: Position | Position[] | Position[][] | Position[][][],
) {
  if (
    typeof coordinates[0] === "number" &&
    typeof coordinates[1] === "number"
  ) {
    bounds.extend([coordinates[0], coordinates[1]]);
  } else {
    for (const nestedCoordinates of coordinates)
      if (Array.isArray(nestedCoordinates))
        extendBoundsWithCoordinates(bounds, nestedCoordinates);
  }
}
function selectFeatureAtPoint(event: MapMouseEvent) {
  const feature = map.value?.queryRenderedFeatures(event.point, {
    layers: ["read-points", "read-lines", "read-line-hit", "read-areas"],
  })[0];
  if (feature?.id !== undefined) emit("selectFeature", String(feature.id));
}
function highlightSelectedFeature() {
  if (map.value?.getLayer("read-selection"))
    map.value.setFilter("read-selection", [
      "==",
      ["get", "networkFeatureId"],
      props.selectedFeatureId ?? "",
    ]);
}
watch(() => props.selectedFeatureId, highlightSelectedFeature);
onMounted(async () => {
  try {
    const networkMap = await createMap();
    if (!networkMap) return;
    networkMap.addSource("read-network", {
      type: "geojson",
      promoteId: "networkFeatureId",
      data: {
        type: "FeatureCollection",
        features: props.networkFeatureCollection.features.map((feature) => ({
          ...feature,
          properties: { ...feature.properties, networkFeatureId: feature.id },
        })),
      },
    });
    networkMap.addLayer({
      id: "read-areas",
      type: "fill",
      source: "read-network",
      filter: ["==", ["geometry-type"], "Polygon"],
      paint: { "fill-color": "#4b8990", "fill-opacity": 0.22 },
    });
    networkMap.addLayer({
      id: "read-line-hit",
      type: "line",
      source: "read-network",
      filter: ["==", ["geometry-type"], "LineString"],
      paint: { "line-width": 16, "line-opacity": 0 },
    });
    networkMap.addLayer({
      id: "read-lines",
      type: "line",
      source: "read-network",
      filter: ["==", ["geometry-type"], "LineString"],
      paint: { "line-color": "#145275", "line-width": 4 },
    });
    networkMap.addLayer({
      id: "read-selection",
      type: "line",
      source: "read-network",
      paint: { "line-color": "#ca592b", "line-width": 6 },
    });
    highlightSelectedFeature();
    networkMap.addLayer({
      id: "read-points",
      type: "circle",
      source: "read-network",
      filter: ["==", ["geometry-type"], "Point"],
      paint: {
        "circle-radius": 5,
        "circle-color": "#fff",
        "circle-stroke-color": "#145275",
        "circle-stroke-width": 2,
      },
    });
    const bounds = new LngLatBounds();
    if (props.workArea) {
      extendBoundsWithCoordinates(bounds, props.workArea.coordinates);
      networkMap.addSource("read-boundary", {
        type: "geojson",
        data: { type: "Feature", geometry: props.workArea, properties: {} },
      });
      networkMap.addLayer({
        id: "read-boundary",
        type: "line",
        source: "read-boundary",
        paint: {
          "line-width": 1,
          "line-dasharray": [4, 3],
          "line-color": "#64748b",
        },
      });
    }
    for (const feature of props.networkFeatureCollection.features) {
      if ("coordinates" in feature.geometry)
        extendBoundsWithCoordinates(bounds, feature.geometry.coordinates);
    }
    if (props.sketchRevision) {
      const sketchTargetCoordinates = props.sketchRevision.target;
      bounds.extend(sketchTargetCoordinates);
      networkMap.addSource("read-target", {
        type: "geojson",
        data: {
          type: "Feature",
          properties: {},
          geometry: { type: "Point", coordinates: sketchTargetCoordinates },
        },
      });
      networkMap.addLayer({
        id: "read-target",
        type: "circle",
        source: "read-target",
        paint: {
          "circle-radius": 7,
          "circle-color": "#007766",
          "circle-stroke-color": "#fff",
          "circle-stroke-width": 2,
        },
      });
      const sketchedLine = props.networkFeatureCollection.features.find(
        (networkFeature) =>
          networkFeature.id === props.sketchRevision?.featureId,
      );
      if (sketchedLine?.geometry.type === "LineString") {
        const sketchLineBounds = new LngLatBounds(
          sketchTargetCoordinates,
          sketchTargetCoordinates,
        );
        extendBoundsWithCoordinates(
          sketchLineBounds,
          sketchedLine.geometry.coordinates,
        );
        networkMap.fitBounds(sketchLineBounds, {
          padding: 48,
          maxZoom: 17,
          duration: 0,
        });
      }
    } else if (!bounds.isEmpty())
      networkMap.fitBounds(bounds, { padding: 40, maxZoom: 17, duration: 0 });
    networkMap.on("click", selectFeatureAtPoint);
    networkMap.once("idle", () => {
      isMapReady.value = true;
    });
    mapResizeObserver = new ResizeObserver(() => networkMap.resize());
    if (mapContainer.value) mapResizeObserver.observe(mapContainer.value);
  } catch {
    mapLoadFailed.value = true;
  }
});
onBeforeUnmount(() => {
  mapResizeObserver?.disconnect();
  destroyMap();
});
</script>
<template>
  <div
    ref="mapContainer"
    class="readMap"
    aria-label="Карта сети"
    :data-map-ready="isMapReady"
  >
    <p v-if="mapLoadFailed" role="alert">Не удалось открыть карту участка.</p>
  </div>
</template>
<style scoped>
.readMap {
  flex: 1;
  min-height: 240px;
  position: relative;
  background: #ecf2f2;
}
.readMap p {
  position: absolute;
  z-index: 1;
  inset: 1em auto auto 1em;
  background: white;
  padding: 0.5em;
}
</style>
