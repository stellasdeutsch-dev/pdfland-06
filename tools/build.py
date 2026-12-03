#!/usr/bin/env python3
"""Собирает index.html и blocks/*.html из tools/page.html: подставляет SVG-спрайт иконок и скрипт."""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
tpl = (root/'tools/page.html').read_text()
bars = [(0,20.6),(26.6,9.4),(53.2,15.4),(90,9.4),(113.2,12.9),(132,16.3),(158.6,10.3),(185.2,4.3),(210.9,20.6),(244.3,13.7),(264.1,10.3),(302.6,7.7),(316.4,10.3),(348.1,15.4),(369.5,20.6),(396.1,6)]
symbols = []
for f in sorted((root/'assets/icons').glob('icon-*.svg')):
    s = f.read_text().strip()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    attrs = re.search(r'<svg([^>]*)>', s).group(1)
    attrs = re.sub(r'\s(xmlns|viewBox)="[^"]*"', '', attrs)
    inner = re.sub(r'^<svg[^>]*>|</svg>$', '', s)
    symbols.append(f'<symbol id="{f.stem}" viewBox="{vb}"{attrs}>{inner}</symbol>')
symbols.append('<symbol id="barcode" viewBox="0 0 404 135">' + ''.join(f'<rect x="{x}" y="0" width="{w}" height="135" fill="currentColor"/>' for x,w in bars) + '</symbol>')
sprite = '<svg class="sprite" aria-hidden="true" focusable="false">' + ''.join(symbols) + '</svg>'
script = (root/'tools/page.js').read_text()
script = f'<script>\n{script}</script>'

def render(body, title, rootpath):
    return body.replace('{{SPRITE}}', sprite).replace('{{SCRIPT}}', script).replace('{{TITLE}}', title).replace('{{ROOT}}', rootpath)

(root/'index.html').write_text(render(tpl, 'Школа английского для детей — pdfland 06', ''))
head, rest = tpl.split('<!-- block:hero -->', 1)
tail = '{{SCRIPT}}\n</body>\n</html>\n'
names = {'hero':'Первый экран','about':'О преподавателе','advantages':'Преимущества','groups':'Группы учеников','pricing':'Варианты занятий','certificates':'Сертификаты и отзывы','gallery':'Фотогалерея','trial':'Пробное занятие','faq':'FAQ','contacts':'Контакты','footer':'Подвал','popup':'Попап заявки','menu':'Бургер-меню'}
for m in re.finditer(r'<!-- block:(\w+) -->(.*?)<!-- /block:\1 -->', tpl, re.S):
    name, body = m.group(1), m.group(2)
    cls = ' class="is-standalone"' if name in ('popup','menu') else ''
    page = head.replace('<body>', f'<body{cls}>') + body + '\n' + tail
    (root/'blocks'/f'{name}.html').write_text(render(page, f'{names[name]} — pdfland 06', '../'))
print('built', len(list((root/'blocks').glob('*.html'))), 'blocks')

# Страница 404 (корень для GitHub Pages: абсолютные пути, т.к. отдаётся на любом адресе) и её блок
e404 = (root/'tools/e404.tpl.html').read_text()
page404 = head + e404 + '\n' + tail
(root/'404.html').write_text(render(page404, 'Страница не найдена — pdfland 06', '/pdfland-06/'))
(root/'blocks/error404.html').write_text(render(page404, 'Страница 404 — pdfland 06', '../'))

# Витрина компонентов
icons = ''.join(f'<div><svg class="icon"><use href="#{f.stem}"/></svg>{f.stem}</div>' for f in sorted((root/'assets/icons').glob('icon-*.svg')))
comp = (root/'tools/components.tpl.html').read_text().replace('{{ICONS}}', icons)
(root/'components.html').write_text(render(comp, 'Компоненты — pdfland 06', ''))
print('built 404.html, blocks/error404.html, components.html')
