import re
import json

def parse_receipt(text):
    data = {
        "products": [],
        "total_amount": 0.0,
        "date_time": "",
        "payment_method": ""
    }

    # 1. Извлекаем дату и время
    date_match = re.search(r'(\d{2}\.\d{2}\.\d{4}\s\d{2}:\d{2}:\d{2})', text)
    if date_match:
        data["date_time"] = date_match.group(1)

    # 2. Извлекаем метод оплаты
    if "Банковская карта" in text:
        data["payment_method"] = "Банковская карта"
    elif "Наличные" in text:
        data["payment_method"] = "Наличные"

    # 3. Извлекаем Итоговую сумму
    total_match = re.search(r'ИТОГО:\s+([\d\s,]+(?:\.\d{2})?)', text)
    if total_match:
        # Убираем пробелы и меняем запятую на точку для конвертации в число
        total_str = total_match.group(1).replace(" ", "").replace(",", ".")
        data["total_amount"] = float(total_str)

    # 4. Извлекаем товары и цены
    # Логика: ищем строки с "количество x цена", а название берем из строки выше
    lines = text.split('\n')
    for i, line in enumerate(lines):
        # Ищем строку вида "2,000 x 154,00"
        match = re.search(r'(\d+[\d\s,.]*)\s+x\s+([\d\s,.]+)', line)
        if match:
            # Название товара обычно на 1 или 2 строки выше (из-за нумерации)
            product_name = lines[i-1].strip()
            # Если в строке выше просто номер (напр. "1."), берем строку еще выше или очищаем текущую
            product_name = re.sub(r'^\d+\.\s*', '', product_name)
            
            price_per_unit = match.group(2).replace(" ", "").replace(",", ".")
            quantity = match.group(1).replace(" ", "").replace(",", ".")
            
            # Находим стоимость позиции (она идет следующей строкой после "Стоимость")
            # Но проще взять из текста после строки с 'x'
            total_price_match = re.search(r'([\d\s,.]+)', lines[i+1])
            total_item_price = total_price_match.group(1).replace(" ", "").replace(",", ".") if total_price_match else "0"

            data["products"].append({
                "name": product_name,
                "quantity": float(quantity),
                "price_per_unit": float(price_per_unit),
                "total_item_price": float(total_item_price)
            })

    return data

# Чтение файла (предположим, raw.txt лежит в той же папке)
try:
    with open('raw.txt', 'r', encoding='utf-8') as f:
        receipt_content = f.read()
    
    parsed_result = parse_receipt(receipt_content)
    
    # Вывод в формате JSON
    print(json.dumps(parsed_result, indent=4, ensure_ascii=False))

except FileNotFoundError:
    print("Ошибка: Файл raw.txt не найден.")