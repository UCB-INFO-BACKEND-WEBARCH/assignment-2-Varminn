import time
import logging

logger = logging.getLogger(__name__)


def send_due_date_reminder(task_id, task_title):
    """Background job that simulates sending a due date notification."""
    time.sleep(5)
    message = f"Reminder: Task '{task_title}' is due soon!"
    logger.info(message)
    print(message)
