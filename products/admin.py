from django.contrib import admin
import nested_admin  # Імпортуємо бібліотеку
from .models import Category, Color, Product, ProductVariant, ProductImage

# 1. Фото (найглибший рівень)
class ProductImageInline(nested_admin.NestedTabularInline):
    model = ProductImage
    extra = 1
    fk_name = 'variant'

# 2. Варіанти, які містять у собі Фото
class ProductVariantInline(nested_admin.NestedStackedInline):
    model = ProductVariant
    extra = 1
    inlines = [ProductImageInline]  # 🔥 Оце додасть фото всередину варіанту
    fields = ('color', 'price')

# 3. Головний клас продукту
@admin.register(Product)
class ProductAdmin(nested_admin.NestedModelAdmin):
    list_display = ('title', 'category')
    inlines = [ProductVariantInline]

# Решта моделей
admin.site.register(Category)
admin.site.register(Color)