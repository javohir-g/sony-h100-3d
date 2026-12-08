# Умный горшок — чертежи

| Файл | Что внутри |
|---|---|
| `pot-2d.svg/.png` | Лист 1: корпус — вид спереди, разрез A–A (вкладыш, крышка, электроника), вид сверху, узел Б (блок экрана 2:1) |
| `lid-2d.svg/.png` | Лист 2: донная крышка — уровень 1, уровень 2, боковой разрез, спецификация электроники |
| `params.py` | все размеры (корпус, обод, вкладыш, крышка, модули, раскладка) + проверка раскладки |
| `build_3d.py` | 3D-модель: `site/model.json` (glTF), `site/parts.json`, STL корпуса, вкладыша, крышки и полки в `site/stl/` |
| `site/index.html` | просмотрщик: список деталей, разнесённый вид, разрез, карточка детали по клику |
| `draw_2d.py`, `draw_lid.py` | генераторы листов; `svgkit.py` — общие функции рисования |

Пересборка:

```bash
python3 pot/draw_2d.py && python3 pot/draw_lid.py
python3 pot/build_3d.py   # POT_STEP=1.0 — быстрый черновой вариант
```

`draw_lid.py` падает с ошибкой, если модули пересекаются, вылезают за крышку/полку или задевают бобышки и стойки.

## Электроника (размеры по листингам продавцов, сверить с купленными платами)

| Модуль | Ш×Г×В, мм | Где | Источник |
|---|---|---|---|
| TFT ST7789 1.9″ 170×320 | 29×62×5.1 | блок экрана, разъём JST-XH 8P | даташит модуля |
| ESP32-C3 SuperMini Plus | 22.5×18×4.5 | уровень 2 | [espboards.dev](https://www.espboards.dev/esp32/esp32-c3-super-mini-plus/), [mischianti.org](https://mischianti.org/esp32-c3-supermini-plus-v2-high-resolution-pinout-datasheet-and-specs/) |
| L298N Mini (по факту MX1508) | 24.7×21×5 | уровень 2 | листинг MELIFE MX1508 mini (0.97×0.83×0.2″) |
| DC-DC XL6009E1 | 43×21×14 | уровень 1 | [Soldered 101600](https://www.mouser.com/catalog/specsheets/Soldered_101600%20step%20up%20module%20with%20xl6009.pdf) |
| TP4056A Type-C с защитой | 28×17.3×4.9 | уровень 1, USB-C в паз корпуса | [open-electronics](https://oe2.open-electronics.org/?p=48075), [TP4056 Type-C datasheet](https://cdn.shopify.com/s/files/1/1509/1638/files/TP4056-TypeC_datasheet.pdf) |
| HW-080, плата компаратора | ~30×16×6 (допущение) | уровень 2 | зонд ~59×20 по листингу |
| Зонд HW-080 | 20×60×1.6 | в грунте, разъём JST-XH 2P | — |
| DHT11, модуль | 31×14×10 | уровень 2 | [ProtoSupplies](https://protosupplies.com/product/dht11-humidity-and-temp-sensor-module/) |
| Мини-помпа 3–5 В (JT80SL) | Ø24, длина 56, высота 33 | уровень 1 | [листинг JT80SL](https://www.newegg.com/p/2YK-005A-00CK2), [SunFounder](https://docs.sunfounder.com/projects/kepler-kit/en/latest/component/component_pump.html) |
| 18650 в держателе* | 77×21×19 | уровень 1 | *в списке нет — допущение |
