<script setup lang="ts">
import { computed, defineAsyncComponent, ref, shallowRef, watch } from "vue";
import { fetchOfficialNetwork } from "@/api/networkRead";
import type { OfficialNetwork } from "@/contracts/networkRead";
const props = defineProps<{ feederId: string }>();
const NetworkReadMap = defineAsyncComponent(
  () => import("@/components/map/NetworkReadMap.vue"),
);
const officialNetwork = shallowRef<OfficialNetwork | null>(null);
const officialNetworkLoadFailed = ref(false);
const selectedFeatureId = ref("");
const officialNetworkReloadCount = ref(0);
watch(
  [() => props.feederId, officialNetworkReloadCount],
  async ([feederId], _, onCleanup) => {
    const networkRequest = new AbortController();
    onCleanup(() => networkRequest.abort());
    selectedFeatureId.value = "";
    officialNetwork.value = null;
    officialNetworkLoadFailed.value = false;
    try {
      const loadedOfficialNetwork = await fetchOfficialNetwork(
        feederId,
        networkRequest.signal,
      );
      if (!networkRequest.signal.aborted)
        officialNetwork.value = loadedOfficialNetwork;
    } catch {
      if (!networkRequest.signal.aborted)
        officialNetworkLoadFailed.value = true;
    }
  },
  { immediate: true },
);
const connectedFeatures = computed(() => {
  const feederNetwork = officialNetwork.value;
  if (!feederNetwork || !selectedFeatureId.value) return [];
  const connectedFeatureIds = new Set<string>();
  for (const association of feederNetwork.associations) {
    if (association.associationType !== "connectivity") continue;
    if (association.fromFeatureId === selectedFeatureId.value)
      connectedFeatureIds.add(association.toFeatureId);
    if (association.toFeatureId === selectedFeatureId.value)
      connectedFeatureIds.add(association.fromFeatureId);
  }
  return feederNetwork.network.features.filter((networkFeature) =>
    connectedFeatureIds.has(networkFeature.id),
  );
});
</script>
<template>
  <section class="officialPage" aria-label="Официальная сеть">
    <aside>
      <h1>Официальная сеть</h1>
      <p v-if="officialNetworkLoadFailed" role="alert">
        Не удалось загрузить сеть.
        <button @click="officialNetworkReloadCount++">Повторить</button>
      </p>
      <p v-else-if="!officialNetwork" role="status">Загружаем фидер…</p>
      <template v-else>
        <p class="revision">Ревизия {{ officialNetwork.networkRevision }}</p>
        <label for="official-object">Объект сети</label>
        <select id="official-object" v-model="selectedFeatureId">
          <option value="">Выберите объект</option>
          <option
            v-for="networkFeature in officialNetwork.network.features"
            :key="networkFeature.id"
            :value="networkFeature.id"
          >
            {{ networkFeature.properties.assetCode }} ·
            {{ networkFeature.properties.name }}
          </option>
        </select>
        <section v-if="selectedFeatureId" data-test="connections">
          <h2>Электрические подключения</h2>
          <ul v-if="connectedFeatures.length">
            <li
              v-for="connectedFeature in connectedFeatures"
              :key="connectedFeature.id"
            >
              <strong>{{ connectedFeature.properties.assetCode }}</strong
              ><br />{{ connectedFeature.properties.name }}
            </li>
          </ul>
          <p v-else>Подключений нет.</p>
        </section>
      </template>
    </aside>
    <NetworkReadMap
      v-if="officialNetwork"
      :network-feature-collection="officialNetwork.network"
      :selected-feature-id="selectedFeatureId"
      @select-feature="selectedFeatureId = $event"
    />
  </section>
</template>
<style scoped>
.officialPage {
  display: flex;
  height: 100%;
  min-height: 0;
  color: #172e40;
}
aside {
  width: min(330px, 36vw);
  box-sizing: border-box;
  padding: 22px 20px;
  overflow: auto;
  background: #f8fafc;
  border-right: 1px solid #d5dee6;
}
h1 {
  font-size: 22px;
  margin: 0 0 6px;
}
h2 {
  font-size: 16px;
  margin-top: 24px;
}
.revision {
  color: #546875;
  margin: 0 0 24px;
}
label {
  display: block;
  font-weight: 600;
  margin: 0 0 8px;
}
select {
  width: 100%;
  padding: 8px;
  background: white;
  border: 1px solid #9facb5;
  border-radius: 5px;
}
ul {
  padding: 0;
  list-style: none;
}
li {
  padding: 9px 0;
  border-bottom: 1px solid #d5dee6;
}
@media (max-width: 700px) {
  .officialPage {
    flex-direction: column;
    overflow: auto;
  }
  aside {
    width: 100%;
    max-height: 42%;
    flex-shrink: 0;
  }
}
</style>
