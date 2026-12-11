from django import template
register = template.Library()
@register.filter
def rupiah(value):
    try:
        angka = int(value or 0)
    except (TypeError, ValueError):
        angka = 0
    return f"{angka:,}".replace(',', '.')
