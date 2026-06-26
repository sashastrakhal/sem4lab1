from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView

from tracker.models import Category, Product, UserProfile, MealLog, MealItem


def _get_or_create_user():
    user, _ = UserProfile.objects.get_or_create(
        username='default',
        defaults={'target_kcal': 2000, 'target_protein': 100, 'target_fat': 65}
    )
    return user


class IndexView(TemplateView):
    template_name = 'index.html'


def meal_list(request):
    user = _get_or_create_user()
    meals = MealLog.objects.filter(user=user).order_by('-created_date', '-pk')
    return render(request, 'meal_list.html', {'meals': meals})


def meal_add(request):
    user = _get_or_create_user()
    if request.method == 'POST':
        meal_type = request.POST.get('meal_type')
        meal_date = request.POST.get('date', date.today())
        MealLog.objects.create(user=user, meal_type=meal_type, created_date=meal_date)
        return redirect('meal_list')
    return render(request, 'meal_form.html', {'today': date.today()})


def meal_item_add(request, meal_id):
    meal_log = get_object_or_404(MealLog, pk=meal_id)
    if request.method == 'POST':
        product_id = request.POST.get('product')
        weight = int(request.POST.get('weight', 0))
        product = get_object_or_404(Product, pk=product_id)
        if weight > 0:
            MealItem.objects.create(meal_log=meal_log, product=product, weight_grams=weight)
        return redirect('meal_list')
    products = Product.objects.select_related('category').all()
    return render(request, 'meal_item_form.html', {'meal_log': meal_log, 'products': products})


def daily_summary(request):
    user = _get_or_create_user()
    day = request.GET.get('date', date.today())
    if isinstance(day, str):
        day = date.fromisoformat(day)
    meals = MealLog.objects.filter(user=user, created_date=day)
    items = MealItem.objects.filter(meal_log__in=meals).select_related('product')
    total_kcal = sum(i.product.kcal_100g * i.weight_grams / 100 for i in items)
    total_prot = sum(float(i.product.prot_100g) * i.weight_grams / 100 for i in items)
    total_fat = sum(float(i.product.fat_100g) * i.weight_grams / 100 for i in items)
    total_carb = sum(float(i.product.carb_100g) * i.weight_grams / 100 for i in items)

    return render(request, 'daily_summary.html', {
        'day': day,
        'meals': meals,
        'total_kcal': round(total_kcal, 1),
        'total_prot': round(total_prot, 1),
        'total_fat': round(total_fat, 1),
        'total_carb': round(total_carb, 1),
        'target_kcal': user.target_kcal,
        'target_protein': user.target_protein,
        'target_fat': user.target_fat,
    })


def weekly_stats(request):
    user = _get_or_create_user()
    today = date.today()
    week_ago = today - timedelta(days=6)
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]

    day_data = []
    for d in days:
        meals = MealLog.objects.filter(user=user, created_date=d)
        items = MealItem.objects.filter(meal_log__in=meals).select_related('product')
        total_kcal = sum(i.product.kcal_100g * i.weight_grams / 100 for i in items)
        total_prot = sum(float(i.product.prot_100g) * i.weight_grams / 100 for i in items)
        total_fat = sum(float(i.product.fat_100g) * i.weight_grams / 100 for i in items)
        total_carb = sum(float(i.product.carb_100g) * i.weight_grams / 100 for i in items)
        day_data.append({
            'date': d,
            'kcal': round(total_kcal, 1),
            'prot': round(total_prot, 1),
            'fat': round(total_fat, 1),
            'carb': round(total_carb, 1),
        })

    return render(request, 'weekly_stats.html', {
        'day_data': day_data,
        'target_kcal': user.target_kcal,
    })


def category_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Category.objects.create(name=name)
            return redirect('product_add')
    return render(request, 'category_form.html')


def product_add(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        category_id = request.POST.get('category')
        name = request.POST.get('name')
        kcal = request.POST.get('kcal_100g')
        prot = request.POST.get('prot_100g')
        fat = request.POST.get('fat_100g')
        carb = request.POST.get('carb_100g')
        if all([category_id, name, kcal, prot, fat, carb]):
            Product.objects.create(
                category_id=category_id,
                name=name,
                kcal_100g=int(kcal),
                prot_100g=prot,
                fat_100g=fat,
                carb_100g=carb,
            )
            return redirect('product_add')
    return render(request, 'product_form.html', {'categories': categories})
