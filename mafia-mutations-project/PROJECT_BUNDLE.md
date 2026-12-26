# PROJECT_BUNDLE v2 — «МАФИЯ: МУТАЦИИ» (всё в одном файле для передачи агенту)

> Снимок проекта v2: описание, состояние, правила, спецификация и **все промпты**.
> Бинарные картинки в текст не входят — их нужно передать архивом (или перегенерировать по промптам).

---

# МАФИЯ: МУТАЦИИ — концепт-пакет v2

Мобильная настольная «Мафия» с чиби-персонажами в нуар-стиле 1930-х и системой мутаций.
В репозитории — **25 концепт-экранов**, **логотип/иконка APK 1:1**, стайлгайд, спецификация и архив промптов.

## Что нового в v2

- **Дочищено по правилу тайны ролей:** 03, 07, 12, 13, 14 — карты только рубашкой вверх, из рук убраны, казино-фишки заменены металлическими жетонами.
- **Добавлены 3 экрана:** 26 «Призрак» (наблюдение после смерти), 27 «Рассвет и лог ночи» (итоги ночи), 28 «Награда дня» (7 дней, стрик).
- Осталось в TODO: иконка мастей в левом HUD на 07, подписи слотов на 28 («ДАН» → «ДЕНЬ»).

## Структура

```
mafia-mutations-project/
├── README.md                     этот файл
├── HANDOFF.md                    ★ читать первым — состояние проекта, правила, TODO
├── PROJECT_BUNDLE.md             всё в одном тексте (для вставки в чат другому агенту)
├── HANDOFF_PROMPT.txt            готовое первое сообщение для нового агента
├── preview.html                  контактный лист всех экранов + логотип
├── docs/
│   ├── SPEC_GAMEPLAY.md          механики, роли, мутации, обзор, 4 финала, реквизит
│   ├── STYLE_GUIDE.md            палитра, стиль, канон реквизита, правила видимости карт
│   └── PROMPTS.md                ★ точные промпты всех экранов + цепочки референсов
├── assets/
│   ├── screens/                  01–28 (PNG, 16:9, 1376×768; 01 — 2720×1530)
│   ├── logo/25_logo_icon_1x1.png логотип 1024×1024, 1:1, без текста
│   └── icons/ic_launcher_*.png   иконки 1024/512/192/144/96/72/48
├── legacy/                       старые victory/defeat + preview_v1.html
└── tools/build_preview.py        пересобрать preview.html из assets
```

## Экраны

| № | Файл | Что это |
|---|---|---|
| 01 | `01_key_art.png` | ключевой арт / титул — **стилевой якорь** |
| 02 | `02_loading.png` | загрузка |
| 03 | `03_main_menu.png` | главное меню |
| 04 | `04_character_select.png` | выбор персонажа и роли |
| 05 | `05_game_table.png` | игровой стол, ракурс 3/4 (основной HUD) |
| 06 | `06_mutation_activation.png` | активация мутации (карты способностей) |
| 07 | `07_day_voting.png` | дневное голосование |
| 08 | `08_mutation_lab.png` | лаборатория, синтез мутаций |
| 09 | `09_mutation_cards.png` | коллекция мутаций |
| 11 | `11_view_topdown.png` | **вид сверху** (переключаемый) |
| 12 | `12_view_first_person.png` | **вид от себя** с места игрока |
| 13 | `13_view_switcher.png` | переключатель ракурса / мест |
| 14 | `14_lobby.png` | лобби 5/6 |
| 15 | `15_night_target.png` | ночь: выбор цели |
| 16 | `16_discussion_chat.png` | обсуждение + чат |
| 17 | `17_shop.png` | магазин сывороток |
| 18 | `18_side_effect.png` | побочный эффект мутации |
| 19 | `19_codex_roles.png` | кодекс ролей |
| 21 | `21_out_mafia_win.png` | финал: мафия победила, вы мафия |
| 22 | `22_out_civilians_lose.png` | финал: мафия победила, вы мирный |
| 23 | `23_out_civilians_win.png` | финал: мирные победили, вы мирный |
| 24 | `24_out_mafia_lose.png` | финал: мирные победили, вы мафия |
| 25 | `logo/25_logo_icon_1x1.png` | логотип / иконка APK, 1:1 |
| **26** | `26_ghost.png` | **новый** — экран призрака (наблюдение после смерти) |
| **27** | `27_dawn_log.png` | **новый** — рассвет и лог ночи (итоги ночи) |
| **28** | `28_daily_reward.png` | **новый** — награда дня (7 дней, стрик) |

## Быстрый старт для человека

1. Открой `preview.html` в браузере — все экраны одним листом.
2. Прочитай `HANDOFF.md` — что сделано, какие правила, что осталось.
3. Нужны новые экраны — `docs/PROMPTS.md`, референс `assets/screens/01_key_art.png`.

## Git / GitHub

```bash
cd mafia-mutations-project
git init
git add .
git commit -m "Мафия: Мутации — концепт-пакет v2 (25 экранов + логотип)"
git branch -M main
git remote add origin https://github.com/<USER>/<REPO>.git
git push -u origin main
```

Если репозиторий должен весить меньше — PNG можно заменить на JPEG или вынести в Git LFS:

```bash
git lfs install
git lfs track "*.png"
```

## Как передать проект другому агенту

- **Лучший способ:** приложить архив `mafia-mutations-project-lite.zip` (8 МБ, JPEG) или `mafia-mutations-project.zip` (PNG-мастер).
- **Текстом:** вставить содержимое `PROJECT_BUNDLE.md` — по промптам картинки перегенерируются.
- **Через GitHub:** запушить репозиторий и дать агенту ссылку.

## Лицензия / использование

Концепт-арт сгенерирован ИИ. Перед коммерческим использованием проверь права на стиль, названия и товарные знаки: слово «Мафия» как название игры может иметь ограничения в отдельных юрисдикциях.

---

# HANDOFF — читать первым (v2)

Проект: **«МАФИЯ: МУТАЦИИ»** — концепт мобильной настольной игры (чиби-персонажи, нуар, система мутаций).
Здесь лежат все исходники: **25 концепт-экранов**, логотип/иконка APK, стайлгайд, спецификация, архив промптов, генератор превью.

## 0. Если ты агент, которого попросили продолжить проект

1. Прочитай `README.md` → структура репозитория.
2. Прочитай `docs/SPEC_GAMEPLAY.md` → что за игра, механики, правила видимости карт, 4 финала.
3. Прочитай `docs/STYLE_GUIDE.md` → палитра, стиль, канон реквизита, система обзора.
4. Прочитай `docs/PROMPTS.md` → **точные промпты всех 23 экранов** + цепочки референсов. По ним картинки воспроизводятся.
5. Возьми `assets/screens/01_key_art.png` как стилевой якорь и передавай его референсом при генерации новых экранов.

## 1. Что уже сделано

| Блок | Экраны | Статус |
|---|---|---|
| Каркас игры | 01 ключевой арт, 02 загрузка, 03 меню, 04 выбор персонажа, 05 стол (3/4), 06 активация мутации, 07 голосование, 08 лаборатория, 09 коллекция мутаций | готово |
| Система обзора | 11 вид сверху, 12 вид от себя, 13 переключатель ракурса | готово |
| Мета и события | 14 лобби, 15 ночь: выбор цели, 16 обсуждение+чат, 17 магазин, 18 побочный эффект, 19 кодекс | готово |
| События матча (v2) | **26 призрак** (наблюдение после смерти), **27 рассвет и лог ночи**, **28 награда дня** | готово |
| Финалы | 21 мафия победила / вы мафия · 22 мафия победила / вы мирный · 23 мирные победили / вы мирный · 24 мирные победили / вы мафия | готово |
| Логотип | `assets/logo/25_logo_icon_1x1.png` (1024×1024) + `assets/icons/ic_launcher_*.png` | готово |

Устаревшие (заменены четырьмя финалами, оставлены для истории): `legacy/10_victory.png`, `legacy/20_defeat.png`.

## 2. Жёсткие правила проекта (нарушать нельзя)

1. **Карта в игре = роль или мутация. Игральных карт нет** — ни мастей, ни тузов, ни фишек казино, ни рулетки.
2. **Тайна ролей:** на столе все карты **рубашкой вверх**, рубашка у всех **абсолютно одинаковая** (тёмная, зелёная кромка, выдавленная шляпа в круге).
3. Свою карту игрок видит только через приватную панель `ВАША РОЛЬ` или в своей руке (вид «от себя»).
4. Чужая карта вскрывается **только по праву**: проверка шерифа, казнь, финал матча.
5. **Полное вскрытие ролей — только на финальных экранах** 21–24.
6. **Одна экспозиция сцены, три точки камеры** (сверху / от себя / свободно) — свет и ассеты не меняются.
7. Формат экранов **16:9, 1376×768** (мобильный ландшафт), логотип **1:1, 1024×1024**.
8. Русские надписи, округлый гротеск, капс. Палитра: `#0B1213`, `#1E2E2D`, `#2FB07A`, `#43E08A`, `#C98A3E`.

## 3. Что осталось (TODO)

**Сделано в v2:** дочищены 03 (карта с пола), 07 (карта с пола), 12 (фишки → металлические жетоны), 13 (карты из рук убраны), 14 (все карты рубашкой вверх). Добавлены 26, 27, 28.

Осталось:
- [ ] **07** `07_day_voting.png` — в левом вертикальном HUD осталась иконка игральных мастей; заменить на иконку карты роли.
- [ ] **28** `28_daily_reward.png` — подписи слотов «ДАН 1…6» нужно поправить на «ДЕНЬ 1…7».
- [ ] Вариант логотипа с монограммой «М».
- [ ] Версия иконки **без сигары** (некоторые сторы придираются к табаку).
- [ ] Вертикальные **9:16** версии экранов (портретная ориентация).
- [ ] Экран профиля / достижений / лидерборда.
- [ ] Экран настроек (звук, вибро, скорость фаз, язык).
- [ ] Обучение (туториал с наставником).
- [ ] Вскрытие карты при казни (отдельный акцент/анимация) — сейчас логика отражена только на 27 (рассвет) и финалах.
- [ ] Набор иконок мутаций 256×256 (12–16 шт.) и портреты персонажей для экрана выбора.
- [ ] Опционально: отдельный **карточный режим** (дурак и т.п.) — только как отдельный режим с выбором в меню.
- [ ] Перед продом — заменить «нарисованный» UI-текст на вёрстку в движке (Unity/Godot), заказав чистые фоны без надписей.

## 4. Как передать проект дальше

- **GitHub:** распаковать папку, `git init`, закоммитить (см. README, раздел «Git»).
- **Другому агенту:** залить архив `mafia-mutations-project.zip` в новый диалог, либо вставить текст `PROJECT_BUNDLE.md` (в нём вся спецификация и все промпты, но без картинок).
- Картинки бинарные — их нельзя «вставить текстом», поэтому архив обязателен, если нужны сами PNG.

## 5. Генерация

Все 23 экрана сделаны генерацией по текстовому промпту с передачей референс-картинки (цепочка: `01_key_art.png` → остальные). Точные промпты — в `docs/PROMPTS.md`. Воспроизведение: подать промпт + референс, соотношение 16:9 (кроме логотипа — 1:1).

---

# Спецификация игры «МАФИЯ: МУТАЦИИ»

## 1. Концепция

Мобильная «Мафия» (настольная социальная игра) с чиби-персонажами в нуар-стиле 1930-х и **системой мутаций**: помимо классической роли каждый игрок получает дополнительную способность-мутацию, которая меняет то, *как* он играет свою роль, но не даёт победу в одиночку.

- Платформа: мобильные, ландшафт 16:9 (1376×768 как концепт-разрешение).
- Стол: 6 игроков (расширяемо до 8–10).
- Партия: ночь → рассвет → обсуждение → голосование.
- Арт: нуар-комикс 3D, чиби-пропорции, палитра `#0B1213 / #1E2E2D / #2FB07A / #43E08A / #C98A3E`.

## 2. Роли

| Роль | Фракция | Способность |
|---|---|---|
| МИРНЫЙ | мирные | нет способности, только голос и логика |
| ШЕРИФ | мирные | ночью проверяет одного игрока — видит его карту роли |
| ДОКТОР | мирные | ночью лечит одного игрока (себя — ограниченно) |
| МАФИЯ | мафия | ночью выбирает жертву вместе с напарниками |
| ДОН | мафия | решающий голос при выборе жертвы мафии |
| МУТАНТ | третья сторона | побеждает, если к финалу живы ≥ половины носителей мутаций |

## 3. Фазы

1. **Лобби** (05/14) — сбор стола, готовность, раздача ролей.
2. **Ночь** (15) — мафия выбирает цель, шериф проверяет, доктор лечит, мутации активируются (06).
3. **Рассвет** — объявление жертвы, лог событий.
4. **Обсуждение** (16) — речи, быстрые фразы, таймер.
5. **Голосование** (07) — казнь/пощада, счётчики.
6. **Финал** (21–24) — вскрытие всех карт, статистика.

## 4. Мутации — механика

Мутация — надстройка над ролью. Три слота на игрока (в UI — три кружка под портретом):

1. **Тело** — пассивка на восприятие/выживание.
2. **Разум** — активка с ограниченным зарядом.
3. **Тень** — скрытая способность, срабатывает при смерти или казни.

Примеры карт (экран 09):

| Карта | Эффект | Тип |
|---|---|---|
| ЖАБРЫ | не показывается в ночном логе | пассив |
| НЮХ | узнаёт, был ли сосед активен ночью | 1 заряд |
| ВТОРОЕ ЗРЕНИЕ | видит роль игрока, но раскрывается сам | 1 заряд, риск |
| ЯД | отравленный голосует вслепую | 1 заряд |
| КОГТИ | блокирует способность цели | 1 заряд |
| ХВОСТ | после казни оставляет ложный след в голосовании | пассив |
| РЕГЕНЕРАЦИЯ | переживает первое убийство, теряя мутацию | пассив |
| РОЙ | знает, сколько мутантов за столом | пассив |

Баланс:
- мутация не даёт победу сама — только информацию или защиту;
- активные мутации «шумят»: применение повышает счётчик подозрения (экран 18);
- сыворотка — валюта: 1 синтез = 1 мутация, провал = потеря сыворотки + случайный дебафф (08, 17).

## 5. Система обзора (ключевое решение)

**Одна экспозиция сцены, три точки камеры.** Свет, материалы, персонажи и декор не меняются — двигается только камера.

| Режим | Что видно | Зачем |
|---|---|---|
| `СВЕРХУ` (11) | стол сверху, кольцо голов, все улики/жетоны/рубашки | тактика, подсчёт голосов |
| `ОТ СЕБЯ` (12) | своё место снизу кадра: своя карта в руке, соперники напротив | погружение, чтение лиц |
| `СВОБОДНО` | орбита вокруг стола | осмотр, скриншоты |
| `СМЕНА МЕСТА` (13) | мини-карта стола, поворот обзора между 6 местами | взгляд с другого места |

Реализация: 6 камер-якорей по числу мест + 1 ортографическая сверху, интерполяция 0.3–0.5 с, лёгкий dof. Своё место всегда рендерится внизу кадра.

## 6. Тайна ролей (жёсткая логика)

1. Карта роли — личная; на столе все карты **рубашкой вверх**.
2. Рубашка **абсолютно одинаковая** у всех: тёмная, зелёная кромка, выдавленная шляпа в круге.
3. Свою карту видно только через панель `ВАША РОЛЬ` (05, 11) или в собственной руке (12).
4. Чужая карта вскрывается **только по праву**: проверка шерифа (панель `ПРОВЕРКА`, 12), казнь, финал.
5. Полное вскрытие — только на финалах 21–24.

## 7. Четыре финала — матрица

| Победили | Вы играли за | Экран | Заголовок |
|---|---|---|---|
| Мафия | мафию | `21_out_mafia_win.png` | ПОБЕДА МАФИИ · «ВЫ ИГРАЛИ ЗА МАФИЮ» |
| Мафия | мирного | `22_out_civilians_lose.png` | ПОРАЖЕНИЕ · «МАФИЯ ПОБЕДИЛА» |
| Мирные | мирного | `23_out_civilians_win.png` | ПОБЕДА · «МИРНЫЕ ПОБЕДИЛИ» |
| Мирные | мафию | `24_out_mafia_lose.png` | ПОРАЖЕНИЕ · «МИРНЫЕ ПОБЕДИЛИ» |

Экран выбирается парой (фракция-победитель, роль игрока). Каждый игрок видит только свой вариант.

## 8. Инвентарь экранов и их роль в UI-флоу

```
Splash → 02 загрузка → 03 меню
                            ├─ 04 выбор персонажа → 14 лобби → 05/11/12 стол → 15 ночь → 16 обсуждение → 07 голосование → 21–24 финал
                            ├─ 06 активация мутации (модалка)
                            ├─ 08 лаборатория → 09 коллекция
                            ├─ 17 магазин
                            ├─ 19 кодекс
                            └─ 13 обзор/ракурс (оверлей над столом, доступен всегда)
Событие в матче → 18 побочный эффект (оверлей)
```

## 9. Реквизит: канон и запреты

**Разрешено:** карта роли с выдавленным символом (шляпа, револьвер, звезда шерифа, мед. крест, череп, рукопожатие, противогаз), конверт с красной сургучной печатью, круглые металлические жетоны голосов, револьвер, пепельница с сигарой, латунная лампа, молоток, блокноты, пробирки и шприцы с зелёной сывороткой, ДНК-спираль.

**Запрещено:** игральные карты, масти, тузы, казино-фишки, рулетка — это другая игра.

Если когда-нибудь понадобится карточный режим (дурак и т.п.) — только как отдельный режим с выбором в меню (`МАФИЯ` / `КАРТОЧНЫЕ ИГРЫ`), со своим лобби и HUD, без смешения реквизита внутри матча.

## 10. Логотип / иконка

`assets/logo/25_logo_icon_1x1.png` — 1024×1024, 1:1, без текста: голова босса в шляпе, один глаз светится зелёным (мутация), вены, сигара.
Экспорт в `assets/icons/ic_launcher_{1024,512,192,144,96,72,48}.png`.
Google Play — 512×512; Android legacy — 48/72/96/144/192; adaptive icon — foreground 432×432, safe zone 264×264.


---

# Дополнение v2: события матча

## 11. Экран призрака (26)

Убитый или казнённый игрок не выпадает из матча, а переходит в режим наблюдателя:
- видит стол в текущем ракурсе (сверху / от себя / свободно — та же камера), но призраком над столом;
- **чат отключён** (метка «МОЛЧАТЬ»), чтобы не сливал тайны живым;
- доступны «СМОТРЕТЬ», «ЖАЛОБА», «ВЫЙТИ»;
- карты живых остаются рубашкой вверх — призрак тоже не видит ролей.

## 12. Рассвет и лог ночи (27)

Между ночью и обсуждением появляется экран итогов:
- строки лога: номер ночи, убитый игрок, спасённый доктором, сработавшие мутации;
- **вскрывается только карта жертвы** — смерть раскрывает роль, это единственное исключение из правила тайны внутри матча (второе — проверка шерифа);
- остальные карты остаются рубашкой вверх.

## 13. Награда дня (28)

Мета-экран удержания: 7 слотов, ежедневный стрик. Награды: сыворотка, шприц, набор карт мутаций, металлические жетоны, монеты, сундук на 7-й день.
Карточный режим этим экраном **не поддерживается** (в игре нет игральных карт).

---

# МАФИЯ: МУТАЦИИ — стайлгайд и 10 концепт-экранов

Мобильная настольная «Мафия» с чиби-персонажами и системой мутаций.
Все 10 картинок сгенерированы в одном стиле; ключевой арт `01_key_art.png` используется как референс для остальных.

---

## 1. Визуальный стиль (нерушимые якоря)

| Параметр | Значение |
|---|---|
| Рендер | стилизованный **нуар-комикс 3D**, cel-shading, крупные мягкие объёмы |
| Пропорции | **чиби**: огромная голова, маленькое тело, большие глаза, крошечные кисти |
| Свет | драматичный контрастный (chiaroscuro), тёплый янтарный контровой свет + токсично-зелёная подсветка снизу |
| Палитра | графит/тёмный тил `#0B1213`, `#1E2E2D`, тёмно-бирюзовый туман, зелёный акцент `#2FB07A` / `#43E08A`, янтарь `#C98A3E` |
| Контур | тонкий светло-серый комиксовый обвод по силуэту |
| Атмосфера | объёмный дым, виньетка, лёгкое зерно, спикизи 1930-х |
| UI | глянцевые тёмные скруглённые металлические панели со светящейся зелёной кромкой, крупные кнопки |
| Шрифт | округлый гротеск, русские надписи, капс |
| Мутации | светящиеся тиловые вены по коже, лишние глаза, зелёная сыворотка в пробирках и шприцах, ДНК-спираль в дымке |
| Формат | **16:9**, 1376×768 (мобильный ландшафт), безопасные поля ~6% под вырезы и системные полосы |

## 2. Экраны

| № | Файл | Экран |
|---|---|---|
| 01 | `01_key_art.png` | Ключевой арт / титул — эталон стиля |
| 02 | `02_loading.png` | Загрузка (прогресс-бар «ЗАГРУЗКА») |
| 03 | `03_main_menu.png` | Главное меню (ИГРАТЬ / МУТАЦИИ / ПРОФИЛЬ / НАСТРОЙКИ) |
| 04 | `04_character_select.png` | Выбор персонажа и роли + слоты мутаций |
| 05 | `05_game_table.png` | Игровой стол — основной HUD ночной фазы |
| 06 | `06_mutation_activation.png` | Активация мутации — карты способностей НЮХ / ВТОРОЕ ЗРЕНИЕ / ЯД |
| 07 | `07_day_voting.png` | Дневное голосование (КАЗНИТЬ / ПОЩАДИТЬ, таймер) |
| 08 | `08_mutation_lab.png` | Лаборатория — синтез и прокачка мутаций |
| 09 | `09_mutation_cards.png` | Коллекция карт мутаций (12/24, фильтры) |
| 10 | `10_victory.png` | Победа / итоги матча (очки, звёзды, награды) |

`preview.html` — контактный лист всех 10 экранов с подписями (открывается в предпросмотре).

## 3. Промпт-блок стиля (копировать в каждый новый экран)

> Same art style, same palette, same rendering and UI panel design as the reference image: stylized noir-comic chibi 3D look, charcoal-teal dark palette, warm amber rim light, toxic green-teal glow accents, thin light-gray outlines, glossy dark rounded metal UI panels with green inner glow, volumetric fog. 16:9 landscape MOBILE GAME **[НАЗВАНИЕ ЭКРАНА]** screen. **[СЦЕНА]**. **[UI-ЭЛЕМЕНТЫ И НАДПИСИ]**. Cinematic lighting, high detail, crisp readable Cyrillic, mobile-game UI concept art.

Всегда передавайте `01_key_art.png` (и профильный экран — 03 для меню, 05 для HUD) в качестве reference-изображений: это и держит идентичность.

## 4. Мутации — как это играется (черновик механики)

Мутация — **вторая, надстраиваемая над ролью способность**, которая выдаётся на старте раунда или покупается за очки. Роль остаётся классической, мутация меняет *как* вы её играете.

**Три слота на игрока** (в UI — три кружка под портретом):
1. **Тело** — пассивка на восприятие/выживание
2. **Разум** — активка с ограниченным зарядом
3. **Тень** — скрытая способность, срабатывает при смерти или казни

**Примеры карт:**
| Карта | Эффект | Цена |
|---|---|---|
| ЖАБРЫ | дышит «под водой»: не показывается в ночном логе | пассив |
| НЮХ | узнаёт, был ли сосед активен ночью | 1 заряд |
| ВТОРОЕ ЗРЕНИЕ | видит роль одного игрока, но раскрывается сам | 1 заряд, риск |
| ЯД | отравленный голосует «за» вслепую | 1 заряд |
| КОГТИ | блокирует способность цели | 1 заряд |
| ХВОСТ | после казни оставляет ложный след в голосовании | пассив |
| РЕГЕНЕРАЦИЯ | переживает первое убийство, но теряет мутацию | пассив |
| РОЙ | знает, сколько мутантов за столом | пассив |

**Правила баланса:**
- Мутация **не** даёт победу сама — только информацию или защиту.
- Активные мутации «шумят»: применение повышает шанс, что тебя раскроют (счётчик подозрения).
- Сыворотка — валюта: 1 синтез = 1 мутация, провал синтеза = потеря сыворотки и случайный дебафф.
- Фракция «МУТАНТЫ» — отдельная третья сторона: побеждают, если к финалу живы ≥ половины носителей мутаций. Это и есть крючок «Чиби Мафия Мутации» против классики.

## 5. Дальше можно сделать

- Чистые фоны без надписей под вёрстку UI в движке
- Портреты 8–12 персонажей в едином стиле (для карточек выбора)
- Иконки мутаций 256×256 (сет из 12–16 штук)
- Вертикальные 9:16 версии для мобильного портрета
- Анимационные раскадровки: ночь → рассвет → голосование

---

# Дополнение: экраны 11–19 и система обзора

## 6. Обзор (камера) — ключевое решение

**Одна экспозиция, три точки обзора.** Свет, материалы, персонажи и декор сцены не меняются — двигается только камера. Переход между видами читается как «поворот головы», а не как загрузка новой локации.

| Режим | Что видит игрок | Для чего |
|---|---|---|
| `СВЕРХУ` (экран 11) | стол сверху, кольцо из 6 голов, все карты/фишки/улики на столе как на ладони | тактика, подсчёт голосов, разбор спорных ситуаций |
| `ОТ СЕБЯ` (экран 12) | своё место снизу кадра: свои карты в руках, соперники напротив | погружение, чтение лиц, «я за этим столом» |
| `СВОБОДНО` | орбита вокруг стола | осмотр деталей, скриншоты |
| `СМЕНА МЕСТА` (экран 13) | мини-карта стола с 6 позициями, поворот обзора между ними | посмотреть на стол «глазами» другого места |

**Рекомендация по реализации:** 6 камер-«якорей» по числу мест + 1 ортографическая сверху; между ними интерполяция 0.3–0.5 с с лёгким dof, чтобы не терять ориентацию. Своё место всегда рендерится внизу кадра — тогда свои карты и руки читаются мгновенно.

Почему не 6 разных экспозиций: свой ракурс всегда снизу + неизменный свет = один набор ассетов и одна «правда» о сцене; 6 разных экспозиций пришлось бы освещать и артировать по отдельности.

## 7. Новые экраны

| № | Файл | Экран | Зачем нужен |
|---|---|---|---|
| 11 | `11_view_topdown.png` | Вид сверху | тактический обзор, переключаемый |
| 12 | `12_view_first_person.png` | Вид от себя | погружение с места игрока |
| 13 | `13_view_switcher.png` | Переключатель ракурса | карта мест + режимы камеры |
| 14 | `14_lobby.png` | Лобби 5/6 | сбор стола, поиск игрока, «готов» |
| 15 | `15_night_target.png` | Ночь: выбор цели | ядро ночной фазы мафии |
| 16 | `16_discussion_chat.png` | Обсуждение + чат | дневная болтовня, быстрые фразы |
| 17 | `17_shop.png` | Магазин | трата золота на сыворотки и карты |
| 18 | `18_side_effect.png` | Побочный эффект | экран-событие: мутация подставила игрока |
| 19 | `19_codex_roles.png` | Кодекс | правила и роли для новичков |
| 20 | `20_defeat.png` | Поражение | парный к экрану победы — **догенерируется следующим сообщением** (лимит 10 изображений на ход) |

## 8. Что ещё логично добавить позже

- Экран призрака (наблюдение после казни/убийства) — самый «мафиозный» из недостающих
- Ежедневная награда / прогресс-пас
- Профиль, достижения, таблица лидеров
- Настройки (звук, вибро, скорость фаз, язык)
- Обучение: маскed-наставник объясняет правила
- Финал сезона / развязка истории

---

# Правка: канон реквизита (обязательно)

**В «Мафии» нет игральных карт и казино-фишек.** Карта в игре = роль или мутация. Всё, что похоже на покер, — ошибка.

| Разрешено | Запрещено |
|---|---|
| карта роли с выдавленным символом (шляпа, револьвер, звезда шерифа, мед. крест, череп, противогаз) | игральные карты, масти, тузы, веера карт в руках |
| конверт с красной сургучной печатью | фишки казино, рулетка, «банк» |
| круглые металлические жетоны голосов | карточные «рубашки» с узором как у покера |
| револьвер, пепельница с сигарой, латунная лампа, молоток, блокноты | — |
| пробирки, шприцы, зелёная сыворотка, ДНК | — |

**Перегенерированы под канон:** 01, 05, 10, 11, 12, 13, 14, 15. Добавлен экран 20 «Поражение».
**Осталось дочистить:** мелкие фишки на 12 и 20, одиночная карта на полу в 03 и 07.

## 9. Если делать карточный режим (дурак и т.п.)

Только как **отдельный режим**, не смешивая с «Мафией»:
1. В главном меню — выбор режима: `МАФИЯ` / `КАРТОЧНЫЕ ИГРЫ` (две разные плашки, разный реквизит и разные акценты: у мафии зелёная сыворотка, у карт — тёплый янтарь/красное сукно).
2. Отдельный лобби и отдельный HUD (в карточном режиме фишки и карты уместны, в мафии — нет).
3. Общее: чиби-персонажи, палитра, контур, форма UI-панелей — чтобы продукты читались как одна вселенная.

## 10. Полный список экранов (20)

01 ключевой арт · 02 загрузка · 03 меню · 04 выбор персонажа · 05 стол (3/4) · 06 активация мутации · 07 голосование · 08 лаборатория · 09 коллекция · 10 победа · **11 вид сверху** · **12 вид от себя** · **13 переключатель ракурса** · 14 лобби · 15 ночь: выбор цели · 16 обсуждение + чат · 17 магазин · 18 побочный эффект · 19 кодекс · **20 поражение**

---

# Правка 2: тайна ролей и четыре финала

## 11. Правила видимости карт (жёсткое требование)

1. **Карта роли — личная.** На столе все карты лежат только **рубашкой вверх**.
2. **Рубашка у всех абсолютно одинаковая**: тёмная карта, тонкая зелёная кромка, выдавленный знак — шляпа в круге. Никаких символов, имён и подсказок на рубашке.
3. **Своя карта** видна игроку либо в руке (вид «от себя», экран 12), либо через приватную панель `ВАША РОЛЬ` (экраны 05, 11) — с иконкой замка/глаза.
4. **Чужая карта вскрывается только по праву**: шериф проверил (панель `ПРОВЕРКА` на экране 12), вскрытие при казни, финал матча. В остальных случаях — только рубашка.
5. **Полное вскрытие всех ролей** — только на финальных экранах 21–24.

## 12. Четыре финала: матрица «победившая фракция × ваша роль»

| Победили | Вы играли за | Экран | Заголовок | Настроение |
|---|---|---|---|---|
| Мафия | мафию | `21_out_mafia_win.png` | ПОБЕДА МАФИИ · «ВЫ ИГРАЛИ ЗА МАФИЮ» | зелёный триумф, гранж-конфетти из жетонов |
| Мафия | мирного | `22_out_civilians_lose.png` | ПОРАЖЕНИЕ · «МАФИЯ ПОБЕДИЛА» | холодный синий, ваша карта «МИРНЫЙ» |
| Мирные | мирного | `23_out_civilians_win.png` | ПОБЕДА · «МИРНЫЕ ПОБЕДИЛИ» | тёплый золотой свет, карта «ШЕРИФ» |
| Мирные | мафию | `24_out_mafia_lose.png` | ПОРАЖЕНИЕ · «МИРНЫЕ ПОБЕДИЛИ» | серо-синий, наручники, ваша карта вскрыта шерифом |

Каждый игрок видит **только свой** вариант — определяется парой (фракция-победитель, его роль). На всех четырёх идёт финальное вскрытие карт с разными символами (шляпа, револьвер, череп / звезда шерифа, мед. крест, рукопожатие).

## 13. Логотип / иконка APK

`25_logo_icon_1x1.png` — 1024×1024, 1:1, без текста.
Голова босса: шляпа, прищуренный глаз, светящийся зелёный мутировавший глаз, вены на щеке, сигара. Тёмный радиальный фон, зелёная кромка, мотив ДНК по углам.

Экспорт: `icons/ic_launcher_{1024,512,192,144,96,72,48}.png`.
- Google Play: 512×512.
- Android legacy: 48/72/96/144/192.
- Adaptive icon: foreground 432×432, safe zone 264×264 (голова проходит с запасом).
- Если стор отклонит сигару — есть смысл сделать версию без неё (не сгенерирована, по запросу).

**Статус:** 10_victory.png и 20_defeat.png → папка `legacy/`, заменены экранами 21–24.

---

# Промпты всех экранов (источник для перегенерации)

Формат: **файл · соотношение · референсы · промпт**.
Общий стилевой префикс вставляется в каждый промпт (см. ниже). Все экраны — 16:9, кроме логотипа (1:1).

## STYLE PREFIX (вставлять всегда)

```
Same art style, same palette, same rendering and UI panel design as the reference images:
stylized noir-comic chibi 3D look, chibi proportions (huge expressive heads, tiny bodies, big eyes),
cel-shaded 3D render with dramatic chiaroscuro, charcoal-teal dark palette (#0B1213, #1E2E2D),
warm amber rim light, toxic green-teal glow accents (#2FB07A, #43E08A), thin light-gray comic outlines,
glossy dark rounded metal UI panels with green inner glow, volumetric fog, film-grain vignette,
1930s speakeasy atmosphere, rounded Cyrillic sans-serif caps labels.
```

## PROP CONSTRAINTS (вставлять всегда)

```
NO playing cards, NO card suits, NO aces, NO casino chips, NO roulette — this is a Mafia game.
Only Mafia props: role cards with embossed symbols (fedora hat, revolver, sheriff star, medical cross,
skull, handshake, gas mask), sealed envelope with red wax seal, plain round metal vote tokens,
revolver, ashtray with a cigar, brass table lamp, gavel, notebooks, serum vials and syringes,
glowing green serum, DNA helix motif.
Role cards are SECRET: all cards on the table lie FACE-DOWN with ABSOLUTELY IDENTICAL backs
(dark charcoal, thin green rim, one embossed fedora-in-circle emblem). No symbols, names or role
hints visible on any card. Nobody holds a card face-up except the player's own card.
```

---

## 01 · Ключевой арт / титульный экран
`assets/screens/01_key_art.png` · 16:9 · refs: предыдущая версия 01 (для стиля)

```
[STYLE PREFIX] [PROP CONSTRAINTS]
Key art / title screen for a mobile game "МАФИЯ: МУТАЦИИ". Five chibi noir mafia characters in
1930s suits and fedoras around a round wooden table: the boss in the middle with a cigar, a nervous
sweating player, an angry one, a doctor, and on the right the half-mutated character with glowing teal
veins and one extra glowing eye holding a dripping green serum vial. On the table: identical face-down
role cards, sealed envelope with red wax seal, plain metal vote tokens, revolver, ashtray with burning
cigar, glowing green vials. Background: glowing green DNA helix and floating serum vials in fog.
Big bold Russian logo "МАФИЯ" with subtitle "МУТАЦИИ" at the top, glossy dark metal frames in corners,
bottom button "ИГРАТЬ". Cinematic poster lighting, high detail, crisp readable Cyrillic.
```

## 02 · Загрузка
`assets/screens/02_loading.png` · 16:9 · refs: 01

```
[STYLE PREFIX]
16:9 landscape mobile game LOADING SCREEN. Center: chibi mafia boss in fedora and trench coat seen
from behind in silhouette, standing in fog with a glowing green serum vial in his hand, giant glowing
DNA helix and floating bubbles behind him. Faded group of five chibi mafia silhouettes in the background.
Bottom: wide rounded dark progress bar filled ~65% with glowing green liquid, bold Russian text
"ЗАГРУЗКА" above it. Small rotating card and vial loading icons. Minimal composition, cinematic
spotlight from above.
```

## 03 · Главное меню
`assets/screens/03_main_menu.png` · 16:9 · refs: 01

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME MAIN MENU. Left third: vertical stack of four glossy rounded dark buttons
with green glowing edges: "ИГРАТЬ", "МУТАЦИИ", "ПРОФИЛЬ", "НАСТРОЙКИ". Top-left: small player profile
card with tiny chibi avatar, level badge and coins icon. Right two thirds: hero chibi mafia boss in
pinstripe suit, fedora and cigar in a smoky distillery room, glowing teal mutated veins on one arm,
holding a green serum vial; huge glowing DNA helix and shelf of serum vials behind. Top-right: sound
and help icon buttons. Logo "МАФИЯ" + subtitle "МУТАЦИИ" at the top.
```

## 04 · Выбор персонажа
`assets/screens/04_character_select.png` · 16:9 · refs: 01, 03

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME CHARACTER SELECT. Center: one large highlighted chibi noir mafia character
in trench coat and fedora on a glowing green podium, half-mutated with teal veins and one glowing eye,
holding a serum vial. Left/right: rows of smaller chibi portrait cards in rounded dark frames with
Russian role labels: "МАФИЯ", "ДОН", "ШЕРИФ", "ДОКТОР", "МИРНЫЙ", "МУТАНТ". Selected frame glows green.
Bottom: big green button "ВЫБРАТЬ" and a row of three mutation slot circles, one filled with a vial icon.
Top header "ВЫБОР ИГРОКА".
```

## 05 · Игровой стол, ракурс 3/4 (основной HUD)
`assets/screens/05_game_table.png` · 16:9 · refs: 01, 03

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME IN-GAME SCREEN. Three-quarter view of a big round wooden table in a dim
1930s speakeasy, seen from the player's seat. Six chibi mafia players: cigar-smoking boss, nervous
sweating player, half-mutated with teal veins and one glowing eye, a player holding his card to his
chest, a doctor with a syringe, a gas-masked mobster. Each has one identical FACE-DOWN role card in
front of him. Mobile UI: top bar with six round avatars; left vertical action icons (eye, serum vial,
face-down role card, chat); bottom-left rounded button "ВАША РОЛЬ" with a tiny lock icon (peek only at
your own card); bottom center big green glowing button "НОЧЬ". Cinematic lamplight from above.
```

## 06 · Активация мутации
`assets/screens/06_mutation_activation.png` · 16:9 · refs: 01, 04

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME MUTATION ACTIVATION modal. Center: chibi mafia character grimacing during
transformation, glowing teal veins spreading over neck and arm, a third eye opening on his forehead,
green serum injected into his arm with a syringe, green sparks and floating bubbles. Around him three
large rounded glossy dark ability cards with green glowing borders, Cyrillic titles: "НЮХ",
"ВТОРОЕ ЗРЕНИЕ", "ЯД", each with a serum icon. Bottom: big green button "ВВЕСТИ". Top header "МУТАЦИЯ".
Dramatic green underlighting.
```

## 07 · Дневное голосование
`assets/screens/07_day_voting.png` · 16:9 · refs: 01, 05

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME DAY VOTING SCREEN. Six chibi mafia players standing around the round table
shouting and pointing at each other, one nervous sweating accused character, one with glowing mutated
teal veins and glowing eye; notebooks, ballots and a gavel on the table, warm dusty daylight through a
dirty window. Mobile UI: horizontal row of six small player avatar cards at the top with green vote
counters and red cross marks; big rounded buttons under the accused "КАЗНИТЬ" and "ПОЩАДИТЬ";
a small timer circle with seconds. Top header "ГОЛОСОВАНИЕ".
```

## 08 · Лаборатория мутаций
`assets/screens/08_mutation_lab.png` · 16:9 · refs: 01, 06

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME MUTATION LAB / UPGRADE. Center: big glass alchemical tank full of glowing
green serum with bubbles, containing a floating chibi mafia silhouette with glowing veins; brass pipes,
gauges, microscope, racks of serum vials, chalkboard with DNA drawings, chibi scientist in a dirty white
coat and glasses holding a flask and grinning. UI: three rounded upgrade panels on the right with green
fill bars labelled "УРОВЕНЬ 3"; row of six vial icons at the bottom, one lit. Bottom center big green
button "СИНТЕЗ". Top header "ЛАБОРАТОРИЯ".
```

## 09 · Коллекция мутаций
`assets/screens/09_mutation_cards.png` · 16:9 · refs: 01, 06

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME COLLECTION screen with a grid of collectible MUTATION cards (ability cards,
not playing cards). Five tall rounded dark cards with green glowing frames, each with a chibi body-part
illustration and a Cyrillic title: "ЖАБРЫ", "КОГТИ", "ХВОСТ", "ГЛАЗА", "ЯД". Center card big and pulled
forward with a chibi noir character showing glowing teal gills and claws, serum sparks. Top header
"КОЛЛЕКЦИЯ" and counter "12 / 24". Bottom filter tabs and big green button "УЛУЧШИТЬ". Dark smoky
background with floating cards and green bokeh.
```

## 11 · Вид сверху (переключаемый ракурс)
`assets/screens/11_view_topdown.png` · 16:9 · refs: 01, 05

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME TOP-DOWN (bird's eye) TABLE VIEW. Camera directly above the round table
looking straight down: six chibi mafia characters in fedoras seen from above in a perfect ring, the lamp
glowing in the center of the green-felt table, one identical FACE-DOWN role card in front of each player,
sealed envelope with red wax seal in the middle, plain metal vote tokens, revolver, ashtray, glowing
serum vials, syringe; one player highlighted with a green targeting circle. Private HUD inset panel in
the bottom-right corner showing ONLY the player's own role card FACE-UP with an embossed fedora and the
Russian word "МАФИЯ", labelled "ВАША РОЛЬ" with an eye icon. Top bar with six round avatars, left action
icons, top-right pill "СВЕРХУ", bottom-left "ФАЗА 1", bottom center green button "НОЧЬ".
```

## 12 · Вид от себя (место игрока)
`assets/screens/12_view_first_person.png` · 16:9 · refs: 01, 05

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME FIRST-PERSON SEAT VIEW. Camera sits at one of the six chairs: the player's
own chibi hands at the bottom hold the ONLY face-up card — a role card with an embossed SHERIFF STAR and
the Russian word "ШЕРИФ"; two more of his cards lie face-down on the table edge. Across the table five
chibi mafia opponents face the camera, each with an identical FACE-DOWN role card in front of him.
Private HUD panel on the right labelled "ПРОВЕРКА", showing ONE opponent's card flipped FACE-UP because
the sheriff checked him — revealed card has an embossed handshake and the word "МИРНЫЙ" with a small green
checkmark. UI: top bar with five round avatars, pill "ОТ СЕБЯ", left action icons, bottom-left "ВАША РОЛЬ",
bottom center green button "ХОД".
```

## 13 · Переключатель ракурса / мест
`assets/screens/13_view_switcher.png` · 16:9 · refs: 01, 11

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME CAMERA / SEAT SWITCH overlay. Background: same speakeasy table with six chibi
players, dimmed and blurred behind a translucent dark panel. Left: glossy rounded dark mini-map of the
round table seen from above with six numbered seat markers in a ring, one glowing green marked "вы", and
curved rotate arrows around the ring. Right: three big rounded selectable buttons stacked: "СВЕРХУ",
"ОТ СЕБЯ", "СВОБОДНО" (middle highlighted with green glow), two arrow buttons under them, label "РАКУРС".
Bottom center big green button "ПРИМЕНИТЬ". Top header "ОБЗОР".
```

## 14 · Лобби 5/6
`assets/screens/14_lobby.png` · 16:9 · refs: 01, 03

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME LOBBY / MATCHMAKING ROOM. Back room of the speakeasy, six chairs around a
round table seen at an angle; five seats filled with chibi mafia players chatting, waving, drinking;
the front chair empty with a glowing green dashed outline meaning "searching". Identical FACE-DOWN role
cards in front of each seat, sealed envelope, metal vote tokens, floating serum vials. UI: six rounded
seat cards in a horizontal row at the bottom (one empty with spinner and "ПОИСК", others with avatars,
LVL badges, green checkmarks); top center counter "5 / 6"; big green button "ГОТОВ"; small buttons
"ПРИГЛАСИТЬ" and a chat icon. Top header "ЛОББИ".
```

## 15 · Ночь: выбор цели
`assets/screens/15_night_target.png` · 16:9 · refs: 01, 11

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 landscape MOBILE GAME NIGHT TARGET SELECTION. High-angle three-quarter view of the round table,
deep blue-teal night lighting, lamp barely glowing. Players sit with heads down; two awake: a mafia boss
leaning forward with a sinister grin and the half-mutated character with glowing teal veins and one
glowing eye. Two opponents marked with red targeting reticles, one selected with a bright green reticle,
a floating skull icon and a serum vial above his head. Every role card FACE-DOWN with identical backs.
UI: top bar with sleeping player avatars and z-z-z icons, header "НОЧЬ · ВЫБОР ЦЕЛИ", left action icons,
bottom-left label "МАФИЯ", bottom center green button "УБРАТЬ".
```

## 16 · Обсуждение + чат
`assets/screens/16_discussion_chat.png` · 16:9 · refs: 01, 07

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME DAY DISCUSSION / CHAT. Same round table in dusty amber daylight, six chibi
mafia players arguing — one standing on a chair shouting, one pointing accusingly, one shrugging, the
half-mutated one hiding his glowing arm. Comic speech bubbles with short Russian lines: "ЭТО ОН!",
"Я МИРНЫЙ", "У МЕНЯ АЛИБИ". UI: right side a tall glossy dark chat log panel with message rows and small
avatars, quick-phrase chips ("АЛИБИ", "ПРОВЕРЬ", "МОЛЧАТЬ") and a text input with a send button; top
center header "ОБСУЖДЕНИЕ" with a countdown circle showing 30; bottom-left "МИКРОФОН" with a mute icon.
```

## 17 · Магазин
`assets/screens/17_shop.png` · 16:9 · refs: 01, 08

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME SHOP. Shady black-market counter inside the speakeasy: wooden cabinet with
rows of glowing green serum vials, glass bell jars, brass scale; chibi shopkeeper mutant behind the
counter with four eyes and a dirty apron grinning and holding out a vial; warm lamp above. UI: three tall
rounded product cards in the foreground with glowing vial icons, Russian titles ("СЫВОРОТКА", "ЯД",
"НАБОР КАРТ"), coin prices and small green buy buttons; top-right wallet counter with a plus button; top
center header "МАГАЗИН"; bottom row of category tabs with icons.
```

## 18 · Побочный эффект мутации
`assets/screens/18_side_effect.png` · 16:9 · refs: 01, 06

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME EVENT SCREEN: MUTATION SIDE EFFECT / BACKFIRE. Chibi mafia character in a
torn suit convulsing over the table, cracked empty serum vial falling from his hand, sickly green cracks
spreading across face and arms, one eye fully green, green smoke from his collar; other players recoiling
and pointing, spilled serum and a broken syringe on the floor. Bold comic text in Russian "ПОБОЧНЫЙ
ЭФФЕКТ" at the top with a smaller line "ТЕПЕРЬ ВЫ ВИДНЫ". UI: one rounded notification card with a
purple-red accent and a warning icon listing a debuff row "ПОДОЗРЕНИЕ +2"; big green button "ПОНЯТНО".
```

## 19 · Кодекс ролей
`assets/screens/19_codex_roles.png` · 16:9 · refs: 01, 04

```
[STYLE PREFIX]
16:9 landscape MOBILE GAME CODEX / ROLES LIBRARY. Dark wooden bookshelf wall of the speakeasy with old
books, chalkboard with DNA drawings, and a large hero illustration area: chibi mafia don in fedora and
pinstripe suit, arms crossed, glowing teal veins on his neck, two silhouetted accomplices behind him in
fog. UI: left vertical list of rounded role tabs with icons and Russian names ("МАФИЯ", "ДОН", "ШЕРИФ",
"ДОКТОР", "МУТАНТ"); right rounded description panel with a few Russian text lines and two stat icons
(eye, vial); bottom row of small mutation icons; top header "КОДЕКС"; close button top-right.
```

## 21 · ФИНАЛ: мафия победила — вы мафия
`assets/screens/21_out_mafia_win.png` · 16:9 · refs: legacy/10_victory.png, 01

```
[STYLE PREFIX]
16:9 MOBILE GAME END SCREEN — "МАФИЯ ПОБЕДИЛА", shown to a player who IS mafia. Two triumphant chibi
mafia characters on the round table, arms raised, glowing teal veins, cigars, green serum vial; behind
them two defeated civilians slumped in chairs. FINAL REVEAL: role cards lie FACE-UP in a row on the
table, each with a different embossed symbol (fedora, revolver, skull / sheriff star, medical cross).
Bold green header "ПОБЕДА МАФИИ" + smaller line "ВЫ ИГРАЛИ ЗА МАФИЮ". Bottom UI: highlighted panel with
a face-up card showingfedora and the word "МАФИЯ"; stat rows "ОЧКИ", "УБИЙСТВА", "РАУНДЫ"; buttons
"ЕЩЁ" и "МЕНЮ".
```

## 22 · ФИНАЛ: мафия победила — вы мирный
`assets/screens/22_out_civilians_lose.png` · 16:9 · refs: legacy/20_defeat.png, 01

```
[STYLE PREFIX] but COLD DESATURATED blue-teal palette with dull purple-red accents.
16:9 MOBILE GAME END SCREEN — "МАФИЯ ПОБЕДИЛА", shown to a CIVILIAN player, reads as a loss. Two
victorious mafia characters standing over the table, one with a smoking revolver, one raising a glowing
serum vial; in the foreground the player's own chibi character sits defeated with his hat in his hands.
FINAL REVEAL: role cards FACE-UP on the table with different embossed symbols. Header "ПОРАЖЕНИЕ" +
subtitle "МАФИЯ ПОБЕДИЛА". Bottom UI: dimmed panel with a face-up card showing a handshake and the word
"МИРНЫЙ"; stat rows "МЕСТО 5", "ОЧКИ 3200"; buttons "ЕЩЁ", "МЕНЮ".
```

## 23 · ФИНАЛ: мирные победили — вы мирный
`assets/screens/23_out_civilians_win.png` · 16:9 · refs: legacy/10_victory.png, 19

```
[STYLE PREFIX] with a warm optimistic golden-amber light layered on top.
16:9 MOBILE GAME END SCREEN — "МИРНЫЕ ПОБЕДИЛИ", shown to a CIVILIAN player. Three victorious chibi
civilians — sheriff raising his hat, doctor with a stethoscope, young player cheering — around the table;
two mafia characters sit defeated with hands tied, their green veins fading and cracking. FINAL REVEAL:
role cards FACE-UP with different embossed symbols. Header "ПОБЕДА" + subtitle "МИРНЫЕ ПОБЕДИЛИ".
Bottom UI: highlighted panel with a face-up sheriff star card and the word "ШЕРИФ"; stat rows "ОЧКИ",
"ПРОВЕРКИ", "РАУНДЫ"; buttons "ЕЩЁ", "МЕНЮ".
```

## 24 · ФИНАЛ: мирные победили — вы мафия
`assets/screens/24_out_mafia_lose.png` · 16:9 · refs: legacy/20_defeat.png, 07

```
[STYLE PREFIX] in a COLD GRAY-BLUE tone with dead green light fading out.
16:9 MOBILE GAME END SCREEN — "МИРНЫЕ ПОБЕДИЛИ", shown to a MAFIA player. The player's chibi mafia boss
kneeling in front of the table, hands cuffed behind his back, hat fallen on the floor, cracked dark veins;
behind the table three triumphant civilians, the sheriff holding up one face-up card with an embossed
fedora revealing him. FINAL REVEAL: all role cards FACE-UP. Header "ПОРАЖЕНИЕ" + subtitle "МИРНЫЕ
ПОБЕДИЛИ". Bottom UI: dimmed panel with a face-up fedora card and the word "МАФИЯ"; stat rows "МЕСТО 4",
"ОЧКИ 5400"; buttons "ЕЩЁ", "МЕНЮ".
```

## 25 · Логотип / иконка APK (1:1)
`assets/logo/25_logo_icon_1x1.png` · **1:1 квадрат** · refs: 01

```
Square 1:1 mobile app icon / game logo for "МАФИЯ: МУТАЦИИ", designed to stay readable at 48x48:
ONE single chibi mafia boss head filling most of the frame, huge head, tiny shoulders — dark fedora
pulled low, one normal eye narrowed under the brim, the other eye glowing toxic green (mutation), thin
glowing green mutant veins on cheek and neck, cigar in the corner of the mouth, smirking. Perfectly
square canvas, head centered and cropped tightly, strong simple silhouette. Background: deep
charcoal-teal radial gradient, subtle glowing green rim circle, faint DNA helix motif in corners,
NO text, no letters, no watermark. Stylized noir-comic chibi 3D, cel-shaded, thin light-gray outline,
glossy dark surfaces, warm amber rim light on the hat brim, toxic green glow from the eye and veins.
Clean, bold, premium mobile game icon, no border, no mockup, no phone frame.
```

---

## Цепочка референсов (важно для стилевой идентичности)

```
01 (якорь) → 02, 03, 04, 05, 07, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25
05        → 11 (сверху), 12 (от себя), 13 (переключатель)
06        → 08, 09, 18
legacy/10, legacy/20 → 21–24 (финалы)
```

Всегда передавай `01_key_art.png` референсом — это держит палитру, контур, форму панелей и персонажей.


---

# v2: правки и новые экраны

## Правки (перегенерация с референсом на собственную предыдущую версию)

| Файл | Что чинили |
|---|---|
| `03_main_menu.png` | убрать карту с пола → конверт с сургучом, монеты, пробирки |
| `07_day_voting.png` | убрать карту с пола → баллотировки, блокнот, молоток; карты ролей рубашкой вверх |
| `12_view_first_person.png` | убрать казино-фишки → металлические жетоны и монеты |
| `13_view_switcher.png` | убрать карты из рук фоновых персонажей (руки пустые / стакан) |
| `14_lobby.png` | все карты рубашкой вверх, фишки убрать |

Формулировка, которая сработала лучше всего:
```
STRICT FIX: no character may hold any card in his hands — the background players' hands must be
EMPTY, resting on the table or holding a glass of whiskey. All role cards lie flat on the table
FACE-DOWN, and every card back is ABSOLUTELY IDENTICAL: dark charcoal, thin glowing green rim,
one embossed fedora-in-circle emblem, no symbols, no names, nothing readable.
```

## 26 · Экран призрака (наблюдение после смерти)
`assets/screens/26_ghost.png` · 16:9 · refs: 01, 11

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 MOBILE GAME "GHOST / SPECTATOR" SCREEN shown to a player who was killed. Scene: the ghost of the
player's chibi mafia character — translucent pale blue-white, floating cross-legged above and behind the
round table, sad but curious expression, hat floating slightly off his head, faint cyan glow and floating
particles; below him the five living chibi players sit around the table unaware, cards face-down, drinks,
ashtray, lamp glowing, everything cool desaturated with a slight blur. UI: top center translucent badge
"ВЫ ПРИЗРАК" with a ghost icon; muted chat icon with a red cross and the word "МОЛЧАТЬ"; bottom row of
three small outline buttons "СМОТРЕТЬ", "ЖАЛОБА", "ВЫЙТИ"; small eye icon top-right. Melancholic but
funny mood.
```

## 27 · Рассвет и лог ночи
`assets/screens/27_dawn_log.png` · 16:9 · refs: 01, 15

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 MOBILE GAME "DAWN / NIGHT RESULTS" SCREEN. Cold blue morning light through the dirty speakeasy
window, dust motes; the five living chibi players around the table looking down; one empty tipped-over
chair with a broken glass and a dead lamp; on the table ONE role card turned FACE-UP (the victim's role —
death reveals the role) with an embossed handshake; the other players' cards face-down with identical
backs; a chalk outline of a fedora on the floor for dark humour. UI: large rounded dark log panel listing
"НОЧЬ 2", "УБИТ: ИГРОК 4", "ДОКТОР СПАС ИГРОКА 2" with small icons; green button "ДАЛЬШЕ"; sunrise icon
and header "РАССВЕТ".
```

## 28 · Награда дня
`assets/screens/28_daily_reward.png` · 16:9 · refs: 01, 17

```
[STYLE PREFIX] [PROP CONSTRAINTS]
16:9 MOBILE GAME DAILY REWARD SCREEN. Chibi mafia boss opening a battered wooden crate on the speakeasy
table, green light pouring out, three glowing serum vials floating up in a spiral of green sparks; a chibi
thug greedily rubbing his hands; torn wall calendar with a circled date on the brick wall. UI: horizontal
row of seven rounded day-slots, the first six claimed with green checkmarks and vial/coin icons, the
seventh big and glowing with a gift crate icon; big green button "ЗАБРАТЬ"; streak counter with a flame
icon and "7 ДНЕЙ"; header "НАГРАДА ДНЯ".
```

## TODO по этим трём
- 28: подписи слотов вышли «ДАН 1…6» — перегенерировать с явным требованием «ДЕНЬ 1 … ДЕНЬ 7».
- 27: в нижней части кадра виден веер карт рубашками вверх — допустимо, но лучше убрать.
