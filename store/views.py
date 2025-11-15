from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.template.loader import render_to_string
from .models import Category, Product, Order, OrderItem


# ----------------------------
# Главная страница
# ----------------------------
def home(request):
    products = Product.objects.all()
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)

    context = {'products': products, 'query': query}
    return render(request, 'store/home.html', context)


# ----------------------------
# Детали продукта
# ----------------------------
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'store/product_detail.html', {'product': product})


# ----------------------------
# Корзина
# ----------------------------
def cart_page(request):
    cart = request.session.get('cart', {})

    # Считаем total_price для каждого товара
    for item in cart.values():
        item['total_price'] = float(item['price']) * item['quantity']

    # Итоговая сумма и количество товаров
    total_price = sum(item['total_price'] for item in cart.values())
    total_quantity = sum(item['quantity'] for item in cart.values())

    context = {
        'cart': cart,
        'total_price': total_price,
        'total_quantity': total_quantity
    }
    return render(request, 'store/cart.html', context)


def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    cart = request.session.get('cart', {})

    if slug in cart:
        cart[slug]['quantity'] += 1
    else:
        cart[slug] = {
            'name': product.name,
            'price': str(product.price),
            'quantity': 1
        }

    request.session['cart'] = cart
    messages.success(request, f"Товар {product.name} добавлен в корзину.")
    return redirect('cart')


def cart_increase(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        cart[slug]['quantity'] += 1
        request.session['cart'] = cart
    return redirect('cart')


def cart_decrease(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        cart[slug]['quantity'] -= 1
        if cart[slug]['quantity'] <= 0:
            del cart[slug]
        request.session['cart'] = cart
    return redirect('cart')


def cart_remove(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        del cart[slug]
        request.session['cart'] = cart
    return redirect('cart')

# ----------------------------
# Оформление заказа
# ----------------------------
@login_required
def checkout_page(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Ваша корзина пуста!")
        return redirect('cart')

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        comment = request.POST.get('comment')

        total_price = sum(float(item['price']) * item['quantity'] for item in cart.values())

        # Создание заказа
        order = Order.objects.create(
            user=request.user,
            total_price=total_price,
            name=name,
            email=email,
            address=address,
            phone=phone,
            comment=comment,
            status="Completed"  # Заказ сразу считается завершённым
        )

        # Элементы заказа
        for slug, item in cart.items():
            product = Product.objects.get(slug=slug)
            OrderItem.objects.create(
                order=order,
                product=product,
                price=float(item['price']),
                quantity=item['quantity']
            )

        # Отправка письма пользователю
        subject = f'Подтверждение заказа №{order.id}'
        message = render_to_string('store/email/order_confirmation.html', {'order': order, 'user': request.user})
        send_mail(subject, message, 'noreply@example.com', [order.email], fail_silently=False)

        # Уведомление администратору
        send_mail(f'Новый заказ №{order.id}',
                  f'Пользователь {request.user.username} оформил заказ №{order.id}.',
                  'noreply@example.com',
                  ['admin@example.com'], fail_silently=False)

        request.session['cart'] = {}
        request.session['last_order_id'] = order.id
        messages.success(request, f"Ваш заказ №{order.id} успешно оформлен!")
        return redirect('checkout_success')

    return render(request, 'store/checkout.html')


@login_required
def checkout_success(request):
    order_id = request.session.get('last_order_id')
    order = Order.objects.get(id=order_id) if order_id else None
    return render(request, 'store/checkout_success.html', {'order': order})


# ----------------------------
# Профиль пользователя
# ----------------------------
@login_required
def profile_page(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__product')
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    orders_data = {order: order.items.all() for order in orders}
    return render(request, 'store/profile.html', {
        'orders_data': orders_data,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES
    })


@login_required
def profile_increase(request, order_id, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order_id=order_id)
    if item.order.status != "Completed":
        item.quantity += 1
        item.save()
    return redirect('profile')


@login_required
def profile_decrease(request, order_id, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order_id=order_id)
    if item.order.status != "Completed":
        item.quantity -= 1
        if item.quantity <= 0:
            item.delete()
        else:
            item.save()
    return redirect('profile')


@login_required
def profile_remove(request, order_id, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order_id=order_id)
    if item.order.status != "Completed":
        item.delete()
    return redirect('profile')


# ----------------------------
# Авторизация и регистрация
# ----------------------------
def register_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Пароли не совпадают!")
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.error(request, "Такой пользователь уже существует!")
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password1)
        login(request, user)
        return redirect('home')

    return render(request, 'store/register.html')


def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, "Неверный логин или пароль!")
        return redirect('login')
    return render(request, 'store/login.html')


def logout_user(request):
    logout(request)
    return redirect('home')