from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Candidate, Assessment, Assignment, Question, Response

def home(request):
    return render(request, 'core/home.html')

def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('candidate_dashboard')
    candidates = Candidate.objects.all()
    assessments = Assessment.objects.all()
    assignments = Assignment.objects.all()
    context = {
        'candidates': candidates,
        'assessments': assessments,
        'assignments': assignments
    }
    return render(request, 'core/admin_dashboard.html', context)

@login_required
def candidate_dashboard(request):
    candidate = Candidate.objects.get(user=request.user)
    assignments = Assignment.objects.filter(candidate=candidate, completed=False)
    completed_assignments = Assignment.objects.filter(candidate=candidate, completed=True)
    context = {
        'candidate': candidate,
        'assignments': assignments,
        'completed_assignments': completed_assignments
    }
    return render(request, 'core/candidate_dashboard.html', context)

@login_required
def start_test(request, assignment_id):
    try:
        assignment = Assignment.objects.get(id=assignment_id)
    except Assignment.DoesNotExist:
        messages.error(request, "Assignment not found")
        return redirect('candidate_dashboard')
    
    if assignment.candidate.user != request.user:
        messages.error(request, "Unauthorized access")
        return redirect('candidate_dashboard')

    if request.method == 'GET':
        # Test start hone par random questions select karo
        questions = assignment.assessment.select_random_questions()
        # Session me sirf unke IDs store karo
        request.session['test_questions'] = [q.id for q in questions]
    else:
        # Submit hone par wahi questions fetch karo jo session me store the
        question_ids = request.session.get('test_questions', [])
        questions = Question.objects.filter(id__in=question_ids)

    if request.method == 'POST':
        responses = []
        for question in questions:
            selected_option = request.POST.get(f'question_{question.id}', '0')
            try:
                selected_option = int(selected_option)
                is_correct = (selected_option == question.correct_option) and (selected_option != 0)
                responses.append(Response(
                    assignment=assignment,
                    question=question,
                    selected_option=selected_option,
                    is_correct=is_correct
                ))
            except ValueError:
                continue  # skip invalid inputs

        # Save all responses
        Response.objects.bulk_create(responses)

        # Calculate score
        assignment.score = sum(1 for r in responses if r.is_correct)
        assignment.completed = True
        assignment.save()

        # Cleanup session
        if 'test_questions' in request.session:
            del request.session['test_questions']

        messages.success(request, "Test submitted successfully!")
        return redirect('candidate_dashboard')

    context = {
        'assignment': assignment,
        'questions': questions,
        'duration': assignment.assessment.duration_minutes
    }
    return render(request, 'core/test.html', context)



# from django.shortcuts import render, redirect
# from django.contrib.auth.decorators import login_required
# from django.contrib import messages
# from .models import Candidate, Assessment, Assignment, Question, Response

# def home(request):
#     return render(request, 'core/home.html')

# def admin_dashboard(request):
#     if not request.user.is_staff:
#         return redirect('candidate_dashboard')
#     candidates = Candidate.objects.all()
#     assessments = Assessment.objects.all()
#     assignments = Assignment.objects.all()
#     context = {
#         'candidates': candidates,
#         'assessments': assessments,
#         'assignments': assignments
#     }
#     return render(request, 'core/admin_dashboard.html', context)

# @login_required
# def candidate_dashboard(request):
#     candidate = Candidate.objects.get(user=request.user)
#     assignments = Assignment.objects.filter(candidate=candidate, completed=False)
#     completed_assignments = Assignment.objects.filter(candidate=candidate, completed=True)
#     context = {
#         'candidate': candidate,
#         'assignments': assignments,
#         'completed_assignments': completed_assignments
#     }
#     return render(request, 'core/candidate_dashboard.html', context)

# @login_required
# def start_test(request, assignment_id):
#     try:
#         assignment = Assignment.objects.get(id=assignment_id)
#     except Assignment.DoesNotExist:
#         messages.error(request, "Assignment not found")
#         return redirect('candidate_dashboard')
    
#     if assignment.candidate.user != request.user:
#         messages.error(request, "Unauthorized access")
#         return redirect('candidate_dashboard')
    
#     questions = assignment.assessment.select_random_questions()
#     if request.method == 'POST':
#         # Process responses for all questions, including unanswered ones
#         responses = []
#         for question in questions:
#             selected_option = request.POST.get(f'question_{question.id}', '0')  # Default to 0 if unanswered
#             responses.append(Response(
#                 assignment=assignment,
#                 question=question,
#                 selected_option=int(selected_option),
#                 is_correct=int(selected_option) == question.correct_option if selected_option != '0' else False
#             ))
#         Response.objects.bulk_create(responses)
        
#         # Calculate score
#         score = sum(1 for r in responses if r.is_correct)
#         assignment.score = score
#         assignment.completed = True
#         assignment.save()
#         messages.success(request, "Test submitted successfully!")
#         return redirect('candidate_dashboard')
    
#     context = {
#         'assignment': assignment,
#         'questions': questions,
#         'duration': assignment.assessment.duration_minutes
#     }
#     return render(request, 'core/test.html', context)

