from decimal import Decimal

from django.db.models import Sum
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.invoices.models import Invoice

from .models import Payment


def sync_invoice_from_payments(invoice_id) -> None:
    invoice = Invoice.objects.filter(pk=invoice_id).first()
    if not invoice:
        return

    paid = invoice.payments.aggregate(s=Sum('amount'))['s'] or Decimal('0')
    if invoice.status in ('cancelled', 'refunded'):
        Invoice.objects.filter(pk=invoice.pk).update(paid_amount=paid)
        return

    total = invoice.total or Decimal('0')
    today = timezone.now().date()
    new_status = invoice.status

    if invoice.status == 'draft' and paid > 0:
        new_status = 'partial'
    elif total > 0 and paid >= total:
        new_status = 'paid'
    elif paid > 0:
        new_status = 'partial'
    elif paid == 0 and invoice.status in ('partial', 'paid'):
        new_status = 'sent'

    if invoice.status == 'draft' and paid == 0:
        new_status = 'draft'

    if (
        new_status not in ('cancelled', 'refunded', 'draft', 'paid')
        and invoice.due_date
        and invoice.due_date < today
        and paid < total
    ):
        new_status = 'overdue'

    Invoice.objects.filter(pk=invoice.pk).update(paid_amount=paid, status=new_status)


@receiver(post_save, sender=Payment)
def payment_saved(sender, instance, **kwargs):
    sync_invoice_from_payments(instance.invoice_id)


@receiver(post_delete, sender=Payment)
def payment_deleted(sender, instance, **kwargs):
    sync_invoice_from_payments(instance.invoice_id)
