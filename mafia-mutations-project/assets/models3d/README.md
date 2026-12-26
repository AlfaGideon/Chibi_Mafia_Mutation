# 3D-модели (GLB)

Сюда кладутся сгенерированные `.glb` — сырые мастера (обычно 100k+ треугольников) из генераторов
по референсам из `../models/`. Имена файлов — по slug персонажа/предмета: `civilian.glb`, `revolver.glb`, `werewolf_beast.glb` и т.д.

- `raw/*.glb` — мастера С ТЕКСТУРОЙ, **Y-up, ноги на Y=0, высота ровно 1.0** (фикс ориентации TripoSR
  делает `tools/fix_glb_orientation.py` — родной экспорт TripoSR лежит на боку: высота по Z);
- `rigged/*.glb` — те же модели + авто-скелет (17 костей, `tools/auto_rig.py`) для анимации в Godot.

Дальше работает GitHub Actions (`.github/workflows/models.yml`):

- при пуше/PR — проверка треугольников (`tools/check_glb.py`) и полная валидация
  (`tools/validate_models.py`: ориентация/земля/центр, битые индексы, вырожденные треугольники,
  текстуры, а для rigged ещё и скелет — кости внутри меша, веса суммируются в 1);
- вручную во вкладке **Actions → Models pipeline → Run workflow → optimize** — glTF-Transform сжимает модели
  (meshopt) и кладёт результат в артефакт `optimized-models`, с проверкой бюджета ≤ 120 000 треугольников на модель.

Подробный план конвейера и все инструменты: [`docs/MODELS_GODOT_RUST.md`](../../docs/MODELS_GODOT_RUST.md).
