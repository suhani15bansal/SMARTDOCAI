from django.contrib import admin
from .models import Document, DocChunk, QAQuery

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "created_at")

@admin.register(DocChunk)
class DocChunkAdmin(admin.ModelAdmin):
    list_display = ("id", "document", "index")

@admin.register(QAQuery)
class QAQueryAdmin(admin.ModelAdmin):
    list_display = ("id", "document", "question", "created_at")
