from django import forms
from .models import Document

class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "file"]

class QuestionForm(forms.Form):
    question = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Ask a question about this document..."}))
