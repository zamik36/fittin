"""Seed initial data - categories and products

Revision ID: 002
Revises: 001
Create Date: 2024-09-29 12:01:00

"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime

revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Seed initial data."""
    
    categories = [
        {'id': 1, 'name': 'Шубы', 'slug': 'shuby', 'description': 'Роскошные меховые шубы', 'parent_id': None},
        {'id': 2, 'name': 'Норковые шубы', 'slug': 'norkovye-shuby', 'description': 'Элегантные шубы из норки', 'parent_id': 1},
        {'id': 3, 'name': 'Песцовые шубы', 'slug': 'pestsovye-shuby', 'description': 'Роскошные шубы из песца', 'parent_id': 1},
        {'id': 4, 'name': 'Соболиные шубы', 'slug': 'sobolinye-shuby', 'description': 'Премиальные шубы из соболя', 'parent_id': 1},
        {'id': 5, 'name': 'Жилеты', 'slug': 'zhilety', 'description': 'Меховые жилеты для любого сезона', 'parent_id': None},
        {'id': 6, 'name': 'Норковые жилеты', 'slug': 'norkovye-zhilety', 'description': 'Стильные норковые жилеты', 'parent_id': 5},
        {'id': 7, 'name': 'Аксессуары', 'slug': 'aksessuary', 'description': 'Меховые аксессуары', 'parent_id': None},
        {'id': 8, 'name': 'Шапки', 'slug': 'shapki', 'description': 'Меховые шапки', 'parent_id': 7},
        {'id': 9, 'name': 'Пальто', 'slug': 'palto', 'description': 'Меховые пальто', 'parent_id': None},
        {'id': 10, 'name': 'Шубы из лисы', 'slug': 'shuby-iz-lisy', 'description': 'Яркие шубы из лисы', 'parent_id': 1},
        {'id': 11, 'name': 'Жилеты из лисы', 'slug': 'zhilety-iz-lisy', 'description': 'Эффектные жилеты из лисы', 'parent_id': 5},
        {'id': 12, 'name': 'Варежки', 'slug': 'varezhki', 'description': 'Теплые меховые варежки', 'parent_id': 7},
    ]
    
    op.bulk_insert(
        sa.table('categories',
                 sa.column('id', sa.Integer),
                 sa.column('name', sa.String),
                 sa.column('slug', sa.String),
                 sa.column('description', sa.Text),
                 sa.column('parent_id', sa.Integer)),
        categories
    )
    
    products = [
        {'id': 1, 'name': 'Норковая шуба Classic Black', 'slug': 'norkovaya-shuba-classic-black', 'description': 'Элегантная норковая шуба классического черного цвета. Идеальный выбор для холодной зимы.', 'price': 250000, 'category_id': 2, 'stock_quantity': 5, 'is_active': True},
        {'id': 2, 'name': 'Норковая шуба Royal Brown', 'slug': 'norkovaya-shuba-royal-brown', 'description': 'Роскошная коричневая норковая шуба премиум качества. Ручная работа.', 'price': 320000, 'category_id': 2, 'stock_quantity': 3, 'is_active': True},
        {'id': 3, 'name': 'Норковая шуба Paris', 'slug': 'norkovaya-shuba-paris', 'description': 'Стильная укороченная норковая шуба в парижском стиле. Современный крой.', 'price': 180000, 'category_id': 2, 'stock_quantity': 8, 'is_active': True},
        {'id': 4, 'name': 'Норковая шуба Milano', 'slug': 'norkovaya-shuba-milano', 'description': 'Изысканная шуба из итальянской норки с капюшоном. Эксклюзивная модель.', 'price': 420000, 'category_id': 2, 'stock_quantity': 2, 'is_active': True},
        {'id': 101, 'name': 'Норковая шуба "Графит"', 'slug': 'norkovaya-shuba-graphite', 'description': 'Шуба глубокого графитового оттенка из скандинавской норки.', 'price': 285000, 'category_id': 2, 'stock_quantity': 6, 'is_active': True},
        {'id': 102, 'name': 'Норковая шуба "Сапфир"', 'slug': 'norkovaya-shuba-sapphire', 'description': 'Редкий голубой оттенок норки. Модель с английским воротником.', 'price': 350000, 'category_id': 2, 'stock_quantity': 4, 'is_active': True},
        {'id': 103, 'name': 'Норковая шуба "Пастель"', 'slug': 'norkovaya-shuba-pastel', 'description': 'Нежная шуба пастельного оттенка для романтичных натур.', 'price': 265000, 'category_id': 2, 'stock_quantity': 7, 'is_active': True},
        {'id': 104, 'name': 'Норковая шуба с капюшоном "Зимняя сказка"', 'slug': 'norkovaya-shuba-winter-tale', 'description': 'Длинная норковая шуба с объемным капюшоном.', 'price': 390000, 'category_id': 2, 'stock_quantity': 3, 'is_active': True},
        {'id': 105, 'name': 'Норковый полушубок "Автоледи"', 'slug': 'norkovyy-polushubok-auto-lady', 'description': 'Удобная короткая модель для женщин за рулем.', 'price': 160000, 'category_id': 2, 'stock_quantity': 10, 'is_active': True},
        {'id': 106, 'name': 'Норковая шуба "Крестовка"', 'slug': 'norkovaya-shuba-krestovka', 'description': 'Оригинальная модель из норки-крестовки с характерным рисунком.', 'price': 310000, 'category_id': 2, 'stock_quantity': 5, 'is_active': True},
        {'id': 107, 'name': 'Норковая шуба "Махагон"', 'slug': 'norkovaya-shuba-mahogany', 'description': 'Классическая модель в цвете "махагон".', 'price': 240000, 'category_id': 2, 'stock_quantity': 9, 'is_active': True},
        {'id': 108, 'name': 'Норковая шуба "Жемчуг"', 'slug': 'norkovaya-shuba-pearl', 'description': 'Светлая норковая шуба жемчужного оттенка.', 'price': 330000, 'category_id': 2, 'stock_quantity': 4, 'is_active': True},
        {'id': 109, 'name': 'Норковая шуба "Поперечка"', 'slug': 'norkovaya-shuba-poperechka', 'description': 'Модная шуба с поперечным расположением пластин.', 'price': 295000, 'category_id': 2, 'stock_quantity': 7, 'is_active': True},
        {'id': 110, 'name': 'Норковая шуба с рысью', 'slug': 'norkovaya-shuba-s-rysyu', 'description': 'Эксклюзивная модель с отделкой из меха рыси.', 'price': 550000, 'category_id': 2, 'stock_quantity': 2, 'is_active': True},
        {'id': 111, 'name': 'Норковая шуба "Блэкглама"', 'slug': 'norkovaya-shuba-blackglama', 'description': 'Легендарная черная норка Blackglama.', 'price': 480000, 'category_id': 2, 'stock_quantity': 3, 'is_active': True},
        {'id': 112, 'name': 'Норковая шуба "Орех"', 'slug': 'norkovaya-shuba-orekh', 'description': 'Теплая норковая шуба приятного орехового цвета.', 'price': 255000, 'category_id': 2, 'stock_quantity': 8, 'is_active': True},
        {'id': 113, 'name': 'Норковая шуба "Летучая мышь"', 'slug': 'norkovaya-shuba-letuchaya-mysh', 'description': 'Модель с рукавами "летучая мышь".', 'price': 315000, 'category_id': 2, 'stock_quantity': 5, 'is_active': True},
        {'id': 114, 'name': 'Норковая шуба "Шанель"', 'slug': 'norkovaya-shuba-chanel', 'description': 'Элегантная модель в стиле "Шанель" без воротника.', 'price': 275000, 'category_id': 2, 'stock_quantity': 6, 'is_active': True},
        {'id': 115, 'name': 'Норковая шуба "Фламинго"', 'slug': 'norkovaya-shuba-flamingo', 'description': 'Шуба нежного розового оттенка.', 'price': 340000, 'category_id': 2, 'stock_quantity': 3, 'is_active': True},
        {'id': 116, 'name': 'Норковая шуба "Ирис"', 'slug': 'norkovaya-shuba-iris', 'description': 'Норка редкого фиолетового оттенка.', 'price': 360000, 'category_id': 2, 'stock_quantity': 2, 'is_active': True},

        {'id': 5, 'name': 'Песцовая шуба Arctic White', 'slug': 'pestsovaya-shuba-arctic-white', 'description': 'Белоснежная шуба из арктического песца. Невероятная мягкость и тепло.', 'price': 450000, 'category_id': 3, 'stock_quantity': 2, 'is_active': True},
        {'id': 6, 'name': 'Песцовая шуба Silver Fox', 'slug': 'pestsovaya-shuba-silver-fox', 'description': 'Шуба из серебристого песца с уникальным переливом меха.', 'price': 520000, 'category_id': 3, 'stock_quantity': 1, 'is_active': True},
        {'id': 117, 'name': 'Песцовая шуба "Колотый лед"', 'slug': 'pestsovaya-shuba-kolotyy-led', 'description': 'Шуба из песца с эффектом "колотый лед".', 'price': 480000, 'category_id': 3, 'stock_quantity': 4, 'is_active': True},
        {'id': 118, 'name': 'Песцовая шуба-трансформер', 'slug': 'pestsovaya-shuba-transformer', 'description': 'Модель 4-в-1 с отстегивающимися рукавами и подолом.', 'price': 390000, 'category_id': 3, 'stock_quantity': 8, 'is_active': True},
        {'id': 119, 'name': 'Песцовая шуба "Электрик"', 'slug': 'pestsovaya-shuba-electric', 'description': 'Яркая синяя шуба из песца для смелых образов.', 'price': 410000, 'category_id': 3, 'stock_quantity': 3, 'is_active': True},
        {'id': 120, 'name': 'Песцовая шуба "Фуксия"', 'slug': 'pestsovaya-shuba-fuchsia', 'description': 'Насыщенный цвет фуксии для тех, кто в центре внимания.', 'price': 415000, 'category_id': 3, 'stock_quantity': 3, 'is_active': True},
        {'id': 121, 'name': 'Короткая песцовая шуба "Пудра"', 'slug': 'korotkaya-pestsovaya-shuba-pudra', 'description': 'Нежный полушубок пудрового оттенка.', 'price': 350000, 'category_id': 3, 'stock_quantity': 6, 'is_active': True},
        {'id': 122, 'name': 'Песцовая шуба "Изумруд"', 'slug': 'pestsovaya-shuba-emerald', 'description': 'Глубокий изумрудный цвет.', 'price': 430000, 'category_id': 3, 'stock_quantity': 2, 'is_active': True},
        {'id': 123, 'name': 'Песцовый бомбер', 'slug': 'pestsovyy-bomber', 'description': 'Спортивный шик - бомбер из меха песца.', 'price': 320000, 'category_id': 3, 'stock_quantity': 7, 'is_active': True},
        {'id': 124, 'name': 'Длинная песцовая шуба "Вуаль"', 'slug': 'dlinnaya-pestsovaya-shuba-vual', 'description': 'Длинная шуба из тонированного в серый песца.', 'price': 550000, 'category_id': 3, 'stock_quantity': 2, 'is_active': True},

        {'id': 7, 'name': 'Соболиная шуба Imperial', 'slug': 'sobolinaya-shuba-imperial', 'description': 'Роскошная шуба из баргузинского соболя. Вершина мехового искусства.', 'price': 1500000, 'category_id': 4, 'stock_quantity': 1, 'is_active': True},
        {'id': 125, 'name': 'Соболиный полушубок "Княгиня"', 'slug': 'sobolinyy-polushubok-knyaginya', 'description': 'Элегантный полушубок из соболя с воротником-стойкой.', 'price': 980000, 'category_id': 4, 'stock_quantity': 3, 'is_active': True},
        {'id': 126, 'name': 'Соболиная шуба "Тортор"', 'slug': 'sobolinaya-shuba-tortor', 'description': 'Соболь редкого светлого оттенка "тортор".', 'price': 1800000, 'category_id': 4, 'stock_quantity': 1, 'is_active': True},
        {'id': 127, 'name': 'Соболиный палантин', 'slug': 'sobolinyy-palantin', 'description': 'Роскошный палантин из баргузинского соболя.', 'price': 650000, 'category_id': 4, 'stock_quantity': 5, 'is_active': True},
        {'id': 128, 'name': 'Соболиная шуба с капюшоном', 'slug': 'sobolinaya-shuba-s-kapyushonom', 'description': 'Практичная и роскошная модель с капюшоном.', 'price': 1650000, 'category_id': 4, 'stock_quantity': 2, 'is_active': True},
        
        {'id': 129, 'name': 'Шуба из чернобурки "Полночь"', 'slug': 'shuba-iz-chernoburki-polnoch', 'description': 'Классическая шуба из черно-бурой лисы.', 'price': 180000, 'category_id': 10, 'stock_quantity': 7, 'is_active': True},
        {'id': 130, 'name': 'Шуба из рыжей лисы "Осень"', 'slug': 'shuba-iz-ryzhey-lisy-osen', 'description': 'Яркая шуба из огненно-рыжей лисы.', 'price': 165000, 'category_id': 10, 'stock_quantity': 9, 'is_active': True},
        {'id': 131, 'name': 'Полушубок из чернобурки', 'slug': 'polushubok-iz-chernoburki', 'description': 'Стильный полушубок для динамичной жизни.', 'price': 130000, 'category_id': 10, 'stock_quantity': 12, 'is_active': True},
        {'id': 132, 'name': 'Длинная шуба из лисы', 'slug': 'dlinnaya-shuba-iz-lisy', 'description': 'Роскошная длинная модель для особых выходов.', 'price': 250000, 'category_id': 10, 'stock_quantity': 4, 'is_active': True},
        {'id': 133, 'name': 'Шуба из платиновой лисы', 'slug': 'shuba-iz-platinovoy-lisy', 'description': 'Редкий платиновый оттенок меха лисы.', 'price': 280000, 'category_id': 10, 'stock_quantity': 3, 'is_active': True},
        {'id': 134, 'name': 'Шуба из снежной лисы', 'slug': 'shuba-iz-snezhnoy-lisy', 'description': 'Белоснежная шуба из финской снежной лисы.', 'price': 260000, 'category_id': 10, 'stock_quantity': 5, 'is_active': True},
        {'id': 135, 'name': 'Комбинированная шуба лиса-кожа', 'slug': 'kombinirovannaya-shuba-lisa-kozha', 'description': 'Модель со вставками из натуральной кожи.', 'price': 195000, 'category_id': 10, 'stock_quantity': 8, 'is_active': True},
        {'id': 136, 'name': 'Лисий бомбер', 'slug': 'lisiy-bomber', 'description': 'Молодежный бомбер из меха лисы.', 'price': 145000, 'category_id': 10, 'stock_quantity': 10, 'is_active': True},
        {'id': 137, 'name': 'Шуба из лисы "Shadow"', 'slug': 'shuba-iz-lisy-shadow', 'description': 'Лиса, тонированная в темно-серый цвет.', 'price': 185000, 'category_id': 10, 'stock_quantity': 6, 'is_active': True},
        {'id': 138, 'name': 'Шуба из крестовой лисы', 'slug': 'shuba-iz-krestovoy-lisy', 'description': 'Уникальный окрас крестовой лисы.', 'price': 290000, 'category_id': 10, 'stock_quantity': 2, 'is_active': True},

        {'id': 8, 'name': 'Меховой жилет Elegance', 'slug': 'mekhovoy-zhilet-elegance', 'description': 'Элегантный меховой жилет из норки. Идеален для демисезона.', 'price': 85000, 'category_id': 6, 'stock_quantity': 15, 'is_active': True},
        {'id': 9, 'name': 'Жилет из песца Luxury', 'slug': 'zhilet-iz-pestsa-luxury', 'description': 'Роскошный жилет из песца с оригинальной застежкой.', 'price': 120000, 'category_id': 6, 'stock_quantity': 7, 'is_active': True},
        {'id': 10, 'name': 'Норковый жилет Classic', 'slug': 'norkovyy-zhilet-classic', 'description': 'Классический норковый жилет универсального кроя.', 'price': 75000, 'category_id': 6, 'stock_quantity': 12, 'is_active': True},
        {'id': 139, 'name': 'Жилет из чернобурки', 'slug': 'zhilet-iz-chernoburki', 'description': 'Пушистый и теплый жилет из чернобурки.', 'price': 95000, 'category_id': 11, 'stock_quantity': 18, 'is_active': True},
        {'id': 140, 'name': 'Длинный жилет из лисы', 'slug': 'dlinnyy-zhilet-iz-lisy', 'description': 'Удлиненная модель жилета из рыжей лисы.', 'price': 110000, 'category_id': 11, 'stock_quantity': 10, 'is_active': True},
        {'id': 141, 'name': 'Норковый жилет с кожей', 'slug': 'norkovyy-zhilet-s-kozhey', 'description': 'Комбинированный жилет из норки и кожи.', 'price': 90000, 'category_id': 6, 'stock_quantity': 14, 'is_active': True},
        {'id': 142, 'name': 'Жилет из песца "Соты"', 'slug': 'zhilet-iz-pestsa-soty', 'description': 'Модель, сшитая по технологии "соты".', 'price': 130000, 'category_id': 6, 'stock_quantity': 8, 'is_active': True},
        {'id': 143, 'name': 'Жилет из соболя', 'slug': 'zhilet-iz-sobolya', 'description': 'Роскошный жилет из баргузинского соболя.', 'price': 450000, 'category_id': 5, 'stock_quantity': 4, 'is_active': True},
        {'id': 144, 'name': 'Жилет из лисы "Графит"', 'slug': 'zhilet-iz-lisy-graphite', 'description': 'Стильный жилет из лисы графитового цвета.', 'price': 98000, 'category_id': 11, 'stock_quantity': 11, 'is_active': True},
        {'id': 145, 'name': 'Жилет из норки "Пастель"', 'slug': 'zhilet-iz-norki-pastel', 'description': 'Нежный жилет пастельного оттенка.', 'price': 88000, 'category_id': 6, 'stock_quantity': 9, 'is_active': True},
        {'id': 146, 'name': 'Жилет из песца-трансформер', 'slug': 'zhilet-iz-pestsa-transformer', 'description': 'Модель с отстегивающимся низом.', 'price': 140000, 'category_id': 6, 'stock_quantity': 6, 'is_active': True},
        {'id': 147, 'name': 'Удлиненный норковый жилет', 'slug': 'udlinennyy-norkovyy-zhilet', 'description': 'Элегантная модель длиной до колена.', 'price': 150000, 'category_id': 6, 'stock_quantity': 7, 'is_active': True},
        {'id': 148, 'name': 'Белый жилет из лисы', 'slug': 'belyy-zhilet-iz-lisy', 'description': 'Эффектный белый жилет из снежной лисы.', 'price': 115000, 'category_id': 11, 'stock_quantity': 8, 'is_active': True},
        {'id': 149, 'name': 'Жилет из норки "Поперечка"', 'slug': 'zhilet-iz-norki-poperechka', 'description': 'Модный жилет с поперечным кроем.', 'price': 92000, 'category_id': 6, 'stock_quantity': 13, 'is_active': True},
        {'id': 150, 'name': 'Жилет из песца "Капучино"', 'slug': 'zhilet-iz-pestsa-cappuccino', 'description': 'Жилет приятного кофейного оттенка.', 'price': 125000, 'category_id': 6, 'stock_quantity': 9, 'is_active': True},

        {'id': 11, 'name': 'Меховое пальто Cashmere', 'slug': 'mekhovoe-palto-cashmere', 'description': 'Элегантное меховое пальто с отделкой из кашемира.', 'price': 195000, 'category_id': 9, 'stock_quantity': 6, 'is_active': True},
        {'id': 151, 'name': 'Пальто из стриженой норки', 'slug': 'palto-iz-strizhenoy-norki', 'description': 'Легкое и элегантное пальто из стриженой норки.', 'price': 220000, 'category_id': 9, 'stock_quantity': 8, 'is_active': True},
        {'id': 152, 'name': 'Пальто с норковым воротником', 'slug': 'palto-s-norkovym-vorotnikom', 'description': 'Кашемировое пальто с воротником из норки.', 'price': 150000, 'category_id': 9, 'stock_quantity': 12, 'is_active': True},
        {'id': 153, 'name': 'Двустороннее пальто с мехом', 'slug': 'dvustoronnee-palto-s-mekhom', 'description': 'Одна сторона - плащевая ткань, другая - мех.', 'price': 280000, 'category_id': 9, 'stock_quantity': 5, 'is_active': True},
        {'id': 154, 'name': 'Пальто из каракуля', 'slug': 'palto-iz-karakulya', 'description': 'Классическое пальто из каракуля с уникальным рисунком.', 'price': 170000, 'category_id': 9, 'stock_quantity': 7, 'is_active': True},
        {'id': 155, 'name': 'Пальто-халат с меховой отделкой', 'slug': 'palto-khalat-s-mekhovoy-otdelkoy', 'description': 'Модное пальто-халат с отделкой из песца.', 'price': 210000, 'category_id': 9, 'stock_quantity': 9, 'is_active': True},
        {'id': 156, 'name': 'Утепленное пальто с мехом лисы', 'slug': 'uteplennoe-palto-s-mekhom-lisy', 'description': 'Теплое зимнее пальто с капюшоном, отороченным лисой.', 'price': 185000, 'category_id': 9, 'stock_quantity': 10, 'is_active': True},
        {'id': 157, 'name': 'Пальто из меха рекса', 'slug': 'palto-iz-mekha-reksa', 'description': 'Бархатистый мех рекса в элегантном пальто.', 'price': 140000, 'category_id': 9, 'stock_quantity': 11, 'is_active': True},
        {'id': 158, 'name': 'Демисезонное меховое пальто', 'slug': 'demisezonnoe-mekhovoe-palto', 'description': 'Облегченное пальто из стриженого бобра.', 'price': 165000, 'category_id': 9, 'stock_quantity': 8, 'is_active': True},
        {'id': 159, 'name': 'Пальто с соболиным воротником', 'slug': 'palto-s-sobolinym-vorotnikom', 'description': 'Статусное кашемировое пальто с воротником из соболя.', 'price': 350000, 'category_id': 9, 'stock_quantity': 4, 'is_active': True},
        
        {'id': 160, 'name': 'Норковая шапка "Боярка"', 'slug': 'norkovaya-shapka-boyarka', 'description': 'Классическая модель шапки из норки.', 'price': 25000, 'category_id': 8, 'stock_quantity': 20, 'is_active': True},
        {'id': 161, 'name': 'Шапка-ушанка из песца', 'slug': 'shapka-ushanka-iz-pestsa', 'description': 'Теплая и стильная ушанка из песца.', 'price': 35000, 'category_id': 8, 'stock_quantity': 15, 'is_active': True},
        {'id': 162, 'name': 'Берет из норки', 'slug': 'beret-iz-norki', 'description': 'Элегантный вязаный берет из норки.', 'price': 18000, 'category_id': 8, 'stock_quantity': 25, 'is_active': True},
        {'id': 163, 'name': 'Шапка из чернобурки', 'slug': 'shapka-iz-chernoburki', 'description': 'Пушистая шапка из меха черно-бурой лисы.', 'price': 28000, 'category_id': 8, 'stock_quantity': 18, 'is_active': True},
        {'id': 164, 'name': 'Капор из норки', 'slug': 'kapor-iz-norki', 'description': 'Удобный и модный капор.', 'price': 32000, 'category_id': 8, 'stock_quantity': 12, 'is_active': True},
        {'id': 165, 'name': 'Шапка из соболя', 'slug': 'shapka-iz-sobolya', 'description': 'Роскошная шапка из баргузинского соболя.', 'price': 85000, 'category_id': 8, 'stock_quantity': 8, 'is_active': True},
        {'id': 166, 'name': 'Шапка "Сноп" из песца', 'slug': 'shapka-snop-iz-pestsa', 'description': 'Объемная модель "Сноп".', 'price': 38000, 'category_id': 8, 'stock_quantity': 11, 'is_active': True},
        {'id': 167, 'name': 'Мужская ушанка из волка', 'slug': 'muzhskaya-ushanka-iz-volka', 'description': 'Брутальная мужская ушанка из меха волка.', 'price': 45000, 'category_id': 8, 'stock_quantity': 10, 'is_active': True},
        {'id': 168, 'name': 'Шапка из рекса', 'slug': 'shapka-iz-reksa', 'description': 'Мягкая и доступная шапка из меха рекса.', 'price': 15000, 'category_id': 8, 'stock_quantity': 30, 'is_active': True},
        {'id': 169, 'name': 'Повязка на голову из норки', 'slug': 'povyazka-na-golovu-iz-norki', 'description': 'Стильная меховая повязка.', 'price': 12000, 'category_id': 8, 'stock_quantity': 40, 'is_active': True},
        {'id': 170, 'name': 'Шапка-бини из вязаной норки', 'slug': 'shapka-bini-iz-vyazanoy-norki', 'description': 'Современная модель бини.', 'price': 19000, 'category_id': 8, 'stock_quantity': 22, 'is_active': True},
        {'id': 171, 'name': 'Кубанка из каракуля', 'slug': 'kubanka-iz-karakulya', 'description': 'Традиционная кубанка из черного каракуля.', 'price': 26000, 'category_id': 8, 'stock_quantity': 14, 'is_active': True},
        {'id': 172, 'name': 'Шапка из рыжей лисы', 'slug': 'shapka-iz-ryzhey-lisy', 'description': 'Яркая и пушистая шапка.', 'price': 27000, 'category_id': 8, 'stock_quantity': 16, 'is_active': True},
        {'id': 173, 'name': 'Папаха из овчины', 'slug': 'papakha-iz-ovchiny', 'description': 'Мужская папаха из натуральной овчины.', 'price': 22000, 'category_id': 8, 'stock_quantity': 13, 'is_active': True},
        {'id': 174, 'name': 'Шапка с помпоном из песца', 'slug': 'shapka-s-pomponom-iz-pestsa', 'description': 'Вязаная шапка с большим помпоном из песца.', 'price': 16000, 'category_id': 8, 'stock_quantity': 35, 'is_active': True},
        
        {'id': 175, 'name': 'Варежки из норки', 'slug': 'varezhki-iz-norki', 'description': 'Теплые и элегантные варежки из норки.', 'price': 15000, 'category_id': 12, 'stock_quantity': 28, 'is_active': True},
        {'id': 176, 'name': 'Варежки из овчины', 'slug': 'varezhki-iz-ovchiny', 'description': 'Очень теплые варежки из натуральной овчины.', 'price': 8000, 'category_id': 12, 'stock_quantity': 50, 'is_active': True},
        {'id': 177, 'name': 'Варежки с отделкой из песца', 'slug': 'varezhki-s-otdelkoy-iz-pestsa', 'description': 'Замшевые варежки с опушкой из песца.', 'price': 12000, 'category_id': 12, 'stock_quantity': 33, 'is_active': True},
        {'id': 178, 'name': 'Длинные варежки из норки', 'slug': 'dlinnye-varezhki-iz-norki', 'description': 'Удлиненная модель варежек.', 'price': 18000, 'category_id': 12, 'stock_quantity': 21, 'is_active': True},
        {'id': 179, 'name': 'Комбинированные варежки кожа-мех', 'slug': 'kombinirovannye-varezhki-kozha-mekh', 'description': 'Практичные варежки с кожаной ладонью.', 'price': 14000, 'category_id': 12, 'stock_quantity': 40, 'is_active': True},
        {'id': 180, 'name': 'Варежки из рекса', 'slug': 'varezhki-iz-reksa', 'description': 'Мягкие и недорогие варежки из меха рекса.', 'price': 9000, 'category_id': 12, 'stock_quantity': 45, 'is_active': True},
        {'id': 181, 'name': 'Белые норковые варежки', 'slug': 'belye-norkovye-varezhki', 'description': 'Нарядные варежки из белой норки.', 'price': 16000, 'category_id': 12, 'stock_quantity': 19, 'is_active': True},
        {'id': 182, 'name': 'Мужские варежки из волка', 'slug': 'muzhskie-varezhki-iz-volka', 'description': 'Теплые мужские варежки на натуральном меху.', 'price': 17000, 'category_id': 12, 'stock_quantity': 24, 'is_active': True},
        {'id': 183, 'name': 'Варежки из лисы', 'slug': 'varezhki-iz-lisy', 'description': 'Яркие варежки из рыжей лисы.', 'price': 13000, 'category_id': 12, 'stock_quantity': 26, 'is_active': True},
        {'id': 184, 'name': 'Варежки из вязаной норки', 'slug': 'varezhki-iz-vyazanoy-norki', 'description': 'Легкие и эластичные варежки.', 'price': 11000, 'category_id': 12, 'stock_quantity': 38, 'is_active': True},

    ]
    
    op.bulk_insert(
        sa.table('products',
                 sa.column('id', sa.Integer),
                 sa.column('name', sa.String),
                 sa.column('slug', sa.String),
                 sa.column('description', sa.Text),
                 sa.column('price', sa.Numeric),
                 sa.column('category_id', sa.Integer),
                 sa.column('stock_quantity', sa.Integer),
                 sa.column('is_active', sa.Boolean)),
        products
    )
    
    characteristics = [
        {'product_id': 1, 'key': 'Размер', 'value': '42-48'}, {'product_id': 1, 'key': 'Длина', 'value': '90 см'},
        {'product_id': 2, 'key': 'Размер', 'value': '44-50'}, {'product_id': 2, 'key': 'Длина', 'value': '100 см'},
        {'product_id': 3, 'key': 'Размер', 'value': '40-46'}, {'product_id': 3, 'key': 'Длина', 'value': '70 см'},
        {'product_id': 4, 'key': 'Размер', 'value': '42-50'}, {'product_id': 4, 'key': 'Длина', 'value': '95 см'},
        {'product_id': 5, 'key': 'Размер', 'value': '44-52'}, {'product_id': 5, 'key': 'Длина', 'value': '105 см'},
        {'product_id': 6, 'key': 'Размер', 'value': '42-48'}, {'product_id': 6, 'key': 'Длина', 'value': '95 см'},
        {'product_id': 7, 'key': 'Размер', 'value': '44-48'}, {'product_id': 7, 'key': 'Длина', 'value': '110 см'},
        {'product_id': 8, 'key': 'Размер', 'value': '40-50'}, {'product_id': 8, 'key': 'Длина', 'value': '60 см'},
        {'product_id': 9, 'key': 'Размер', 'value': '42-48'}, {'product_id': 9, 'key': 'Длина', 'value': '65 см'},
        {'product_id': 10, 'key': 'Размер', 'value': '42-50'}, {'product_id': 10, 'key': 'Длина', 'value': '55 см'},
        {'product_id': 11, 'key': 'Размер', 'value': '42-50'}, {'product_id': 11, 'key': 'Длина', 'value': '85 см'},
    ]
    
    op.bulk_insert(
        sa.table('product_characteristics',
                 sa.column('product_id', sa.Integer),
                 sa.column('key', sa.String),
                 sa.column('value', sa.String)),
        characteristics
    )
    
    op.execute(
        """
        INSERT INTO users (email, username, hashed_password, first_name, last_name, is_active)
        VALUES (
            'test@example.com',
            'testuser',
            '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5yvNH0w8h7p0K',
            'Test',
            'User',
            true
        ) ON CONFLICT (email) DO NOTHING;
        """
    )
    
    op.execute(
        """
        INSERT INTO users (email, username, hashed_password, first_name, last_name, is_active, is_superuser)
        VALUES (
            'admin@furshop.ru',
            'admin',
            '$2b$12$KIXfQ8P.5VGZhN0zvMJ8vORVlQ8rQ8qJlXy7qXQx9kG0qXZqQvJ8m',
            'Admin',
            'User',
            true,
            true
        ) ON CONFLICT (email) DO NOTHING;
        """
    )


def downgrade() -> None:
    """Remove seed data."""
    op.execute("DELETE FROM product_characteristics")
    op.execute("DELETE FROM products")
    op.execute("DELETE FROM categories")
    op.execute("DELETE FROM users WHERE email IN ('test@example.com', 'admin@furshop.ru')")