from datetime import datetime

def format_date(date_string):
    """Форматирование даты для красивого отображения"""
    if isinstance(date_string, str):
        try:
            date_obj = datetime.strptime(date_string, '%Y-%m-%d %H:%M:%S')
            return date_obj.strftime('%d.%m.%Y %H:%M')
        except ValueError:
            return date_string
    elif isinstance(date_string, datetime):
        return date_string.strftime('%d.%m.%Y %H:%M')
    return date_string

def truncate_text(text, max_length=100):
    """Обрезка текста до максимальной длины"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."