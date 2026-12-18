# Концентрат природы — интернет-магазин

Сайт магазина сыродавленных масел, гхи, каш, клетчатки, семян и суперфудов. Django + PostgreSQL.
ТЗ: https://claude.ai/artifact/SeZckduiLSd4aXy1rMhpKB

## Запуск локально
```
pip install -r requirements.txt
python manage.py migrate
python manage.py load_catalog      # каталог и наборы из прайса
python manage.py setup_roles       # роли: Менеджер, Контент-менеджер (Владелец = суперпользователь)
python manage.py createsuperuser
python manage.py runserver         # админка: /admin/
pytest
```

## Статус этапов (раздел 15 ТЗ)
- [x] Этап 3 (часть): модели каталога, наборы, админка, импорт/экспорт CSV/Excel, роли, загрузка прайса
- [x] Массовое изменение цен (действие «Изменить цены…» в админке)
- [x] Витрина: каталог, карточка, наборы, поиск, сравнение, sitemap.xml, robots.txt, разметка Product
- [ ] Корзина, ЮKassa, СДЭК, самовывоз, промокоды
- [ ] SEO, блог, страницы, YML-фид
- [ ] Запуск
