from celery_worker import celery_app
from models import User, BookRequest


@celery_app.task
def greet_user(name):
    message = f"Hello, {name}!"
    print(message)
    return message


@celery_app.task
def add_numbers(first_number, second_number):
    total = first_number + second_number
    print(f"{first_number} + {second_number} = {total}")
    return total


# ---------- Task: Export Report (Triggered by User via .delay()) ----------
@celery_app.task
def generate_user_report(user_id):
    """Generates and prints a report for a specific user's book requests."""
    user = User.query.get(user_id)
    if not user:
        return "User not found"

    requests = BookRequest.query.filter_by(user_id=user_id).all()
    
    print(f"\n--- Report for {user.username} ---")
    for req in requests:
        print(f"  Book: {req.book_name} | Status: {req.status} | Date: {req.request_date}")
    print("--- End Report ---\n")

    return f"Report generated for {user.username}."
