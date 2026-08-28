from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)

    # Product কিনতে আমাদের খরচ
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    # Customer-এর কাছে selling price
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Sale(models.Model):

    PAYMENT_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('Mobile Banking', 'Mobile Banking'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    sale_date = models.DateTimeField(auto_now_add=True)

    payment_method = models.CharField(
        max_length=30,
        choices=PAYMENT_CHOICES
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    total_profit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return f"Sale #{self.id}"


class SaleItem(models.Model):

    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unit_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    def subtotal(self):
        return self.quantity * self.unit_price

    def profit(self):
        return (
            self.unit_price - self.unit_cost
        ) * self.quantity

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"