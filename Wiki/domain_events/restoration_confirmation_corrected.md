---
title: "Исправлено подтверждение восстановления услуги"
type: domain-event
status: active
created: 2026-12-10
updated: 2026-12-10
source: "RAW_inputs/documents/2026-12-10-field-information-answers.md"
tags: [domain-knowledge, utility-gis, field-evidence]
confidence: inferred
related: [DDD_Wiki/aggregates/network_work_order, Wiki/commands/correct_restoration_confirmation, DDD_Wiki/state_machines/restoration_accounting]
---

# Исправлено подтверждение восстановления услуги

## Source Aggregate

Наряд на сетевые работы. Поправка указывает на принятую позицию и исходное подтверждение.

## Happened In The Past

Диспетчер учёл опровержение привязки полевой проверки к ветви. Зафиксированы основание поправки и объём, который после неё подтверждён.

## Downstream Reactions

Диспетчер видит остаток по заданию. Бригада получает незачтённую часть для продолжения работы, когда после поправки возобновляется наряд. История хранит первоначальное подтверждение и его исправление. Для вывода о новом отключении потребовалось бы отдельное свидетельство.

[Операция диспетчера](../commands/correct_restoration_confirmation.md) · [Решение GeoService, NET-25](../../RAW_inputs/documents/2026-12-10-field-information-answers.md#net-25).
