---
title: Code_wiki
type: index
status: active
created: 2026-05-30
updated: 2026-12-10
source: Code_wiki/состояние_проекта/repository_change_ingest.md
tags: [code-wiki, technical-knowledge]
---

# Code_wiki

Технические знания для людей и агентов, работающих с кодом GeoService.

## Структура

- [[_templates/_info]] - шаблоны ADR, сервисов, runbook'ов, API endpoints и postmortems.
- [[архитектура/_info]] - архитектурные заметки и ADR.
- [[dev_setup/_info]] - локальная разработка.
- [[сборка/_info]] - сборка и CI.
- [[deployment/_info]] - deployment notes, runbook'и и postmortems.
- [[правила_и_стиль/_info]] - инженерные соглашения и правила review.
- [[глоссарий/_info]] - технический глоссарий.
- [[состояние_проекта/_info]] - текущее техническое состояние проекта,
  repository snapshot и реестр изменений нод `Code_wiki`.
- [[состояние_проекта/repository_snapshot]] - журнал `/ingest repository-snapshot`.
- [[состояние_проекта/repository_change_ingest]] - компактный реестр
  `/ingest repository-change`.

## Текущий Repository Snapshot

- [[архитектура/backend#Независимость Domain Services]] — границы зависимостей domain_services, доменная ошибка bbox и размещение ORM registry в persistence-слое; основание — repository-change ingest 10.11.2026.

- [[архитектура/browser_auth_sessions]] — стабильный sid, одноразовые refresh generations, немедленный серверный отзыв, status/resume gates и координация вкладок.

- [[сборка/geometry_save_smoke]] — двухфазный live API smoke, restart штатного backend, read-only SQL evidence и изоляция локального запуска.

- [[архитектура/edit_version_save_orchestration]] — атомарные Save/Revert, terminal replay, registry, access-resume exception и append-only история.
- [[архитектура/frontend_save_recovery]] — независимый recovery store, IndexedDB/CAS, общий read generation, session barriers, навигация и сравнение.
- [[архитектура/edit_geometry_fixture_metadata]] — seed L-003, before/after fixture, persisted policy и граница знания о фактической БД.

- [[архитектура/edit_version_api_readback]] — публичный geometry PUT, раздельное чтение карты, ChangeSet и baseline, сверка токенов и границы репозиториев.

- [[архитектура/edit_version_persistence]] — root lock, transaction-bound context, PostGIS validation и ограниченная запись current snapshot.
- [[архитектура/edit_geometry_determinism]] — Decimal canonicalization, immutable policy EditVersion, fingerprint и точный EWKB readback.

- [[архитектура/backend]] - backend FastAPI, auth, services, repositories и PostGIS.
- [[архитектура/frontend]] - Vue/MapLibre приложение, role-specific shell, state, map composables и polygon editing.
- [[архитектура/api_and_realtime]] - REST endpoints, WebSocket endpoint, Work Orders/Workspace API, contracts и ошибки.
- [[архитектура/api_contract_first_release_requirements]] - desired API contract Release 1 из RAW source.
- [[архитектура/data_model]] - tables, feature registry, spatial queries, schema boundaries, AOI scope и migration contracts.
- [[dev_setup/local_development]] - локальный Docker Compose сценарий и demo users.
- [[deployment/docker_compose]] - Dockerfile targets и Compose services.
- [[сборка/ci_and_quality]] - CI jobs, build/test/lint gates и wiki checks.
- [[правила_и_стиль/testing_strategy]] - backend/frontend/pipeline тестовая стратегия.
- [[глоссарий/technical_terms]] - термины текущей технической модели и desired vocabulary utility demo.
- [Проектный контракт Release 1](../docs/superpowers/specs/2026-06-11-release-1-utility-workflow-design.md) описывает требования этого релиза.
- [Code compliance matrix](../docs/requirements/release-1-utility-code-compliance.md) - фактические foundation/gap/superseded статусы перед реализацией.
- [Крупноуровневый план Release 1 от 11 июня 2026 года](../docs/release_1/2026-06-11-release-1-utility-workflow-sprints.md) описывает семь инкрементов, предложенных для этого релиза.
- [Документы Спринта 1](../docs/release_1/sprint_1/README.md) - календарный план, контракты Дня 1, design/implementation plans Дней 2-4, backend foundation Work Orders Дня 5, EditVersion from Default Дня 8, Мои наряды Дня 11 и отделенные исторические generic-планы.
- [Очередь работ по доменным сценариям](../docs/planning/network-editor-backlog.md#что-предстоит-реализовать-по-сценариям) содержит варианты для планирования.

## Свежие Repository-Change Знания

- 09.12 в [[архитектура/data_model|модели хранения]] описаны принадлежность эскиза наряду и перенос типов объектов и связей из закреплённого снимка в рабочую версию. [[состояние_проекта/repository_change_ingest|Запись об источниках]].
- Официальная карта читает текущую сеть. Предпросмотр назначенного наряда показывает закреплённый снимок и эскиз до команды «Начать». Описание этих чтений в API, интерфейсе и инструкции локального запуска ожидает технического ingest по FU-2026-12-10-001. [Проверенный пример](../docs/sprint_3/day-2-demo.md#что-посмотреть) · [[Wiki/_registry/conflicts#Открытые технические сверки|Страницы для сверки]].
- После B4 в [[архитектура/backend#Пакеты И Границы]] требуется уточнить, где собираются зависимости realtime. Прикладной издатель получает функцию публикации, доставкой управляет `web_api/realtime`, а связывает их `realtime_dependencies.py`. Это входит в открытую сверку FU-2026-11-21-001. [Фабрики зависимостей](../apps/backend/utility_service/realtime_dependencies.py), [проверка B4](../docs/full_refactoring/2026-11-22-stage-7-b4-verification.md).
- В редакторе F1 разделены владельцы списка нарядов, черновика, команд, навигации и сессии. `createEditorWorkflow` координирует их операции, общий runtime создаётся для экземпляра Pinia. Обе обновлённые страницы учтены в [[состояние_проекта/repository_change_ingest]]. [Проверка F1](../docs/full_refactoring/2026-11-17-stage-2-f1-verification.md).
- FU-2026-11-21-001. Описания открытия версии и проверки геометрии в [[архитектура/backend]] и [[архитектура/edit_version_persistence]] требуют актуализации. Открытие использует прикладной порт транзакций. Структурные правила сохранения линии вынесены в доменную политику, PostGIS поставляет пространственные факты. [Сценарий открытия](../apps/backend/utility_service/use_cases/services/open_edit_version.py), [адаптер PostgreSQL](../apps/backend/utility_service/infrastructure/postgresql/open_edit_version.py), [политика геометрии](../apps/backend/utility_service/domain_services/edit_geometry/save_policy.py).
- По тому же follow-up страницы [[архитектура/frontend]] и [[архитектура/frontend_save_recovery]] описывают этап F1. Последующие изменения ввели явную привязку HTTP к сессии и отдельный исполнитель восстановления Save/Revert. [Проверка доступа F2](../docs/full_refactoring/2026-11-21-stage-5-f2-verification.md), [проверка восстановления F4](../docs/full_refactoring/2026-11-21-stage-6-f4-verification.md).

- Сверка 2026-11-07 по [[состояние_проекта/repository_change_ingest]]: запись 2026-11-07 отражает единое название HTML/UI при сборке и различие production build args и dev environment; записи 2026-11-04 отражают раздельные чтения EditVersion и владельцев frontend-состояния; записи 2026-11-02 — изоляцию WebSocket-подписок и восстановление кеша; записи 2026-11-01 — фильтрацию Docker context и её проверки. Ссылки: [[архитектура/edit_version_api_readback]], [[архитектура/frontend]], [[архитектура/api_and_realtime]], [[deployment/docker_compose]], [[сборка/ci_and_quality]].
- [Отчёт S2-X01](../docs/sprint_2/2026-10-23-s2-x01-recovery-implementation-report.md) фиксирует завершение реализации и проверок 2026-10-23: IndexedDB recovery, возврат доступа, независимые наряды и сравнение отклонённой попытки. При `/sync-vision` runtime-проверки повторно не выполнялись. Автоматический перенос candidate, evaluator и восстановление уничтоженного storage не входят в этот результат. Контракт — [[архитектура/frontend_save_recovery]]; актуальная auth-модель — [[архитектура/browser_auth_sessions]].

- 2026-10-16: `/ingest repository-change` перенёс backend Save/registry/replay/history, frontend Save/recovery state и fixture/metadata. После ingest исправлены зарегистрированные в `FU-2026-10-11-001` устаревшие технические описания; метки `stale` сняты с пяти затронутых архитектурных нод. Доменные вопросы, model health и сам follow-up сохраняют статус до отдельной синхронизации; технические основания и остаток S2-X01 доступны в новых нодах выше. Прежние датированные записи ниже исторические.

- 2026-10-11: `/sync-vision` выявил отставание [[архитектура/backend]] и [[архитектура/edit_version_persistence]] от внутреннего Save/Revert service; ноды помечены `stale`, содержательное обновление ожидает `/ingest repository-change` (`FU-2026-10-11-001`).
- 2026-10-10: [[архитектура/edit_version_persistence]] и [[архитектура/backend]] отражают `EditVersionRepository`, root lock, transaction-bound context, PostGIS guards и перенос create/reopen в repository версии.
- 2026-10-08: [[архитектура/edit_geometry_determinism]] описывает Decimal canonicalization, immutable geometry policy, fingerprint и точный EWKB readback.

- 2026-07-09: [[архитектура/data_model]], [[правила_и_стиль/testing_strategy]] и
  [[сборка/ci_and_quality]] отражают raw SQL workspace aggregate: SQL живет в
  `sql/workspace_aggregate.sql`, `workspace_features AS MATERIALIZED` один раз
  вычисляет AOI membership, а features/associations собираются из этого CTE за
  один repository round trip.
- 2026-07-09: [[архитектура/data_model]], [[правила_и_стиль/testing_strategy]] и
  [[сборка/ci_and_quality]] отражают index hardening для workspace working-copy
  tables: `ix_edit_version_features_geometry` и
  `ix_edit_version_associations_edit_version_to_feature_id`, а migration contract
  проверяет, что целевые index groups в каталоге БД не дублируются.
- 2026-07-05: [[архитектура/api_and_realtime]] и [[архитектура/backend]]
  отражают legacy GIS API guard: `/api/v1/layers*` и
  `/api/v1/ws/layers*/ticket` выключены по умолчанию через
  `LEGACY_GIS_API_ENABLED=false`; при явном включении доступ разрешен только
  активному `Editor`, а `Reviewer` не получает legacy layers/realtime.
- 2026-07-04: [[архитектура/frontend]] отражает reload restore для открытого
  Editor workspace: frontend хранит в `sessionStorage` только
  `workOrderId/editVersionId`, после `loadAssigned()` восстанавливает workspace
  через `fetchWorkspace()` и не вызывает повторный `POST /edit-versions`.
- 2026-07-03: [[архитектура/api_and_realtime]] и [[архитектура/frontend]]
  отражают auth session strategy без долговременного `access_token` в
  `localStorage`: backend выдает HttpOnly `geoservice_session`, хранит только
  SHA-256 hash в `user.auth_sessions`, refresh атомарно ротирует session, а
  frontend держит Bearer token только in-memory и восстанавливается через
  cookie refresh.
- 2026-07-02: [[архитектура/api_and_realtime]], [[архитектура/backend]],
  [[архитектура/frontend]] и [[правила_и_стиль/testing_strategy]]
  отражают WebSocket auth через short-lived single-use ticket:
  HTTP Bearer выдает ticket, WebSocket принимает только `?ticket=...`,
  backend consumes ticket атомарно, frontend запрашивает новый ticket на
  initial connect/reconnect, а тесты проверяют отсутствие `token=`.
- 2026-06-29: [[архитектура/api_and_realtime]] и [[архитектура/frontend]]
  отражают strict structured error contract `{code, message, correlationId}`
  без `detail`/`details` для auth/utility/workflow ошибок; invalid login
  возвращает `INVALID_CREDENTIALS`, а `LoginScreen` читает только `message`.
- 2026-06-21: [[архитектура/api_and_realtime]] и [[архитектура/data_model]] отражают Workspace API `GET /api/v1/work-orders/{workOrderId}/edit-versions/{editVersionId}/workspace`, перенос AOI в `work_order` и чтение workspace из edit version с фильтрацией по `WorkOrder.scope.aoi`.
- 2026-06-22: [[архитектура/data_model]] отражает repair/idempotent migration contract для `c9d0e1f2a3b4`, `f2b3c4d5e6a7`, `a8c1f2d3e4b5`, `e4b7a9c2d5f8` и `d3a01f4e9c21`.
- 2026-06-22: [[архитектура/api_and_realtime]], [[архитектура/frontend]], [[dev_setup/local_development]], [[сборка/ci_and_quality]] и [[правила_и_стиль/testing_strategy]] отражают экран `Мои наряды`: Editor-only assigned list API, frontend shell с пустой basemap, локальную подсветку строки без открытия `EditVersion` и jsdom component tests.
- 2026-06-26: [[сборка/ci_and_quality]] и [[правила_и_стиль/testing_strategy]] отражают Day 13 full path API smoke: CI запускает `tests/smoke/full_path_workspace_smoke.py` внутри `utility_service`, проверяя `login -> assigned-to-me -> open/reopen EditVersion -> workspace` для seeded `WO-001`.

## Уточнение recovery после исследования 2026-10-16

[[архитектура/frontend_save_recovery]] уточняет существующий косвенный вызов восстановления через open/restore workspace. Отсутствие прямого component-вызова не означает отсутствие этого пути; пользовательские Save/Revert controls и S2-X01 остаются отдельным scope. Post-ingest correction выполнена по FU-2026-10-11-001, без изменений кода.
