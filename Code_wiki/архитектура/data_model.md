---
title: Data Model And Spatial Storage
type: note
status: active
created: 2026-05-30
updated: 2026-12-09
source: repository-change:2026-12-09
tags: [database, postgis, sqlalchemy, geojson]
---

# Data Model And Spatial Storage

Данные GeoService хранятся в PostgreSQL/PostGIS. Backend использует async SQLAlchemy и GeoAlchemy2.

## Основные Таблицы

- `user.users`: `id`, `email`, `password_hash`, `role`, `is_active`, `created_at`.
- `layers`: `id`, `name`, `title`, `geometry_type`, `srid`, `storage_table`.
- Feature tables: `feature_points`, `feature_lines`, `feature_polygons`, `feature_multipoints`, `feature_multilines`, `feature_multipolygons`.
- В `utility_network` хранятся `feeders`, `network_features`, `network_associations`,
  `network_states`, `network_edit_settings` и исходные снимки участков сети.
- В `work_order` хранятся `aois`, `work_orders`, `work_order_sketches`,
  `edit_versions`, `edit_version_features`, `edit_version_associations`,
  `edit_version_commands` и `edit_version_change_events`.

`utility_network.default_states` закрепляет исходный снимок за конкретным нарядом по уникальному
`work_order_id`. Его объекты находятся в `utility_network.default_state_features`, связи —
в `utility_network.default_state_associations`. Поле `network_state_id` ссылается на
`utility_network.network_states`, а `base_network_revision` фиксирует ревизию сети.
`work_order.work_order_sketches` хранит редакции эскиза. Эскиз ссылается на свой наряд внешним
ключом внутри `work_order`, а на снимок и объект сети — по идентификаторам.
Область работ задаёт `work_order.work_orders.aoi_id` со ссылкой на `work_order.aois.id`.
При команде «Начать» рабочая версия получает копии геометрии и связей из закреплённого снимка.
Для каждого объекта сервер преобразует строковое значение сетевого `FeatureType` в
`EditVersionFeatureType` контекста `work_order`. В `work_order.edit_version_features.feature_type`
записывается один из кодов `junction`, `line` или `device`. Для каждой связи сервер
преобразует значение сетевого `AssociationType` в `EditVersionAssociationType` наряда.
В `work_order.edit_version_associations.association_type` сохраняется исходный код
`connectivity`, `containment` или `attachment`. [Создание рабочей версии](../../apps/backend/utility_service/infrastructure/postgresql/repositories/edit_version_repository.py)

Каждая feature table содержит:

- `id` UUID primary key;
- `geom` PostGIS geometry с SRID 4326 и конкретным geometry type;
- `properties` JSONB;
- `version` integer для optimistic locking;
- `created_at`, `updated_at`.

## Feature Registry

`apps/backend/utility_service/domain_services/feature_registry.py` связывает
`layers.storage_table` с SQLAlchemy model. Это центральное место, которое
решает, в какую таблицу читать/писать feature конкретного слоя.

## Spatial Queries

`LayerRepository.list_features_bbox` строит envelope через `ST_MakeEnvelope`, сначала применяет bbox operator `&&`, затем `ST_Intersects`, возвращает geometry как GeoJSON через `ST_AsGeoJSON(...).cast(JSONB)`.

Pagination использует `id > after_id`, сортировку `id ASC`, лимит `limit + 1` и `next_cursor` как id последней возвращенной строки, если результат был truncated.

`UtilityNetworkRepository.get_feeder_aggregate` читает feeder одним SQL statement
и возвращает его features/associations без AOI: рабочая область больше не часть
`utility_network`.

`WorkOrderRepository.get_edit_version_map` читает наряд, открытую версию, AOI, объекты и связи из схемы `work_order`. В карту входят объекты, пересекающие AOI, и связи между двумя видимыми объектами. Токен и текущая геометрия карты прочитаны одним запросом. Для ChangeSet текущие объекты всей версии и их видимость читает отдельный запрос. Исходные объекты закреплённого снимка поставляет `DefaultStateRepository`. Сервис сравнивает геометрию после проверки доступа. См. [[edit_version_api_readback]].

## First-Save Registry И История

`b7d2e9f4a6c8` добавляет `draft_revision` с начальным значением 1, operational
registry с глобальным PK CommandId и отдельную append-only историю событий.
Deferred trigger запрещает commit `running`; terminal результат и mutation
атомарны. История содержит before/after geometry и соседние revisions, не имеет
FK на удаляемый рабочий контекст; UPDATE/DELETE/TRUNCATE запрещены.
`c8e3f0a5b7d9` сохраняет immutable geometry policy версии. Подробные ограничения
и исключение access-resume — [[edit_version_save_orchestration]]. Эти таблицы
не реализуют архив/удержания и сроки SIM-UGIS-RET-001.

## Миграции И Seed

Alembic migrations лежат в
`apps/backend/utility_service/infrastructure/postgresql/alembic/versions`:

- `431fdb240d56_feature_lines.py` создает `feature_lines`.
- `0d9dcd16a92c_add_all_types_features.py` добавляет остальные feature tables.
- `7f4dbcd151ee_add_layers.py` создает и upsert'ит стартовые слои.
- `c6cef6320f1d_create_users.py` создает схему `user` и таблицу
  `user.users` сразу в production-like виде: роли `editor`/`reviewer`,
  `password_hash`, `created_at` и `is_active`.
- `b82a5f2d91c3_editor_reviewer_roles.py` является compatibility checkpoint:
  модель ролей уже задана в `c6cef6320f1d`, поэтому ревизия не удаляет данные.
- `d3a01f4e9c21_network_model.py` создает utility schema, feeder graph,
  geometry/FK/check constraints и spatial index для `network_features`.
  `utility_network.aois` больше не создаётся.
- `e4b7a9c2d5f8_work_orders.py` создает `work_order.aois` и
  `work_order.work_orders` с обязательным `aoi_id`, `fk_work_orders_aoi`,
  индексами assignment/status/AOI и plain UUID полями
  `assignee_user_id`/`created_by_user_id` без FK на `user.users`.
- `a8c1f2d3e4b5_edit_versions.py` добавляет `utility_network.network_states`,
  per-WorkOrder `utility_network.default_states`, `default_state_features`,
  `default_state_associations`, а также `work_order.edit_versions`,
  `edit_version_features` и `edit_version_associations`. Эта же baseline-ревизия
  объявляет partial unique index `uq_edit_versions_open_work_order`, GiST index
  `ix_edit_version_features_geometry` на `work_order.edit_version_features.geometry`
  и btree lookup index `ix_edit_version_associations_edit_version_to_feature_id`
  на `work_order.edit_version_associations(edit_version_id, to_feature_id)`.
- `f2b3c4d5e6a7_sprint1_schema_boundaries.py` является compatibility
  checkpoint. Актуальные schema-boundary объекты уже создаются в baseline
  migrations, поэтому ревизия не выполняет cleanup старых volumes.
- `c9d0e1f2a3b4_repair_work_order_aoi_scope.py` является compatibility
  checkpoint. Old stamped dev volumes не поддерживаются как migration path, а
  demo AOI создаётся через `SeedWorkOrderService`.

`DefaultState.base_network_revision` должен совпадать с актуальной версией
сети, от которой сделан срез. При `post` несовпадение этой версии с текущей
актуальной сетью должно блокировать публикацию; автоматический refresh
`DefaultState` в Спринте 1 не включен. `EditVersion` создается только при начале
работы как deep copy активного `DefaultState`: feature/association UUID сразу
остаются будущими боевыми UUID для `DefaultState`, меняются сами features,
operation state и версии.

После migrations backend запускает module runners demo users и utility
dataset. `synthetic_utility_feeder_01` создаётся атомарно только при отсутствии
feeder с этим code; существующий aggregate не синхронизируется и не
перезаписывается. Utility dataset seed больше не создаёт AOI.

`seed_work_order_specs.py` и `SeedWorkOrderService` задают create-once seed
`WO-001`: задача назначается `alexey.editor@example.local`, а feeder
`synthetic_utility_feeder_01` используется только как источник сетевого среза
для `DefaultState`. Assignee читается через `SeedUserRepository`, feeder
dependencies читаются через `SeedUtilityDatasetRepository`, а
`SeedWorkOrderRepository` отвечает за work-order-specific операции, создание
`work_order.AOI` scope и per-WorkOrder `DefaultState`. Если `WO-001` уже существует, seed не меняет
assignee, status, title или description, но гарантирует наличие `work_order.AOI`
и активного `DefaultState` для этого work order.

## Fixture И Metadata

Seed содержит eligible `L-003` с одной внутренней вершиной; before/after
координаты и ограничения фактической БД описаны в [[edit_geometry_fixture_metadata]].
Default geometry grid не является измеренной positional accuracy.

## Связанные Ноды

- [[backend]]
- [[api_and_realtime]]
- [[../deployment/docker_compose]]
