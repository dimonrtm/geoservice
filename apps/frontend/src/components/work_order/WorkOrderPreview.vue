<script setup lang="ts">
import {
  defineAsyncComponent,
  onBeforeUnmount,
  ref,
  shallowRef,
  watch,
} from "vue";
import {
  fetchWorkOrderPreview,
  fetchWorkOrderSketchImage,
} from "@/api/networkRead";
import type { WorkOrderPreview } from "@/contracts/networkRead";
const props = defineProps<{ workOrderId: string }>();
const NetworkReadMap = defineAsyncComponent(
  () => import("@/components/map/NetworkReadMap.vue"),
);
const workOrderPreview = shallowRef<WorkOrderPreview | null>(null);
const previewLoadFailed = ref(false);
const sketchImageLoadFailed = ref(false);
const isSketchImageLoading = ref(false);
const sketchImageUrl = ref("");
const previewReloadCount = ref(0);
let activeSketchImageRequest: AbortController | null = null;
function closeSketchImage() {
  activeSketchImageRequest?.abort();
  activeSketchImageRequest = null;
  if (sketchImageUrl.value) URL.revokeObjectURL(sketchImageUrl.value);
  sketchImageUrl.value = "";
  isSketchImageLoading.value = false;
  sketchImageLoadFailed.value = false;
}
watch(
  [() => props.workOrderId, previewReloadCount],
  async ([workOrderId], _, onCleanup) => {
    const previewRequest = new AbortController();
    onCleanup(() => {
      previewRequest.abort();
      closeSketchImage();
    });
    workOrderPreview.value = null;
    previewLoadFailed.value = false;
    try {
      const loadedWorkOrderPreview = await fetchWorkOrderPreview(
        workOrderId,
        previewRequest.signal,
      );
      if (!previewRequest.signal.aborted)
        workOrderPreview.value = loadedWorkOrderPreview;
    } catch {
      if (!previewRequest.signal.aborted) previewLoadFailed.value = true;
    }
  },
  { immediate: true, flush: "sync" },
);
async function openSketchImage() {
  const displayedWorkOrderPreview = workOrderPreview.value;
  if (!displayedWorkOrderPreview?.sketch) return;
  closeSketchImage();
  const sketchImageRequest = new AbortController();
  activeSketchImageRequest = sketchImageRequest;
  isSketchImageLoading.value = true;
  try {
    const sketchImage = await fetchWorkOrderSketchImage(
      displayedWorkOrderPreview.workOrderId,
      displayedWorkOrderPreview.sketch,
      sketchImageRequest.signal,
    );
    if (!sketchImageRequest.signal.aborted)
      sketchImageUrl.value = URL.createObjectURL(sketchImage);
  } catch {
    if (!sketchImageRequest.signal.aborted) sketchImageLoadFailed.value = true;
  } finally {
    if (!sketchImageRequest.signal.aborted) isSketchImageLoading.value = false;
  }
}
onBeforeUnmount(closeSketchImage);
</script>
<template>
  <section class="preview" aria-label="Карта участка наряда">
    <p v-if="previewLoadFailed" role="alert">
      Не удалось открыть исходные данные наряда.
      <button @click="previewReloadCount++">Повторить</button>
    </p>
    <p v-else-if="!workOrderPreview" role="status">Загружаем участок…</p>
    <template v-else>
      <div v-if="workOrderPreview.sketch" class="tools">
        <span class="target"
          ><i aria-hidden="true"></i>Цель по эскизу ·
          {{ workOrderPreview.sketch.target.join(", ") }}</span
        >
        <button
          v-if="!sketchImageUrl"
          :disabled="isSketchImageLoading"
          @click="openSketchImage"
        >
          Открыть эскиз
        </button>
        <button v-else @click="closeSketchImage">Закрыть эскиз</button>
        <span v-if="sketchImageLoadFailed" role="alert"
          >Не удалось загрузить эскиз.</span
        >
      </div>
      <img
        v-if="sketchImageUrl"
        class="sketch"
        :src="sketchImageUrl"
        alt="Учебный эскиз исправления изгиба линии"
      />
      <NetworkReadMap
        :network-feature-collection="workOrderPreview.features"
        :work-area="workOrderPreview.aoi"
        :sketch-revision="workOrderPreview.sketch"
      />
    </template>
  </section>
</template>
<style scoped>
.preview {
  flex: 1;
  min-height: 240px;
  display: flex;
  flex-direction: column;
}
.tools {
  display: flex;
  gap: 14px;
  align-items: center;
  flex-wrap: wrap;
  padding: 10px 16px;
  background: #f3f8f8;
}
.target {
  display: flex;
  align-items: center;
  gap: 7px;
}
.target i {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #007766;
}
.tools button {
  background: #fff;
  border: 1px solid #9facb5;
  padding: 7px 12px;
  border-radius: 5px;
  color: #193b4a;
  cursor: pointer;
}
.sketch {
  display: block;
  align-self: flex-start;
  max-width: 100%;
  max-height: 38vh;
  object-fit: contain;
}
.preview > p {
  margin: 12px 16px;
}
</style>
