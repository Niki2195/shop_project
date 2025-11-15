from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User

# ----------------------------
# Категории
# ----------------------------
class Category(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    slug = models.SlugField(unique=True, null=True)
    description = models.TextField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

# ----------------------------
# Товары
# ----------------------------
class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# ----------------------------
# Заказы
# ----------------------------
class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'В ожидании'),
        ('Processing','В обработке'),
        ('Shipped', 'Отправлен'),
        ('Completed', 'Завершен')
    ]


    user = models.ForeignKey(User, on_delete=models.CASCADE,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True,blank=True,null=True)
    status = models.CharField(
        max_length=50, 
        default='Pending',
        blank=True,
        null=True,
        choices= STATUS_CHOICES
        )
    total_price = models.DecimalField(max_digits=10, decimal_places=2,blank=True,null=True)
    name = models.CharField(max_length=100,blank=True,null=True)
    email = models.EmailField(blank=True,null=True)
    address = models.CharField(max_length=255,blank=True,null=True)
    phone = models.CharField(max_length=20,blank=True,null=True)
    comment = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Заказ {self.id} от {self.user.username}"

# ----------------------------
# Элементы заказа
# ----------------------------
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.FloatField()
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total_price(self):
        return self.price * self.quantity