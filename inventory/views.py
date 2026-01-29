from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, F
from django.utils import timezone
from .models import Item, Category, Transaction, Purchase, StockCount, Supplier

from django.contrib import messages

@login_required
def add_item(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name')
        sku = request.POST.get('sku')
        category_id = request.POST.get('category')
        unit = request.POST.get('unit')
        min_stock = request.POST.get('min_stock', 0)
        current_stock = request.POST.get('current_stock', 0)
        
        category = get_object_or_404(Category, id=category_id)
        
        Item.objects.create(
            name=name,
            sku=sku,
            category=category,
            unit=unit,
            min_stock=min_stock,
            current_stock=current_stock
        )
        messages.success(request, f"Successfully created item: {name}")
        return redirect('item_list')
        
    return render(request, 'inventory/item_form.html', {'categories': categories, 'title': 'Add New Item'})

class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'


@login_required
def dashboard(request):
    total_items = Item.objects.count()
    total_stock = Item.objects.aggregate(total=Sum('current_stock'))['total'] or 0
    recent_transactions = Transaction.objects.order_by('-date')[:5]
    low_stock_items = Item.objects.filter(current_stock__lte=F('min_stock'))
    
    context = {
        'total_items': total_items,
        'total_stock': total_stock,
        'recent_transactions': recent_transactions,
        'low_stock_items': low_stock_items,
    }
    return render(request, 'inventory/dashboard.html', context)

@login_required
def item_list(request):
    query = request.GET.get('q')
    if query:
        items = Item.objects.filter(
            name__icontains=query
        ) | Item.objects.filter(
            sku__icontains=query
        )
    else:
        items = Item.objects.all()
    return render(request, 'inventory/item_list.html', {'items': items, 'query': query})

@login_required
def stock_in(request):
    if request.method == 'POST':
        item_id = request.POST.get('item')
        quantity = int(request.POST.get('quantity'))
        reference = request.POST.get('reference')
        remarks = request.POST.get('remarks')
        
        item = get_object_or_404(Item, id=item_id)
        Transaction.objects.create(
            item=item,
            quantity=quantity,
            type='IN',
            reference=reference,
            remarks=remarks
        )
        item.current_stock += quantity
        item.save()
        messages.success(request, f"Successfully added {quantity} to {item.name}")
        return redirect('dashboard')
    
    items = Item.objects.all()
    return render(request, 'inventory/stock_form.html', {'items': items, 'type': 'IN'})

@login_required
def stock_out(request):
    if request.method == 'POST':
        item_id = request.POST.get('item')
        quantity = int(request.POST.get('quantity'))
        reference = request.POST.get('reference')
        remarks = request.POST.get('remarks')
        
        item = get_object_or_404(Item, id=item_id)
        if item.current_stock < quantity:
            messages.error(request, f"Insufficient stock for {item.name}")
            return redirect('stock_out')
            
        Transaction.objects.create(
            item=item,
            quantity=quantity,
            type='OUT',
            reference=reference,
            remarks=remarks
        )
        item.current_stock -= quantity
        item.save()
        messages.success(request, f"Successfully removed {quantity} from {item.name}")
        return redirect('dashboard')
    
    items = Item.objects.all()
    return render(request, 'inventory/stock_form.html', {'items': items, 'type': 'OUT'})

@login_required
def purchase_in(request):
    if request.method == 'POST':
        item_id = request.POST.get('item')
        quantity = int(request.POST.get('quantity'))
        supplier_id = request.POST.get('supplier')
        amount = float(request.POST.get('amount'))
        
        item = get_object_or_404(Item, id=item_id)
        supplier = get_object_or_404(Supplier, id=supplier_id) if supplier_id else None
        
        Purchase.objects.create(
            type='IN',
            item=item,
            quantity=quantity,
            supplier=supplier,
            supplier_customer=supplier.name if supplier else '',
            total_amount=amount
        )
        # Assuming purchase in also increases stock
        item.current_stock += quantity
        item.save()
        supplier_name = supplier.name if supplier else 'Unknown'
        Transaction.objects.create(item=item, quantity=quantity, type='IN', reference=f"Purchase from {supplier_name}")
        
        messages.success(request, f"Purchase In recorded for {item.name}")
        return redirect('dashboard')
    
    items = Item.objects.all()
    suppliers = Supplier.objects.all()
    return render(request, 'inventory/purchase_form.html', {'items': items, 'suppliers': suppliers, 'type': 'IN'})

@login_required
def edit_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        item.name = request.POST.get('name')
        item.sku = request.POST.get('sku')
        category_id = request.POST.get('category')
        item.unit = request.POST.get('unit')
        item.min_stock = request.POST.get('min_stock')
        item.current_stock = request.POST.get('current_stock')
        
        item.category = get_object_or_404(Category, id=category_id)
        item.save()
        
        messages.success(request, f"Successfully updated item: {item.name}")
        return redirect('item_list')
    
    return render(request, 'inventory/item_form.html', {
        'item': item, 
        'categories': categories, 
        'title': 'Edit Item', 
        'is_edit': True
    })

@login_required
def delete_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        item_name = item.name
        item.delete()
        messages.success(request, f"Successfully deleted item: {item_name}")
        return redirect('item_list')
    return render(request, 'inventory/item_confirm_delete.html', {'item': item})

# Supplier CRUD Views
@login_required
def supplier_list(request):
    query = request.GET.get('q')
    if query:
        suppliers = Supplier.objects.filter(
            name__icontains=query
        ) | Supplier.objects.filter(
            contact_person__icontains=query
        ) | Supplier.objects.filter(
            email__icontains=query
        )
        suppliers = suppliers.order_by('name')
    else:
        suppliers = Supplier.objects.all().order_by('name')
    return render(request, 'inventory/supplier_list.html', {'suppliers': suppliers, 'query': query})

@login_required
def add_supplier(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        contact_person = request.POST.get('contact_person', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        Supplier.objects.create(
            name=name,
            contact_person=contact_person,
            email=email,
            phone=phone,
            address=address
        )
        messages.success(request, f"Successfully created supplier: {name}")
        return redirect('supplier_list')
    
    return render(request, 'inventory/supplier_form.html', {'title': 'Add Supplier'})

@login_required
def edit_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)
    if request.method == 'POST':
        supplier.name = request.POST.get('name')
        supplier.contact_person = request.POST.get('contact_person', '')
        supplier.email = request.POST.get('email', '')
        supplier.phone = request.POST.get('phone', '')
        supplier.address = request.POST.get('address', '')
        supplier.save()
        messages.success(request, f"Successfully updated supplier: {supplier.name}")
        return redirect('supplier_list')
    
    return render(request, 'inventory/supplier_form.html', {'title': 'Edit Supplier', 'supplier': supplier, 'is_edit': True})

@login_required
def delete_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)
    if request.method == 'POST':
        supplier_name = supplier.name
        supplier.delete()
        messages.success(request, f"Successfully deleted supplier: {supplier_name}")
        return redirect('supplier_list')
    return render(request, 'inventory/supplier_confirm_delete.html', {'supplier': supplier})

@login_required
def transaction_list(request):
    query = request.GET.get('q')
    if query:
        transactions = Transaction.objects.filter(
            item__name__icontains=query
        ) | Transaction.objects.filter(
            item__sku__icontains=query
        ) | Transaction.objects.filter(
            reference__icontains=query
        ) | Transaction.objects.filter(
            remarks__icontains=query
        )
        transactions = transactions.order_by('-date')
    else:
        transactions = Transaction.objects.all().order_by('-date')
        
    return render(request, 'inventory/transaction_list.html', {'transactions': transactions, 'query': query})

@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    original_quantity = transaction.quantity
    original_type = transaction.type
    original_item = transaction.item

    if request.method == 'POST':
        transaction.quantity = int(request.POST.get('quantity'))
        transaction.reference = request.POST.get('reference')
        transaction.remarks = request.POST.get('remarks')
        # Note: Changing item or type is complex due to stock recalculation, 
        # for simplicity let's only allow editing details that don't break integrity easily
        # or handle stock adjustment logic:
        
        # Revert original stock change
        if original_type == 'IN':
            original_item.current_stock -= original_quantity
        else:
            original_item.current_stock += original_quantity
        original_item.save()

        # Apply new stock change
        item_id = request.POST.get('item')
        new_item = get_object_or_404(Item, id=item_id)
        transaction.item = new_item
        
        # We don't allow changing type in this simple view to avoid confusion, 
        # but if we did, we'd handle it here.
        # Assuming type stays same for this basic edit.
        
        if transaction.type == 'IN':
            new_item.current_stock += transaction.quantity
        else:
            # Check stock for OUT
            if new_item.current_stock < transaction.quantity:
                # Revert to original text if failed? 
                # For now just fail unsafe:
                messages.error(request, "Insufficient stock for this edit.")
                # Restore original for safety
                original_item.current_stock += original_quantity if original_type == 'IN' else -original_quantity
                original_item.save()
                return redirect('edit_transaction', pk=pk)
            
            new_item.current_stock -= transaction.quantity
            
        new_item.save()
        transaction.save()
        
        messages.success(request, "Transaction updated successfully.")
        return redirect('transaction_list')
        
    items = Item.objects.all()
    return render(request, 'inventory/transaction_edit.html', {'transaction': transaction, 'items': items})

@login_required
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        # Revert stock
        if transaction.type == 'IN':
            transaction.item.current_stock -= transaction.quantity
        else:
            transaction.item.current_stock += transaction.quantity
        transaction.item.save()
        
        transaction.delete()
        messages.success(request, "Transaction deleted and stock reverted.")
        return redirect('transaction_list')
    return render(request, 'inventory/transaction_confirm_delete.html', {'transaction': transaction})


@login_required
def purchase_list(request):
    query = request.GET.get('q')
    if query:
        purchases = Purchase.objects.filter(
            item__name__icontains=query
        ) | Purchase.objects.filter(
            item__sku__icontains=query
        ) | Purchase.objects.filter(
            supplier__name__icontains=query
        ) | Purchase.objects.filter(
            supplier_customer__icontains=query
        )
        purchases = purchases.order_by('-date')
    else:
        purchases = Purchase.objects.all().order_by('-date')
    return render(request, 'inventory/purchase_list.html', {'purchases': purchases, 'query': query})

@login_required
def edit_purchase(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)
    original_quantity = purchase.quantity
    original_type = purchase.type # IN or OUT
    
    if request.method == 'POST':
        new_quantity = int(request.POST.get('quantity'))
        purchase.supplier_id = request.POST.get('supplier')
        purchase.total_amount = float(request.POST.get('amount'))
        
        # Adjust stock
        item = purchase.item
        # Revert old
        if original_type == 'IN':
            item.current_stock -= original_quantity
        else: # OUT (Return)
            item.current_stock += original_quantity
            
        # Apply new
        if original_type == 'IN':
             item.current_stock += new_quantity
        else: # OUT
             if item.current_stock < new_quantity:
                 messages.error(request, "Insufficient stock for this update.")
                 # revert revert
                 if original_type == 'IN': item.current_stock += original_quantity
                 else: item.current_stock -= original_quantity
                 item.save()
                 return redirect('edit_purchase', pk=pk)
             item.current_stock -= new_quantity
             
        item.save()
        
        purchase.quantity = new_quantity
        purchase.save()
        messages.success(request, "Purchase record updated.")
        return redirect('purchase_list')

    suppliers = Supplier.objects.all()
    return render(request, 'inventory/purchase_edit.html', {'purchase': purchase, 'suppliers': suppliers})

@login_required
def delete_purchase(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)
    if request.method == 'POST':
        # Revert stock
        if purchase.type == 'IN':
            purchase.item.current_stock -= purchase.quantity
        else: # OUT
            purchase.item.current_stock += purchase.quantity
        purchase.item.save()
        
        purchase.delete()
        messages.success(request, "Purchase deleted and stock reverted.")
        return redirect('purchase_list')
    return render(request, 'inventory/purchase_confirm_delete.html', {'purchase': purchase})

@login_required
def return_to_supplier(request):
    if request.method == 'POST':
        item_id = request.POST.get('item')
        quantity = int(request.POST.get('quantity'))
        supplier_id = request.POST.get('supplier')
        amount = float(request.POST.get('amount')) # Refund amount maybe?
        remarks = request.POST.get('remarks')
        
        item = get_object_or_404(Item, id=item_id)
        supplier = get_object_or_404(Supplier, id=supplier_id) if supplier_id else None
        
        if item.current_stock < quantity:
            messages.error(request, f"Insufficient stock to return {quantity} {item.unit}")
            return redirect('return_to_supplier')
            
        # Create Purchase 'OUT' record
        Purchase.objects.create(
            type='OUT',
            item=item,
            quantity=quantity,
            supplier=supplier,
            supplier_customer=supplier.name if supplier else 'Unknown',
            total_amount=amount # Refunded amount
        )
        
        # Create Transaction 'OUT'
        Transaction.objects.create(
            item=item,
            quantity=quantity,
            type='OUT',
            reference=f"Return to {supplier.name if supplier else 'Supplier'}",
            remarks=remarks
        )
        
        item.current_stock -= quantity
        item.save()
        
        messages.success(request, f"Successfully returned {quantity} {item.name} to supplier.")
        return redirect('purchase_list')
        
    items = Item.objects.all()
    suppliers = Supplier.objects.all()
    return render(request, 'inventory/return_supplier_form.html', {'items': items, 'suppliers': suppliers})
