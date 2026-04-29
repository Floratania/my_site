from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Min, Max, Q, Prefetch
from django.core.mail import send_mail
from django.contrib import messages
from django.urls import reverse
from .models import Product, Category, Color, ProductVariant

def home(request, category_id=None):
    # 1. Параметри
    current_category = None 
    
    category_slug = request.GET.get('category')
    
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=current_category)
    else:
        products = Product.objects.all()
        
    selected_colors = request.GET.getlist('color')
    selected_widths = request.GET.getlist('width')
    selected_heights = request.GET.getlist('height')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    # 2. Базовий кверисет
    products = Product.objects.all()

    # 3. Фільтрація
    if category_id:
        current_category = get_object_or_404(Category, id=category_id)
        products = products.filter(category=current_category)

    if selected_widths:
        products = products.filter(width__in=selected_widths)
    if selected_heights:
        products = products.filter(height__in=selected_heights)
    
    # Фільтрація по ціні/кольору для вибору самих ПРОДУКТІВ
    if selected_colors:
        products = products.filter(variants__color__id__in=selected_colors)
    if min_price and min_price.isdigit():
        products = products.filter(variants__price__gte=min_price)
    if max_price and max_price.isdigit():
        products = products.filter(variants__price__lte=max_price)

    # 4. 🔥 МАГІЯ ДЛЯ МОДАЛКИ ТА КАРТОК
    # Створюємо два різних Prefetch:
    
    # Цей queryset буде для плитки (показує тільки обраний колір)
    filtered_variants_qs = ProductVariant.objects.all().prefetch_related('images', 'color')
    if selected_colors:
        filtered_variants_qs = filtered_variants_qs.filter(color__id__in=selected_colors)

    # Цей queryset ЗАВЖДИ тягне всі кольори (для модалки)
    all_variants_qs = ProductVariant.objects.all().prefetch_related('images', 'color')

    products = products.prefetch_related(
        # 'variants' тепер містить тільки відфільтровані кольори (для циклу в home.html)
        Prefetch('variants', queryset=filtered_variants_qs, to_attr='filtered_variants'),
        # 'all_variants' містить ВСІ кольори (для JSON-даних модалки)
        Prefetch('variants', queryset=all_variants_qs, to_attr='all_variants_data')
    ).distinct()

    # 5. Решта даних
    categories = Category.objects.all()
    active_colors = Color.objects.filter(productvariant__isnull=False).distinct()
    widths = Product.objects.values_list('width', flat=True).exclude(width__isnull=True).distinct().order_by('width')
    heights = Product.objects.values_list('height', flat=True).exclude(height__isnull=True).distinct().order_by('height')
    price_range = ProductVariant.objects.aggregate(min_p=Min('price'), max_p=Max('price'))

    return render(request, "home.html", {
        "products": products,
        "categories": categories,
        "active_colors": active_colors,
        "widths": widths,
        "heights": heights,
        "price_range": price_range,
        "current_category": current_category,
    })
    
    
    

def create_order(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        variant_id = request.POST.get('variant_id') 
        
        name = " ".join(request.POST.get('name', '').split())
        phone = "".join(request.POST.get('phone', '').split())
        comment = request.POST.get('comment', '').strip()
        
        try:
            product = Product.objects.get(id=product_id)
            selected_variant = None
            
            if variant_id:
                selected_variant = ProductVariant.objects.select_related('color').filter(id=variant_id).first()
            
            # Якщо варіант не знайдено, беремо перший доступний
            if not selected_variant:
                selected_variant = product.variants.first()
            
            display_price = selected_variant.price if selected_variant else "Su richiesta"
            color_name = selected_variant.color.name if selected_variant else "Non specificato"
            
            clean_product_name = " ".join(str(product.title).split())
            admin_path = reverse('admin:products_product_change', args=[product.id])
            admin_url = request.build_absolute_uri(admin_path)

            subject = f"Nuovo Ordine: {clean_product_name} (ID: {product.id})"
            
            message_body = f"""
Hai ricevuto un nuovo ordine dal sito!

DETTAGLI DEL CLIENTE:
---------------------------
Nome: {name}
Telefono: {phone}
Commento: {comment if comment else 'Nessun commento'}

DETTAGLI DEL PRODOTTO:
---------------------------
Nome: {product.title}
Colore scelto: {color_name}
Prezzo: {display_price} EUR

GESTIONE ORDINE (LINK ADMIN):
{admin_url}
            """

            send_mail(
                subject,
                message_body,
                'info.viknastyle@gmail.com', 
                ['nesca.tehnology@gmail.com'],      
                fail_silently=False,
            )
            
            messages.success(request, "Grazie! Il tuo ordine è stato inviato con successo.")
            
        except Product.DoesNotExist:
            messages.error(request, "Errore: Prodotto non trovato.")
        except Exception as e:
            print(f"DEBUG ERROR: {e}")
            messages.error(request, f"Errore nell'invio dell'ordine.")

        return redirect(request.META.get('HTTP_REFERER', '/'))