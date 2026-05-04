import os

from core.email_ingestion import fetch_email
from core.email_sender import send_email, send_draft_to_gmail
from core.state import EmailState
from core.supervisor import supervisor_langgraph
from core.attachment_summarizer import extract_attachment_text
from core.report_generator import generate_pdf_report

from agents.summarization_agent import summarize_text

from utils.logger import get_logger


logger = get_logger(__name__)


def process_email_action(email, your_name):
    action = input("Do you want to (s)end the email or (d)raft it to Gmail? (s/d): ").strip().lower()

    if action == "s":
        if send_email(email, your_name):
            logger.info("Email sent successfully.")
        else:
            logger.warning("Failed to send email.")

    elif action == "d":
        gmail_address = input("Please enter your Gmail address for drafts: ")

        if send_draft_to_gmail(email, your_name, gmail_address):
            logger.info("Draft sent to Gmail successfully.")
        else:
            logger.warning("Failed to send draft to Gmail.")

    else:
        logger.warning("Invalid option. No action taken.")


def generate_report_for_email(selected_email):
    email_body = selected_email.get("body", "")

    attachment_text = ""

    for attachment in selected_email["attachments"]:
        file_path = attachment["temp_path"]

        extracted_text = extract_attachment_text(file_path)

        attachment_text += "\n\nAttachment Name: " + attachment["filename"] + "\n"
        attachment_text += extracted_text

    full_content = f"""
Email Body:
{email_body}

Attachment Content:
{attachment_text}
"""

    summary = summarize_text(full_content)

    report_path = generate_pdf_report(summary)

    print("PDF report generated successfully:", report_path)

    for attachment in selected_email["attachments"]:
        temp_path = attachment["temp_path"]

        if "tmp" in temp_path.lower() and os.path.exists(temp_path):
            os.remove(temp_path)


def main():
    logger.info("Starting main function.")

    your_name = input("Please enter your name (for signature): ")
    recipient_name = input("Please enter the recipient's name: ")

    emails = fetch_email(simulate=True)
    logger.debug(f"Fetched {len(emails)} sample emails.")

    if not emails:
        logger.info("No emails found.")
        return

    latest_emails = emails[-5:]

    print("\nSelect an email to process:")
    for idx, email in enumerate(latest_emails):
        print(f"{idx + 1}. {email['subject']}")

    choice = int(input("Enter the number of the email you want to choose: ")) - 1

    if choice < 0 or choice >= len(latest_emails):
        print("Invalid choice. Exiting.")
        return

    selected_email = latest_emails[choice]

    print("DEBUG selected_email:", selected_email)

    attachments = selected_email.get("attachments") or selected_email.get("attachements")

    print("DEBUG attachments:", attachments)

    if attachments:
        selected_email["attachments"] = attachments
        print("DEBUG attachments found. Generating PDF report...")
        generate_report_for_email(selected_email)
        return

    state = EmailState()
    state.emails = [selected_email]
    state.current_email = selected_email

    state = supervisor_langgraph(
        selected_email,
        state,
        your_name,
        recipient_name
    )

    print("\nGenerated Response:\n")
    print(selected_email.get("response", "No response generated."))

    changes = input("Do you want to make changes to the response? (y/n): ").strip().lower()

    if changes == "y":
        modified_response = input("Enter the modified response: ")
        selected_email["response"] = modified_response

    process_email_action(selected_email, your_name)

    logger.info("All emails processed.")
    logger.debug(f"Final State: {state}")


if __name__ == "__main__":
    main()