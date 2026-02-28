
from django import forms
from .models import Note, Roadmap, RoadmapStep



class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']




class RoadmapForm(forms.ModelForm):
    class Meta:
        model = Roadmap
        fields = ["title"]

class RoadmapStepForm(forms.ModelForm):
    class Meta:
        model = RoadmapStep
        fields = ["step_title", "description", "due_date", "order"]

