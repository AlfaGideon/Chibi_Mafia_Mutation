#!/usr/bin/env python3
"""Пересобрать preview.html из assets/screens + assets/logo.
Требуется Pillow:  pip install pillow
Запуск из корня репозитория:  python3 tools/build_preview.py
"""
import base64, io, glob, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TITLES = {
    '01_key_art.png': '01 · Ключевой арт / титул — эталон стиля',
    '02_loading.png': '02 · Загрузка',
    '03_main_menu.png': '03 · Главное меню',
    '04_character_select.png': '04 · Выбор персонажа',
    '05_game_table.png': '05 · Стол 3/4 (основной HUD)',
    '06_mutation_activation.png': '06 · Активация мутации',
    '07_day_voting.png': '07 · Дневное голосование',
    '08_mutation_lab.png': '08 · Лаборатория',
    '09_mutation_cards.png': '09 · Коллекция мутаций',
    '11_view_topdown.png': '11 · Вид сверху',
    '12_view_first_person.png': '12 · Вид от себя',
    '13_view_switcher.png': '13 · Переключатель ракурса',
    '14_lobby.png': '14 · Лобби 5/6',
    '15_night_target.png': '15 · Ночь: выбор цели',
    '16_discussion_chat.png': '16 · Обсуждение + чат',
    '17_shop.png': '17 · Магазин',
    '18_side_effect.png': '18 · Побочный эффект',
    '19_codex_roles.png': '19 · Кодекс ролей',
    '21_out_mafia_win.png': '21 · Финал: мафия победила — вы мафия',
    '22_out_civilians_lose.png': '22 · Финал: мафия победила — вы мирный',
    '23_out_civilians_win.png': '23 · Финал: мирные победили — вы мирный',
    '24_out_mafia_lose.png': '24 · Финал: мирные победили — вы мафия',
    '26_ghost.png': '26 · Экран призрака (наблюдение после смерти)',
    '27_dawn_log.png': '27 · Рассвет и лог ночи',
    '28_daily_reward.png': '28 · Награда дня',
}

def b64(path, width=980, fmt='JPEG'):
    im = Image.open(path).convert('RGB')
    im.thumbnail((width, width), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, fmt, quality=75, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()

def main():
    screens = sorted(glob.glob(os.path.join(ROOT, 'assets', 'screens', '*.png')))
    parts = ['<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">',
             '<title>Мафия: Мутации — концепты</title>',
             '<style>body{margin:0;background:#0a0f10;color:#dfe9e6;',
             'font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif}',
             '.wrap{max-width:1180px;margin:0 auto;padding:36px 20px 70px}',
             '.card{background:#101a1b;border:1px solid #1e2e2d;border-radius:16px;',
             'overflow:hidden;margin-bottom:26px}',
             '.card img{display:block;width:100%}',
             '.meta{padding:14px 16px}.t{font-weight:700;color:#e8f6f1;margin:0 0 4px}',
             '.fn{font-size:11px;color:#3f5654;font-family:monospace;margin:0}',
             'h1{color:#eaf5f1}h1 span{color:#43e08a}</style></head><body><div class="wrap">',
             '<h1>МАФИЯ: <span>МУТАЦИИ</span></h1>']
    for p in screens:
        name = os.path.basename(p)
        parts.append(f'<div class="card"><img src="data:image/jpeg;base64,{b64(p)}">'
                     f'<div class="meta"><p class="t">{TITLES.get(name, name)}</p>'
                     f'<p class="fn">{name}</p></div></div>')
    logo = os.path.join(ROOT, 'assets', 'logo', '25_logo_icon_1x1.png')
    if os.path.exists(logo):
        parts.append('<h1>Логотип 1:1</h1><div class="card">'
                     f'<img src="data:image/png;base64,{b64(logo, 520, "PNG")}" style="max-width:420px">'
                     '<div class="meta"><p class="t">25_logo_icon_1x1.png — 1024×1024</p></div></div>')
    parts.append('</div></body></html>')
    out = os.path.join(ROOT, 'preview.html')
    open(out, 'w', encoding='utf-8').write('\n'.join(parts))
    print('written', out)

if __name__ == '__main__':
    main()
