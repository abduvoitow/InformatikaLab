import os
from django.db import models

class Adabiyot(models.Model):
    title = models.CharField(max_length=255, verbose_name="Kitob nomi", blank=True, null=True)
    file = models.FileField(upload_to='materials/adabiyot/', verbose_name="PDF fayl")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Adabiyot"
        verbose_name_plural = "Adabiyotlar"

    def save(self, *args, **kwargs):
        if not self.title and self.file:
            self.title = os.path.splitext(os.path.basename(self.file.name))[0].replace('_', ' ').capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title if self.title else "Nomsiz kitob"

class Maruza(models.Model):
    title = models.CharField(max_length=255, verbose_name="Mavzu nomi", blank=True, null=True)
    file = models.FileField(upload_to='materials/maruza/', verbose_name="PDF fayl")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ma'ruza"
        verbose_name_plural = "Ma'ruzalar"

    def save(self, *args, **kwargs):
        if not self.title and self.file:
            self.title = os.path.splitext(os.path.basename(self.file.name))[0].replace('_', ' ').capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title if self.title else "Nomsiz ma'ruza"

class IshchiDastur(models.Model):
    title = models.CharField(max_length=255, verbose_name="Dastur nomi", blank=True, null=True)
    file = models.FileField(upload_to='materials/dastur/', verbose_name="PDF fayl")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ishchi dastur"
        verbose_name_plural = "Ishchi dasturlar"

    def save(self, *args, **kwargs):
        if not self.title and self.file:
            self.title = os.path.splitext(os.path.basename(self.file.name))[0].replace('_', ' ').capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title if self.title else "Nomsiz dastur"

class Masala(models.Model):
    title = models.CharField(max_length=255, verbose_name="Masala nomi", blank=True, null=True)
    file = models.FileField(upload_to='materials/masala/', verbose_name="PDF fayl")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Masala"
        verbose_name_plural = "Masalalar"

    def save(self, *args, **kwargs):
        if not self.title and self.file:
            self.title = os.path.splitext(os.path.basename(self.file.name))[0].replace('_', ' ').capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title if self.title else "Nomsiz masala"

class Test(models.Model):
    title = models.CharField(max_length=255, verbose_name="Test nomi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Test"
        verbose_name_plural = "Testlar"

    def __str__(self):
        return self.title

class Question(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(verbose_name="Savol matni")
    variant_a = models.CharField(max_length=255, verbose_name="A varianti")
    variant_b = models.CharField(max_length=255, verbose_name="B varianti")
    variant_c = models.CharField(max_length=255, verbose_name="C varianti")
    variant_d = models.CharField(max_length=255, verbose_name="D varianti")
    correct_variant = models.CharField(
        max_length=1, 
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')],
        verbose_name="To'g'ri javob"
    )

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"

    def get_choices(self):
        return [
            {'text': self.variant_a, 'is_correct': self.correct_variant == 'A'},
            {'text': self.variant_b, 'is_correct': self.correct_variant == 'B'},
            {'text': self.variant_c, 'is_correct': self.correct_variant == 'C'},
            {'text': self.variant_d, 'is_correct': self.correct_variant == 'D'},
        ]

class ContactMessage(models.Model):
    full_name = models.CharField(max_length=255, verbose_name="F.I.SH.")
    contact_info = models.CharField(max_length=255, verbose_name="Telefon yoki Email")
    message = models.TextField(verbose_name="Xabar matni")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yuborilgan vaqti")

    class Meta:
        verbose_name = "Murojaat"
        verbose_name_plural = "Murojaatlar"

    def __str__(self):
        return f"{self.full_name} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

