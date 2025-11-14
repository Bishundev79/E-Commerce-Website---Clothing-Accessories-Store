"""
Order app signals
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, OrderStatusHistory


@receiver(post_save, sender=Order)
def create_order_status_history(sender, instance, created, **kwargs):
    """Create initial order status history when order is created"""
    if created:
        OrderStatusHistory.objects.create(
            order=instance,
            status='pending',
            changed_by=instance.user,
            notes='Order created'
        )
