from django.urls import path
from tracker.views import IndexView, meal_list, meal_add, meal_item_add, daily_summary, weekly_stats, category_add, product_add

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('meals/', meal_list, name='meal_list'),
    path('meals/add/', meal_add, name='meal_add'),
    path('meals/<int:meal_id>/add-item/', meal_item_add, name='meal_item_add'),
    path('daily-summary/', daily_summary, name='daily_summary'),
    path('weekly-stats/', weekly_stats, name='weekly_stats'),
    path('categories/add/', category_add, name='category_add'),
    path('products/add/', product_add, name='product_add'),
]
