<script setup lang="ts">
import { getEditorRuntime } from "@/editor/editorRuntime";
const workflow = getEditorRuntime().workflow;
import WorkspaceNavigationDialog from "@/components/workspace/WorkspaceNavigationDialog.vue";
import { LogOut } from "@lucide/vue";
import { computed, onMounted, onUnmounted } from "vue";

import ActionableError from "./components/ActionableError.vue";
import EditorWorkOrdersView from "./components/work_order/EditorWorkOrdersView.vue";
import LoginScreen from "./components/LoginScreen.vue";
import ReviewerHome from "./components/ReviewerHome.vue";
import UiButton from "@/components/ui/UiButton.vue";
import UiIconButton from "@/components/ui/UiIconButton.vue";
import type { ErrorActionId } from "@/contracts/api-error";
import { getRoleLabel, isEditorRole } from "@/domain/authRole";
import { appName, officialFeederId } from "@/config/app";
import OfficialNetworkView from "@/components/official_network/OfficialNetworkView.vue";
import { useEditorNavigationStore } from "@/stores/editor_navigation/editorNavigation";
import { useAuthStore } from "@/stores/auth";
import "./assets/main.css";

const auth = useAuthStore();
const editorNavigation = useEditorNavigationStore();

const userLabel = computed(() => {
  if (!auth.user) {
    return "";
  }

  return `${auth.user.email} (${getRoleLabel(auth.user.role)})`;
});

const showEditorWorkspace = computed(
  () => auth.user !== null && isEditorRole(auth.user.role),
);

onMounted(() => {
  auth.startBrowserSessionSync();
  if (!auth.isReady && !auth.isRestoring) {
    void auth.restoreSession();
  }
});
onUnmounted(() => auth.stopBrowserSessionSync());

function handleSessionErrorAction(actionId: ErrorActionId): void {
  if (actionId === "retry") {
    void auth.restoreSession();
    return;
  }
  if (actionId === "sign-in") {
    auth.dismissSessionError();
  }
}

async function handleSessionLogout(): Promise<void> {
  const ended = await auth.logout();
  if (!ended && !auth.sessionId) auth.dismissSessionError();
}
</script>

<template>
  <WorkspaceNavigationDialog />
  <div class="page">
    <div v-if="!auth.isReady || auth.isRestoring" class="statusScreen">
      <div class="statusCard">
        <div class="statusTitle">Восстановление сессии</div>
        <div class="statusText">
          Проверяем текущий вход перед загрузкой карты.
        </div>
      </div>
    </div>

    <div v-else-if="auth.sessionError" class="statusScreen">
      <div class="statusCard">
        <div class="statusTitle">Не удалось восстановить сессию</div>
        <ActionableError
          :presentation="auth.sessionError"
          @action="handleSessionErrorAction"
        />
        <div class="statusActions">
          <UiButton
            :icon="LogOut"
            variant="secondary"
            data-test="session-logout"
            @click="handleSessionLogout"
          >
            Выйти
          </UiButton>
        </div>
      </div>
    </div>

    <div v-else-if="auth.isAuthenticated" class="authedPage">
      <div class="topBar">
        <div class="identityBlock">
          <div class="identityLabel">Выполнен вход</div>
          <div class="identityValue">{{ userLabel }}</div>
        </div>
        <div class="logoutControls">
          <button
            v-if="
              officialFeederId && !editorNavigation.isOfficialNetworkVisible
            "
            class="networkLink"
            @click="workflow.requestNavigation({ kind: 'official-network' })"
          >
            Официальная сеть
          </button>
          <button
            v-else-if="officialFeederId"
            class="networkLink"
            @click="editorNavigation.returnToRoleHome()"
          >
            {{ showEditorWorkspace ? "Мои наряды" : "Проверка изменений" }}
          </button>
          <div class="logoutDesktop">
            <UiButton
              :icon="LogOut"
              variant="secondary"
              data-test="logout-desktop"
              @click="workflow.requestNavigation({ kind: 'logout' })"
            >
              Выйти
            </UiButton>
          </div>
          <div class="logoutMobile">
            <UiIconButton
              :icon="LogOut"
              label="Выйти"
              :tooltip="`Выйти из ${appName}`"
              tooltip-align="end"
              variant="secondary"
              data-test="logout-mobile"
              @click="workflow.requestNavigation({ kind: 'logout' })"
            />
          </div>
        </div>
      </div>

      <div class="content">
        <ActionableError
          v-if="auth.logoutError"
          :presentation="auth.logoutError"
        />
        <OfficialNetworkView
          v-if="officialFeederId && editorNavigation.isOfficialNetworkVisible"
          :key="auth.sessionEpoch"
          :feeder-id="officialFeederId"
        />
        <EditorWorkOrdersView v-else-if="showEditorWorkspace" class="mapSlot" />
        <ReviewerHome v-else />
      </div>
    </div>

    <div v-else class="content authContent">
      <LoginScreen />
    </div>
  </div>
</template>

<style scoped>
.page {
  height: 100%;
  width: 100%;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.authedPage {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.topBar {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(15, 23, 42, 0.08);
  background: rgba(255, 255, 255, 0.96);
}

.identityBlock {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.identityLabel {
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #64748b;
}

.identityValue {
  font-size: 14px;
  font-weight: 600;
  color: #0f172a;
  word-break: break-word;
}

.content {
  flex: 1 1 auto;
  min-height: 0;
  position: relative;
  overflow: hidden;
}

.authContent {
  background: #f6f8fb;
}

.mapSlot {
  height: 100%;
  width: 100%;
  min-height: 0;
}

.statusScreen {
  flex: 1 1 auto;
  display: grid;
  place-items: center;
  padding: 24px;
  background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
}

.statusCard {
  width: min(100%, 420px);
  display: grid;
  gap: 12px;
  padding: 24px;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 20px 40px rgba(15, 23, 42, 0.1);
}

.statusTitle {
  font-size: 24px;
  font-weight: 700;
  color: #0f172a;
}

.statusText {
  font-size: 14px;
  line-height: 1.5;
  color: #475569;
}

.statusActions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.logoutControls {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
}
.networkLink {
  padding: 8px 12px;
  border: 1px solid #91a3ae;
  border-radius: 6px;
  background: white;
  color: #193b4a;
  cursor: pointer;
}

.logoutDesktop {
  display: block;
}

.logoutMobile {
  display: none;
}

@media (max-width: 760px) {
  .topBar {
    gap: 12px;
    padding: 10px 12px;
  }

  .logoutDesktop {
    display: none;
  }

  .logoutMobile {
    display: block;
  }
}
</style>
