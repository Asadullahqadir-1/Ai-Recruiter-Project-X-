"""Find matching candidates, give each an interview time and write their invitations.

Nothing is sent unless you add --send."""
import argparse
import smtplib
import sys
from datetime import datetime

from utils.candidate_sourcing import source_candidates
from utils.email_automation import send_emails, write_invitation
from utils.interview_booking import book_interviews
from utils.resume_parser import parse_resumes


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--start", required=True, type=datetime.fromisoformat, help="first interview, such as 2027-01-11T10:00")
    options.add_argument("--company", required=True)
    options.add_argument("--position", required=True)
    options.add_argument("--from-name", required=True, help="the person who signs the invitations")
    options.add_argument("--skills", default="Python,Java", help="any one of these is enough (default: %(default)s)")
    options.add_argument("--experience", type=float, default=4, help="fewest years (default: %(default)s)")
    options.add_argument("--location", default="Remote")
    options.add_argument("--resumes", default="data", help="folder with the CSV files (default: %(default)s)")
    options.add_argument("--save", help="write the interview list to a new CSV file")
    options.add_argument("--send", action="store_true", help="really send the emails")
    args = options.parse_args()
    if args.start < datetime.now():
        raise ValueError("The first interview must be in the future.")

    skills = [skill.strip() for skill in args.skills.split(",") if skill.strip()]
    candidates = source_candidates(parse_resumes(args.resumes), skills, args.experience, args.location)
    booked = book_interviews(candidates, args.start)
    if args.save:
        # utf-8-sig lets Excel show accented letters correctly. Mode "x" never replaces a file.
        booked[["interview", "name", "email", "experience", "skills"]].to_csv(
            args.save, index=False, mode="x", encoding="utf-8-sig", date_format="%Y-%m-%d %H:%M")
        print(f"Saved the interview list to {args.save}")
    messages = [write_invitation(person, args.company, args.position, args.from_name) for person in booked.itertuples()]

    if not args.send:
        for message in messages:
            print(f"To: {message['To']}\nSubject: {message['Subject']}\n\n{message.get_content()}\n{'-' * 60}")
        print(f"{len(messages)} invitation(s) written, none sent. Add --send to send them.")
        return
    failed = send_emails(messages)
    print(f"Sent {len(messages) - len(failed)} of {len(messages)}.")
    if failed:
        sys.exit("Not sent: " + ", ".join(failed))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, smtplib.SMTPException) as e:
        sys.exit(f"Error: {e}")
