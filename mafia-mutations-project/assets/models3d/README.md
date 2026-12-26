# 3D-модели (GLB)

Сюда кладутся сгенерированные `.glb` — сырые мастера (обычно 100k+ треугольников) из генераторов
по референсам из `../models/`. Имена файлов — по slug персонажа/предмета: `civilian.glb`, `revolver.glb`, `werewolf_beast.glb` и т.д.

Дальше работает GitHub Actions (`.github/workflows/models.yml`):

- при пуше/PR с новыми файлами здесь — автоматическая проверка треугольников (`tools/check_glb.py`, без зависимостей);
- вручную во вкладке **Actions → Models pipeline → Run workflow → optimize** — glTF-Transform сжимает модели
  (meshopt) и кладёт результат в артефакт `optimized-models`, с проверкой бюджета ≤ 120 000 треугольников на модель.

Подробный план конвейера и все инструменты: [`docs/MODELS_GODOT_RUST.md`](../../docs/MODELS_GODOT_RUST.md).
