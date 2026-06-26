from django.db import models


class Category(models.Model):
    """Категорії продуктів (наприклад: Молочні, М'ясні, Овочі)."""
    name = models.CharField(max_length=255, verbose_name="Назва категорії")

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"

    def __str__(self):
        return self.name


class Product(models.Model):
    """Продукти з КБЖУ на 100 грам."""
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE,
        verbose_name="Категорія", related_name="products"
    )
    name = models.CharField(max_length=255, verbose_name="Назва продукту")
    kcal_100g = models.IntegerField(verbose_name="Ккал (на 100г)")
    prot_100g = models.DecimalField(
        max_digits=6, decimal_places=2,
        verbose_name="Білки (на 100г)"
    )
    fat_100g = models.DecimalField(
        max_digits=6, decimal_places=2,
        verbose_name="Жири (на 100г)"
    )
    carb_100g = models.DecimalField(
        max_digits=6, decimal_places=2,
        verbose_name="Вуглеводи (на 100г)"
    )

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукти"

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Профіль користувача з цільовими показниками КБЖУ."""
    username = models.CharField(
        max_length=150, unique=True, verbose_name="Ім'я користувача"
    )
    target_kcal = models.IntegerField(
        default=2000, verbose_name="Ціль: Ккал"
    )
    target_protein = models.IntegerField(
        default=100, verbose_name="Ціль: Білки (г)"
    )
    target_fat = models.IntegerField(
        default=65, verbose_name="Ціль: Жири (г)"
    )

    class Meta:
        verbose_name = "Профіль користувача"
        verbose_name_plural = "Профілі користувачів"

    def __str__(self):
        return self.username


class MealLog(models.Model):
    """Запис прийому їжі (Сніданок, Обід, Вечеря, Перекус)."""
    MEAL_TYPES = [
        ('breakfast', 'Сніданок'),
        ('lunch', 'Обід'),
        ('dinner', 'Вечеря'),
        ('snack', 'Перекус'),
    ]

    user = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE,
        verbose_name="Користувач", related_name="meals"
    )
    created_date = models.DateField(
        verbose_name="Дата"
    )
    meal_type = models.CharField(
        max_length=20, choices=MEAL_TYPES,
        verbose_name="Тип прийому їжі"
    )

    class Meta:
        verbose_name = "Прийом їжі"
        verbose_name_plural = "Прийоми їжі"

    def __str__(self):
        return f"{self.user} — {self.get_meal_type_display()} ({self.created_date})"


class MealItem(models.Model):
    """Окрема порція продукту в межах прийому їжі."""
    meal_log = models.ForeignKey(
        MealLog, on_delete=models.CASCADE,
        verbose_name="Прийом їжі", related_name="items"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE,
        verbose_name="Продукт", related_name="meal_items"
    )
    weight_grams = models.IntegerField(
        verbose_name="Вага (грами)"
    )

    class Meta:
        verbose_name = "Порція"
        verbose_name_plural = "Порції"

    def __str__(self):
        return f"{self.product.name} — {self.weight_grams}г"
