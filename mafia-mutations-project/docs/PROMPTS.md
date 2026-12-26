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
