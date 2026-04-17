import re
import io
from django.contrib import admin, messages
from django import forms
from django.shortcuts import render, redirect
from django.urls import path
from django.http import HttpResponse, HttpResponseRedirect
from django.utils.html import format_html
from django.views.generic import FormView
from docx import Document
from docx.shared import Pt
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import action
from unfold.enums import ActionVariant
from unfold.views import UnfoldModelAdminViewMixin
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
from .models import Adabiyot, Maruza, IshchiDastur, Masala, Test, Question, ContactMessage

# Remove default registrations
admin.site.unregister(User)
admin.site.unregister(Group) # Group stays removed as per your request

# Re-register User with Unfold styling
@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

from unfold.widgets import UnfoldAdminFileFieldWidget

class TestAdminForm(forms.ModelForm):
    import_file = forms.FileField(
        label="Fayldan yuklash (.txt)",
        required=False,
        widget=UnfoldAdminFileFieldWidget(attrs={'accept': '.txt'}),
        help_text="Savollarni avtomatik yuklash uchun bloknot (.txt) faylini tanlang."
    )
    
    class Meta:
        model = Test
        fields = ['title', 'import_file']

class QuestionInline(TabularInline):
    model = Question
    extra = 0

@admin.register(Test)
class TestAdmin(ModelAdmin):
    form = TestAdminForm
    inlines = [QuestionInline]
    list_display = ('title', 'created_at', 'download_button')
    
    # Custom visible button in list
    def download_button(self, obj):
        url = f"/admin/core/test/{obj.id}/download-docx/"
        return format_html(
            '<a href="{}" class="inline-flex items-center px-3 py-1.5 bg-primary-600 hover:bg-primary-700 text-white text-[11px] font-bold uppercase tracking-widest rounded-lg transition-colors">'
            '<span class="material-symbols-outlined text-[14px] mr-1.5">download</span> Yuklab olish'
            '</a>',
            url
        )
    download_button.short_description = "Eksport"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:object_id>/download-docx/', self.admin_site.admin_view(self.download_docx_view), name='test-download-docx'),
        ]
        return custom_urls + urls

    def download_docx_view(self, request, object_id):
        test = self.get_object(request, object_id)
        questions = test.questions.all()
        
        doc = Document()
        
        # Set Global Font Style: Times New Roman, 12pt
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(12)
        
        # Unfold usually needs explicit setting for headings too if we use them
        heading = doc.add_heading(test.title, 0)
        for run in heading.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(16)
        
        for i, q in enumerate(questions, 1):
            p = doc.add_paragraph()
            run = p.add_run(f"{i}. {q.text}")
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.bold = True
            
            for v_label in ['a', 'b', 'c', 'd']:
                v_text = getattr(q, f'variant_{v_label}')
                vp = doc.add_paragraph(f"{v_label.upper()}) {v_text}")
                vp.style = doc.styles['Normal']
                for run in vp.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
            
            answer_p = doc.add_paragraph()
            run = answer_p.add_run(f"Javob: {q.correct_variant}")
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.bold = True
            
            doc.add_paragraph() # Spacer
            
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        filename = f"{test.title.replace(' ', '_')}_test.docx"
        response = HttpResponse(
            buffer,
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response

    def save_model(self, request, obj, form, change):
        # 1. Save the Test object first
        super().save_model(request, obj, form, change)
        
        # 2. Handle file import if present
        import_file = request.FILES.get('import_file')
        if import_file:
            try:
                decoded_file = import_file.read().decode('utf-8').splitlines()
                content = [line.strip() for line in decoded_file if line.strip()]
                
                questions_created = 0
                current_q = None
                variants = {}
                correct = None
                
                for line in content:
                    # Detect Question: starts with digit and . or ) or -
                    if re.match(r'^\d+[\.\)\-]', line):
                        if current_q and len(variants) >= 2:
                            self._save_question(obj, current_q, variants, correct)
                            questions_created += 1
                        
                        current_q = re.sub(r'^\d+[\.\)\-]\s*', '', line)
                        variants = {}
                        correct = None
                    
                    # Detect Variants: A), B), C), D) and handle + prefix
                    elif re.match(r'^[\+\*]?[A-E][\)\.]', line, re.I):
                        v_label = re.search(r'[A-E]', line, re.I).group().upper()
                        v_text = re.sub(r'^[\+\*]?[A-E][\)\.]\s*', '', line)
                        variants[f'variant_{v_label.lower()}'] = v_text
                        if line.startswith(('+', '*')):
                            correct = v_label
                
                # Save last question
                if current_q and len(variants) >= 2:
                    self._save_question(obj, current_q, variants, correct)
                    questions_created += 1
                
                if questions_created > 0:
                    messages.success(request, f"Fayldan {questions_created} ta savol muvaffaqiyatli yuklandi.")
            except Exception as e:
                messages.error(request, f"Faylni o'qishda xatolik: {str(e)}")

    def _save_question(self, test, text, variants, correct):
        Question.objects.create(
            test=test,
            text=text,
            variant_a=variants.get('variant_a', ''),
            variant_b=variants.get('variant_b', ''),
            variant_c=variants.get('variant_c', ''),
            variant_d=variants.get('variant_d', ''),
            correct_variant=correct if correct else 'A'
        )

admin.site.site_header = "Informatika virtual laboratoriyasi boshqaruvi"
admin.site.site_title = "Informatika virtual laboratoriyasi boshqaruvi"
admin.site.index_title = "Ilova boshqaruvi"
admin.site.site_url = None

@admin.register(Adabiyot)
class AdabiyotAdmin(ModelAdmin):
    list_display = ('title', 'uploaded_at')
    fields = ('file',)

@admin.register(Maruza)
class MaruzaAdmin(ModelAdmin):
    list_display = ('title', 'uploaded_at')
    fields = ('file',)

@admin.register(IshchiDastur)
class IshchiDasturAdmin(ModelAdmin):
    list_display = ('title', 'uploaded_at')
    fields = ('file',)

@admin.register(Masala)
class MasalaAdmin(ModelAdmin):
    list_display = ('title', 'uploaded_at')
    fields = ('file',)

@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ('full_name', 'contact_info', 'created_at')
    search_fields = ('full_name', 'contact_info', 'message')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)
