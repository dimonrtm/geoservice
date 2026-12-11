---
title: "Каталог рабочих сценариев"
type: index
status: active
created: 2026-11-27
updated: 2026-12-10
source: "RAW_inputs/documents/UtilityGisEditor.md; RAW_inputs/documents/2026-11-27-field-information-answers.md; RAW_inputs/documents/2026-11-27-field-information-model-analysis.md; RAW_inputs/documents/2026-12-10-field-information-answers.md; RAW_inputs/documents/2026-12-10-field-information-model-analysis.md"
tags: [domain-knowledge, utility-gis]
confidence: n/a
related: [DDD_Wiki/use_cases/utility_editor_workflow, DDD_Wiki/use_cases/field_office_sync, DDD_Wiki/use_cases/outage_workflow, DDD_Wiki/use_cases/as_built_workflow, DDD_Wiki/use_cases/reconstruct_outage_extent]
---

# Каталог рабочих сценариев

| Сценарий | Наблюдаемый результат |
| --- | --- |
| [Подготовить и опубликовать изменение сети](utility_editor_workflow.md) | В официальном слое доступно проверенное и утверждённое изменение. |
| [Передать полевые изменения в офис](field_office_sync.md) | Офис получил наблюдения по наряду. Для каждого замера видны установленный актив или основания для его дальнейшего опознания. |
| [Определить охват отключения и учесть восстановление](outage_workflow.md) | Бригада получила расчётный охват с указанием неопределённости. По фактическим подтверждениям диспетчер учитывает восстановленную часть и видит остаток работ. |
| [Учесть фактически построенную сеть](as_built_workflow.md) | В официальной сети виден измеренный и принятый объём. Для эксплуатации различимы проверенное подключение и граница ввода. |
| [Восстановить охват прошлого отключения](reconstruct_outage_extent.md) | Руководитель разбора получает исходный и реконструированный охваты одного события с причинами различий и оставшейся неопределённостью. |

Условные примеры на страницах поясняют результат. Новый самостоятельный сценарий требует своей задачи редактора, сетевых данных, решения, получателя и нового результата. Исследование от 27.11.2026 уточнило варианты четырёх исходных задач. [Решения по кандидатам](candidates/_info.md) · [Анализ исследования](../../RAW_inputs/documents/2026-11-27-field-information-model-analysis.md).

[UtilityGisEditor.md · Базовые и продвинутые workflows](../../RAW_inputs/documents/UtilityGisEditor.md#базовые-и-продвинутые-workflows)

Для каждого из четырёх исходных сценариев в бэклоге приведены возможные работы и способ проверить результат у получателя. [Очередь разработки по сценариям](../../docs/planning/network-editor-backlog.md#что-предстоит-реализовать-по-сценариям).

Ретроспективный разбор принят 10.12.2026. Его результат можно получить после закрытия нарядов. [Основания и границы принятия](candidates/_info.md#исследование-полевых-сведений-от-10122026).
