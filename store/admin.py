from django.contrib import admin
from .models import Category, Product, Order, OrderItem
# Register your models here.

class OrderItemInline(admin.TabularInline):
    model= OrderItem
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user','status','created_at','name','email','phone')
    list_filter = ('status', 'created_at')
    list_editable = ('status',)

    inlines = [OrderItemInline]


admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
admin.site.register(Product)
admin.site.register(Category)
