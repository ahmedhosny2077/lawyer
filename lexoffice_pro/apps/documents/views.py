from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from apps.accounts.mixins import ModulePermissionMixin
from apps.cases.models import Case
from apps.clients.models import Client

from .forms import DocumentForm
from .models import Document


class DocumentListView(LoginRequiredMixin, ModulePermissionMixin, ListView):
    module_code = 'documents'
    required_action = 'view'
    model = Document
    template_name = 'documents/list.html'
    context_object_name = 'documents'
    paginate_by = 20

    def get_queryset(self):
        qs = Document.objects.select_related('case', 'client', 'uploaded_by').order_by('-created_at')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(description__icontains=q)
            )
        doc_type = self.request.GET.get('type')
        if doc_type:
            qs = qs.filter(document_type=doc_type)
        case_id = self.request.GET.get('case')
        if case_id:
            qs = qs.filter(case_id=case_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from django.db.models import Count, Q as _Q
        now = timezone.now()
        stats = Document.objects.aggregate(
            total_docs=Count('id'),
            confidential_docs=Count('id', filter=_Q(is_confidential=True)),
            signed_docs=Count('id', filter=_Q(is_signed=True)),
            month_docs=Count('id', filter=_Q(created_at__year=now.year, created_at__month=now.month)),
        )
        context.update(stats)
        context['document_types'] = Document.DOCUMENT_TYPE_CHOICES
        context['cases'] = Case.objects.only('id', 'case_number', 'title').order_by('-created_at')[:100]
        return context


class DocumentDetailView(LoginRequiredMixin, ModulePermissionMixin, DetailView):
    module_code = 'documents'
    required_action = 'view'
    model = Document
    template_name = 'documents/detail.html'
    context_object_name = 'document'

    def get_queryset(self):
        return Document.objects.select_related('case', 'client', 'uploaded_by')


class DocumentUploadView(LoginRequiredMixin, ModulePermissionMixin, CreateView):
    module_code = 'documents'
    required_action = 'create'
    model = Document
    form_class = DocumentForm
    template_name = 'documents/upload.html'
    success_url = reverse_lazy('documents:list')

    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        messages.success(self.request, 'تم رفع المستند بنجاح')
        return super().form_valid(form)


class DocumentDeleteView(LoginRequiredMixin, ModulePermissionMixin, DeleteView):
    module_code = 'documents'
    required_action = 'delete'
    model = Document
    template_name = 'documents/confirm_delete.html'
    context_object_name = 'document'
    success_url = reverse_lazy('documents:list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'تم حذف المستند')
        return super().delete(request, *args, **kwargs)


class ClientLookupView(LoginRequiredMixin, ModulePermissionMixin, View):
    """AJAX: search client by phone and return their cases."""
    module_code = 'documents'
    required_action = 'add'

    def get(self, request):
        phone = request.GET.get('phone', '').strip()
        if not phone or len(phone) < 3:
            return JsonResponse({'found': False})

        client = (
            Client.objects.filter(Q(phone__icontains=phone) | Q(whatsapp__icontains=phone))
            .first()
        )
        if not client:
            return JsonResponse({'found': False})

        cases = list(
            Case.objects.filter(client=client)
            .order_by('-created_at')
            .values('id', 'case_number', 'title', 'status')
        )
        for c in cases:
            c['id'] = str(c['id'])

        return JsonResponse({
            'found': True,
            'client': {
                'id': str(client.pk),
                'name': client.full_name,
                'phone': client.phone,
                'whatsapp': client.whatsapp or '',
                'email': client.email or '',
                'client_number': client.client_number or '',
            },
            'cases': cases,
        })
