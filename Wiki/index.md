---
title: "Предметная область редактора инженерных сетей"
type: index
status: active
created: 2026-11-27
updated: 2026-12-10
source: "RAW_inputs/documents/UtilityGisEditor.md; RAW_inputs/documents/2026-11-27-field-information-answers.md; RAW_inputs/documents/2026-11-27-field-information-model-analysis.md; RAW_inputs/documents/2026-12-10-field-information-answers.md; RAW_inputs/documents/2026-12-10-field-information-model-analysis.md"
tags: [domain-knowledge, utility-gis]
confidence: n/a
related: [DDD_Wiki/index, Wiki/_registry/questions]
---

# Предметная область редактора инженерных сетей

Модель описывает, как оператор поддерживает официальные данные о положении и связности инженерной сети и использует их в офисе, в поле, при отключении и после строительства. Исходные сценарии взяты из обзора Utility GIS editor. Условия применения полевых сведений уточнены решениями условной организации от 27.11 и 10.12.2026. Для разбора прошлого отключения редактор сопоставляет прежний расчёт с данными, которые удалось подтвердить позднее. [Решения по полевым свидетельствам](../DDD_Wiki/model_health.md#полевые-сведения-и-разбор-отключения-от-10122026). [[RAW_inputs/index#Основание действующей доменной модели|Источники модели]] · [[DDD_Wiki/model_health#От полевого эпизода к операции|От наблюдения к правке сети]].

## С чего начать

- [[Wiki/concepts/authoritative_utility_workflow|Как изменение попадает в официальную модель сети]]
- [[Wiki/concepts/network_data|Данные инженерной сети и их связи]]
- [[Wiki/policies/field_information|Какие сведения с выезда позволяют изменить сеть]]
- [[Wiki/entities/field_observation|Что происходит с замером до опознания актива]]
- [[Wiki/actors/editor|Участники работ с сетью]]
- [[Wiki/glossary/utility_gis_editing|Словарь редактора инженерной сети]]

## Реестры

- [[Wiki/_registry/actors|Участники]]
- [[Wiki/_registry/concepts|Понятия]]
- [[Wiki/_registry/entities|Сущности]]
- [[Wiki/_registry/glossary|Словарь]]
- [[Wiki/_registry/policies|Правила]]
- [[Wiki/_registry/external_systems|Внешние системы]]
- [[Wiki/_registry/commands|Команды]]
- [[Wiki/_registry/domain_events|Доменные события]]
- [[Wiki/_registry/system_events|Системные события]]
- [[Wiki/_registry/specifications|Спецификации]]
- [[Wiki/_registry/value_objects|Объекты-значения]]
- [[Wiki/_registry/questions|Открытые вопросы]]
- [[Wiki/_registry/conflicts|Конфликты]]

[[DDD_Wiki/index|Доменная модель и сценарии]]

[[DDD_Wiki/aggregates/_info|Кто отвечает за изменение наряда, версии, наблюдения, физического актива и оперативного положения]]

[UtilityGisEditor.md](../RAW_inputs/documents/UtilityGisEditor.md)
