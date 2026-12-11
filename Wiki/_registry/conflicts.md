---
title: "Конфликты"
type: index
status: active
created: 2026-11-27
updated: 2026-12-10
source: "RAW_inputs/documents/UtilityGisEditor.md"
tags: [domain-knowledge, utility-gis]
confidence: n/a
related: [DDD_Wiki/use_cases/_info]
---

# Конфликты

В пределах единственного начального источника противоречий между принятыми утверждениями не зафиксировано. Раздел для расхождений между источниками. Конфликт полевого и офисного изменения — предмет рабочего сценария.

Для последнего исследования сопоставлены [основания при неизвестном стыке и списанном активе](../conflicts/_info.md). Открытой пары противоречащих правил не выявлено. Пределы применения позднего распоряжения рассматриваются в [NET-11](../questions/project_change_after_construction.md).

[UtilityGisEditor.md](../../RAW_inputs/documents/UtilityGisEditor.md)

## Открытые технические сверки

| Запись | Что требует актуализации в Code_wiki | Основание |
| --- | --- | --- |
| FU-2026-11-21-001 · открыта | Границы транзакций, проверки геометрии и сборка зависимостей realtime в [[Code_wiki/архитектура/backend]] и [[Code_wiki/архитектура/edit_version_persistence]]. Привязка запросов к сессии и восстановление команд в [[Code_wiki/архитектура/frontend]] и [[Code_wiki/архитектура/frontend_save_recovery]]. | [[Code_wiki/index#Свежие Repository-Change Знания\|Исходники и проверки этапов рефакторинга]]. |
| FU-2026-12-10-001 · открыта | В [[Code_wiki/архитектура/api_and_realtime]] отсутствуют чтения официальной сети, предпросмотра и редакции эскиза. В [[Code_wiki/архитектура/frontend]] и [[Code_wiki/dev_setup/local_development]] устарело описание экранов редактора и проверяющего. | [Маршруты сети](../../apps/backend/utility_service/web_api/api/utility_network.py) и [наряда](../../apps/backend/utility_service/web_api/api/work_orders.py) · [Проверенный проход для обеих ролей](../../docs/sprint_3/day-2-demo.md#что-посмотреть). |
