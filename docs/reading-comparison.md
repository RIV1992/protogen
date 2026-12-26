# Сравнение памяток · Comparing annotated cards

До генерации определите задачу читателя и два близких входа, которые требуют разных решений. Заранее задайте обязательные условия и критерии оценки. Проверьте результат без подсказки на одинаковых входах. Сохраните оценку до раскрытия версий. Измерьте понимание людьми отдельно.

Например, общий заголовок «Размеры в см» может быть достаточен для таблицы. Если строку отправят отдельно, оставьте единицу при числе. Проверьте также противоположный случай — запрет одной ветки в общем заголовке ошибочно запрещает вторую.

Choose a decision and a nearby case that changes it. Define checks and critical items before generation. Review the final artifacts in shuffled order, then unblind the annotations. A shared unit in a table header can be lost when one row is forwarded. A restriction moved into a common heading may wrongly apply to a second branch.

## Воспроизведение · Replay

Сохраните пример как `cards.json` в рабочей папке. Из корня проекта запустите команду ниже. Проверка предназначена для автора и не входит в устанавливаемый пакет.

Save this example as `cards.json` and run the following command at the repository root. This development tool stays outside the installed skill.

```sh
python3 -I -B scripts/compare_readings.py cards.json
```

```json
{
  "arms": ["original", "trim"],
  "repeats": 1,
  "tasks": {
    "units": {
      "checks": 2,
      "critical": [2],
      "cards": {
        "original": [{"title":"Reading","rows":[["Low","2 cm"],["High","4 cm"]],"foot":"Units in cm","scores":[1,1]}],
        "trim": [{"title":"Reading","rows":[["Low","2 cm"],["High","4"]],"foot":"","scores":[1,0]}]
      }
    }
  }
}
```

Списки вариантов и повторов должны быть полными. Внутри каждого варианта сохраняйте порядок повторов. Для каждой строки проверяющий поставил 1, если число и единица сохранились вместе, иначе 0. Вторая проверка объявлена критической. Заголовок, метки, тексты и итог считаются по пробелам, включая отдельно стоящие знаки. Сравнение показывает 10 и 6 слов. Во второй памятке утрачен критический элемент. Код 0 означает завершение подсчёта, 2 — неверные или неполные данные. Изучите `failures` и `by_task` до сравнения итогов.

Supply every arm and repeat in the same order within each arm. Reviewers entered 1 for a row that retained its number and unit together, 0 otherwise. Critical checks use one-based indices. All visible fields count, split on whitespace including standalone symbols. The two versions have 10 and 6 words. The shorter one loses a critical unit. Exit 0 means the recount completed, 2 indicates invalid data. Inspect `failures` and `by_task` before using totals.

Neither the input marks nor a shorter output establish human comprehension. Compare reading errors, time and preference independently.
