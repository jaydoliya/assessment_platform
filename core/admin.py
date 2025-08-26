
from django.contrib import admin
from .models import Candidate, QuestionBank, Question, Assessment, Assignment, Response
from .forms import QuestionUploadForm, AssessmentForm, AssignmentForm
import csv
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import path

@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ['subject', 'created_at']
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('upload-questions/', self.admin_site.admin_view(self.upload_questions), name='upload_questions'),
        ]
        return custom_urls + urls
    
    def upload_questions(self, request):
        if request.method == 'POST':
            form = QuestionUploadForm(request.POST, request.FILES)
            if form.is_valid():
                question_bank = form.cleaned_data['question_bank']
                csv_file = form.cleaned_data['csv_file']
                reader = csv.DictReader(csv_file.read().decode('utf-8').splitlines())
                
                required_headers = ['text', 'option1', 'option2', 'option3', 'option4', 'correct_option']
                if not all(header in reader.fieldnames for header in required_headers):
                    missing = [h for h in required_headers if h not in reader.fieldnames]
                    self.message_user(request, f"Error: Missing required CSV headers: {', '.join(missing)}", level='error')
                    return HttpResponseRedirect('../')
                
                questions = []
                for row in reader:
                    try:
                        questions.append(Question(
                            question_bank=question_bank,
                            text=row['text'],
                            option1=row['option1'],
                            option2=row['option2'],
                            option3=row['option3'],
                            option4=row['option4'],
                            correct_option=int(row['correct_option'])
                        ))
                    except (KeyError, ValueError) as e:
                        self.message_user(request, f"Error in row: {row}. {str(e)}", level='error')
                        return HttpResponseRedirect('../')
                
                Question.objects.bulk_create(questions)
                self.message_user(request, f"Successfully uploaded {len(questions)} questions.")
                return HttpResponseRedirect('../')
        else:
            form = QuestionUploadForm()
        return render(request, 'admin/upload_questions.html', {'form': form})

@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    form = AssessmentForm
    list_display = ['title', 'question_bank', 'num_questions', 'duration_minutes']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('assign/', self.admin_site.admin_view(self.assign_assessment), name='assign_assessment'),
            path('export-results/', self.admin_site.admin_view(self.export_results), name='export_results'),
        ]
        return custom_urls + urls

    def assign_assessment(self, request):
        if request.method == 'POST':
            form = AssignmentForm(request.POST)
            if form.is_valid():
                assessment = form.cleaned_data['assessment']
                candidates = form.cleaned_data['candidates']
                for candidate in candidates:
                    Assignment.objects.create(assessment=assessment, candidate=candidate)
                self.message_user(request, f"Assigned {assessment.title} to {len(candidates)} candidates.")
                return HttpResponseRedirect('../')
        else:
            form = AssignmentForm()
        return render(request, 'admin/assign_assessment.html', {'form': form})

    def export_results(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="results.csv"'
        writer = csv.writer(response)
        writer.writerow(['Candidate', 'Assessment', 'Total Questions', 'Questions Answered', 'Correct Answers', 'Incorrect/Unanswered', 'Score', 'Completed'])
        for assignment in Assignment.objects.all():
            writer.writerow([
                assignment.candidate.name,
                assignment.assessment.title,
                assignment.assessment.num_questions,
                assignment.responses.count(),
                assignment.responses.filter(is_correct=True).count(),
                assignment.responses.filter(is_correct=False).count(),
                assignment.score if assignment.score is not None else 'N/A',
                assignment.completed
            ])
        return response

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'assessment', 'score', 'completed', 'total_questions', 'questions_answered', 'correct_answers', 'incorrect_answers']

    def total_questions(self, obj):
        return obj.assessment.num_questions
    total_questions.short_description = 'Total Questions'

    def questions_answered(self, obj):
        return obj.responses.count()
    questions_answered.short_description = 'Questions Answered'

    def correct_answers(self, obj):
        return obj.responses.filter(is_correct=True).count()
    correct_answers.short_description = 'Correct Answers'

    def incorrect_answers(self, obj):
        return obj.responses.filter(is_correct=False).count()
    incorrect_answers.short_description = 'Incorrect/Unanswered'

admin.site.register(Candidate)
admin.site.register(Question)
admin.site.register(Response)
