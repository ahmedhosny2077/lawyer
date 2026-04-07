from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import InvoiceItem, recalculate_invoice_totals


@receiver(post_delete, sender=InvoiceItem)
def invoice_item_deleted(sender, instance, **kwargs):
    recalculate_invoice_totals(instance.invoice)
