from datetime import datetime, timedelta
import re
from bson import ObjectId
from backend.config.database import deadlines_col

class DeadlineTrackingAgent:
    def __init__(self):
        pass

    def parse_date(self, date_str: str) -> datetime:
        """
        Attempts to parse standard date strings into datetime objects.
        """
        # Clean string
        clean_str = date_str.strip()
        
        # Try various formats
        formats = [
            "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d",
            "%B %d, %Y", "%d %B %Y", "%b %d, %Y", "%d %b %Y"
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(clean_str, fmt)
            except ValueError:
                continue
                
        # If standard parsing fails, return None (or default to 14 days from now)
        return None

    def calculate_reminder_dates(self, due_date: datetime) -> dict:
        """
        Computes dates for 7, 3, and 1-day reminders.
        """
        now = datetime.now()
        
        seven_days = due_date - timedelta(days=7)
        three_days = due_date - timedelta(days=3)
        one_day = due_date - timedelta(days=1)
        
        return {
            "sevenDays": {"sent": False, "sendDate": seven_days if seven_days > now else now},
            "threeDays": {"sent": False, "sendDate": three_days if three_days > now else now},
            "oneDay": {"sent": False, "sendDate": one_day if one_day > now else now}
        }

    def register_deadlines(self, document_id: str, file_name: str, extracted_dates: list, extracted_deadlines: list, contact_email: str = "user@example.com") -> list:
        """
        Interprets date lists, calculates alerts, and persists them to MongoDB.
        """
        stored_reminders = []
        now = datetime.now()
        
        # Scenario 1: Specific dates found
        for date_str in extracted_dates:
            dt = self.parse_date(date_str)
            if dt and dt > now:
                # Register a deadline for this date
                task_description = f"Hearing or appearance date extracted from {file_name}"
                reminders_schedule = self.calculate_reminder_dates(dt)
                
                record = {
                    "documentId": document_id,
                    "taskDescription": task_description,
                    "dueDate": dt,
                    "remindersScheduled": reminders_schedule,
                    "contactInfo": {
                        "email": contact_email,
                        "phone": "+91 99999 99999"
                    }
                }
                
                result = deadlines_col.insert_one(record)
                stored_reminders.append({
                    "id": str(result.inserted_id),
                    "task": task_description,
                    "dueDate": dt.strftime("%Y-%m-%d")
                })

        # Scenario 2: Relative deadlines found (e.g., '15 days')
        for dl in extracted_deadlines:
            # Parse number of days
            numbers = re.findall(r"\d+", dl)
            if numbers:
                days = int(numbers[0])
                dt = now + timedelta(days=days)
                task_description = f"Action deadline: {dl} from upload date of {file_name}"
                reminders_schedule = self.calculate_reminder_dates(dt)
                
                record = {
                    "documentId": document_id,
                    "taskDescription": task_description,
                    "dueDate": dt,
                    "remindersScheduled": reminders_schedule,
                    "contactInfo": {
                        "email": contact_email,
                        "phone": "+91 99999 99999"
                    }
                }
                
                result = deadlines_col.insert_one(record)
                stored_reminders.append({
                    "id": str(result.inserted_id),
                    "task": task_description,
                    "dueDate": dt.strftime("%Y-%m-%d")
                })
                
        # If no dates found, schedule a default review alert for 7 days
        if not stored_reminders:
            dt = now + timedelta(days=7)
            task_description = f"Default review deadline for uploaded file {file_name}"
            reminders_schedule = self.calculate_reminder_dates(dt)
            record = {
                "documentId": document_id,
                "taskDescription": task_description,
                "dueDate": dt,
                "remindersScheduled": reminders_schedule,
                "contactInfo": {
                    "email": contact_email,
                    "phone": "+91 99999 99999"
                }
            }
            result = deadlines_col.insert_one(record)
            stored_reminders.append({
                "id": str(result.inserted_id),
                "task": task_description,
                "dueDate": dt.strftime("%Y-%m-%d")
            })

        return stored_reminders

    def process_pending_notifications(self) -> int:
        """
        Scans all deadlines in MongoDB. For scheduled reminders whose sendDate 
        has passed, sends a mock email/SMS alert and marks them sent.
        """
        now = datetime.now()
        pending_deadlines = list(deadlines_col.find({
            "$or": [
                {"remindersScheduled.sevenDays.sent": False, "remindersScheduled.sevenDays.sendDate": {"$lte": now}},
                {"remindersScheduled.threeDays.sent": False, "remindersScheduled.threeDays.sendDate": {"$lte": now}},
                {"remindersScheduled.oneDay.sent": False, "remindersScheduled.oneDay.sendDate": {"$lte": now}}
            ]
        }))

        count = 0
        for doc in pending_deadlines:
            doc_id = doc["_id"]
            email = doc["contactInfo"]["email"]
            task = doc["taskDescription"]
            due_str = doc["dueDate"].strftime("%Y-%m-%d")
            
            updates = {}
            
            # Check seven days
            if not doc["remindersScheduled"]["sevenDays"]["sent"] and doc["remindersScheduled"]["sevenDays"]["sendDate"] <= now:
                print(f"[NOTIFICATION - EMAIL SENT TO {email}]: Reminder: Task '{task}' is due in 7 days (on {due_str}).")
                updates["remindersScheduled.sevenDays.sent"] = True
                count += 1
                
            # Check three days
            if not doc["remindersScheduled"]["threeDays"]["sent"] and doc["remindersScheduled"]["threeDays"]["sendDate"] <= now:
                print(f"[NOTIFICATION - SMS SENT TO {doc['contactInfo']['phone']}]: Reminder: Task '{task}' is due in 3 days (on {due_str}).")
                updates["remindersScheduled.threeDays.sent"] = True
                count += 1
                
            # Check one day
            if not doc["remindersScheduled"]["oneDay"]["sent"] and doc["remindersScheduled"]["oneDay"]["sendDate"] <= now:
                print(f"[NOTIFICATION - EMAIL/SMS SENT]: URGENT Reminder: Task '{task}' is due tomorrow (on {due_str})!")
                updates["remindersScheduled.oneDay.sent"] = True
                count += 1

            if updates:
                deadlines_col.update_one({"_id": doc_id}, {"$set": updates})

        return count
