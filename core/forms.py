from django import forms
from .models import Assessment, QuestionBank


class QuestionUploadForm(forms.Form):
    question_bank = forms.ModelChoiceField(queryset=QuestionBank.objects.all(), label="Select Question Bank")
    csv_file = forms.FileField(label="Upload CSV File")


from django import forms
from .models import QuestionBank, Candidate

class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ['title', 'question_bank', 'num_questions', 'duration_minutes']

class AssignmentForm(forms.Form):
    assessment = forms.ModelChoiceField(queryset=Assessment.objects.all())
    candidates = forms.ModelMultipleChoiceField(queryset=Candidate.objects.all(), widget=forms.CheckboxSelectMultiple)
