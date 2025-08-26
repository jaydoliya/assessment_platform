
from django.db import models
from django.contrib.auth.models import User
import random

class Candidate(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class QuestionBank(models.Model):
    subject = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject

class Question(models.Model):
    question_bank = models.ForeignKey(QuestionBank, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_option = models.IntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text[:50]

class Assessment(models.Model):
    title = models.CharField(max_length=200)
    question_bank = models.ForeignKey(QuestionBank, on_delete=models.CASCADE)
    num_questions = models.IntegerField()
    duration_minutes = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def select_random_questions(self):
        questions = list(self.question_bank.questions.all())
        return random.sample(questions, min(self.num_questions, len(questions)))

    def __str__(self):
        return self.title

class Assignment(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)
    score = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.candidate.name} - {self.assessment.title}"

class Response(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.IntegerField()
    is_correct = models.BooleanField()

    def save(self, *args, **kwargs):
        self.is_correct = self.selected_option == self.question.correct_option
        super().save(*args, **kwargs)
