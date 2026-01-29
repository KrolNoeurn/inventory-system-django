from .models import Item
from django.db.models import F

def low_stock_context(request):
    """
    Context processor that provides low stock count to all templates.
    """
    if request.user.is_authenticated:
        low_stock_count = Item.objects.filter(current_stock__lte=F('min_stock')).count()
        return {'low_stock_count': low_stock_count}
    return {'low_stock_count': 0}
