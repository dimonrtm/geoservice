---
title: Индекс Знаний GeoService
type: index
status: active
created: 2026-05-30
updated: 2026-12-10
source: null
tags: [knowledge, index, geoservice]
---

# Индекс Знаний GeoService

Это точка входа в project knowledge wiki GeoService.

## Проект

- Название: GeoService
- Репозиторий: `C:\Repositories\geoservice`
- Стадия: идея / прототип
- Кратко: GeoService хранит геообъекты в PostGIS, отдает их через FastAPI и отображает/редактирует карты через Vue и MapLibre.

## Области Знаний

- [[RAW_inputs/index]] - сырые источники и исходные материалы проекта.
- [[Wiki/index]] - канонические доменные сущности, concepts, actors, commands, events, policies, specifications, conflicts, questions и registry tables.
- [[DDD_Wiki/index]] - DDD-модель: domains, subdomains, bounded contexts, context map, aggregates, invariants, use cases, integration patterns и model health.
- [[Code_wiki/index]] - техническая wiki для архитектуры, разработки, deployment и состояния проекта.
- [[memory/project-state]] - живое состояние проекта.
- [[memory/llm-wiki-method]] - методика ведения атомарных LLM-wiki нод.
- [[Общие_принципы/index]] — методика discovery и планирования.
- [[docs/knowledge-pipeline/README]] — порядок работы с источниками и wiki.
- [[docs/agent-memory/README]] - компактная инженерная память Codex.


## Текущее состояние

Четыре сценария редактора взяты из обзора Utility GIS. Исследование полевых сведений от 27.11 уточнило, когда замер, подтверждение подключения или сообщение бригады дают основание изменить сеть. 10.12.2026 уточнены правила учёта полевых свидетельств и принят пятый сценарий для разбора прошлого отключения. [Решения исследования](DDD_Wiki/model_health.md#полевые-сведения-и-разбор-отключения-от-10122026). [[DDD_Wiki/use_cases/_info|Каталог сценариев]] · [[DDD_Wiki/model_health#Полнота разбора полевых сведений|Принятые уточнения]] · [[RAW_inputs/index#Основание действующей доменной модели|Источники]].

В спринте 3 редактор и проверяющий уже могут открыть официальную линию `L-003`. Редактор видит эскиз в назначенном `WO-001` до начала работы. Следующий этап — сохранить правку геометрии и предложение ошибочной связи так, чтобы после повторного чтения были видны обе части и причина отказа по связи. [Показ второго дня](docs/sprint_3/day-2-demo.md#что-посмотреть) · [Календарь спринта](docs/sprint_3/sprint-3-office-publication.md#календарь-на-14-дней).

## Открытые вопросы

Вопросы о правках сети, нарядах, отключениях, строительстве и обмене собраны в реестре. Для каждого указано, какое решение предстоит принять участнику. [[Wiki/_registry/questions#Открытые|Вопросы discovery]] · [[Wiki/_registry/conflicts|Конфликты и технические сверки]] · [[memory/project-state|Задачи проекта и следующий шаг]].

## Разработка и обработка источников

[План спринта 3 и ручная приёмка](docs/sprint_3/sprint-3-office-publication.md) · [Очередь разработки редактора](docs/planning/network-editor-backlog.md) · [[Code_wiki/index|Архитектура и техническое состояние]] · [[docs/knowledge-pipeline/README|Процедура ingest]] · [[RAW_inputs/index|Журнал источников]].
