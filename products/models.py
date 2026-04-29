from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=255, verbose_name="Category Name")
    image = models.ImageField(upload_to="categories/", null=True, blank=True, verbose_name="Image")

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('category_detail', kwargs={'category_id': self.pk})


class Color(models.Model):
    name = models.CharField(max_length=100, verbose_name="Color Name")
    image = models.ImageField(upload_to="colors/", null=True, blank=True, verbose_name="Color Sample")

    class Meta:
        verbose_name = "Color"
        verbose_name_plural = "Colors"

    def __str__(self):
        return self.name


class Product(models.Model):
    title = models.CharField(max_length=255, verbose_name="Product Title")
    description = models.TextField(blank=True, verbose_name="Description")
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name="products", 
        verbose_name="Category"
    )
    
    width = models.IntegerField(null=True, blank=True, verbose_name="Width")
    height = models.IntegerField(null=True, blank=True, verbose_name="Height")

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def __str__(self):
        return self.title


class ProductVariant(models.Model):
    """Model for specific color and price of a product"""
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name="variants", 
        verbose_name="Product"
    )
    color = models.ForeignKey(Color, on_delete=models.CASCADE, verbose_name="Color")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Price for this color")

    class Meta:
        verbose_name = "Product Variant"
        verbose_name_plural = "Product Variants"

    def __str__(self):
        return f"{self.product.title} - {self.color.name}"


class ProductImage(models.Model):
    """Model for multiple photos per each product variant (color)"""
    variant = models.ForeignKey(
        ProductVariant, 
        on_delete=models.CASCADE, 
        related_name="images", 
        verbose_name="Variant (Color)"
    )
    image = models.ImageField(upload_to="products/gallery/", verbose_name="Photo")
    is_main = models.BooleanField(default=False, verbose_name="Main Photo for Variant")

    class Meta:
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"