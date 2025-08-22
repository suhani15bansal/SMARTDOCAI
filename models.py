from django.db import models

class Document(models.Model):
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="docs/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class DocChunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    index = models.IntegerField()
    text = models.TextField()
    embedding = models.JSONField()  # store list[float]

    class Meta:
        unique_together = ("document", "index")

    def __str__(self):
        return f"{self.document.title} [chunk {self.index}]"

class QAQuery(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="queries")
    question = models.TextField()
    answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
