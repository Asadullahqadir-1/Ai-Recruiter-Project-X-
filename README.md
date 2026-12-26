# AI Recruiter

Finds the candidates who fit a job, gives each one an interview time and writes their invitations.

It uses clear rules, not a trained AI model, so you can always see why someone was chosen.

## Set up

Python 3.11 or newer:

```
pip install -r requirements.txt
```

## Use it

```
python main.py --start 2027-01-11T10:00 --company "Example Ltd" --position "Python Developer" --from-name "Asma Khan"
```

This only shows the invitations. Nothing is sent. Useful options:

| Option | Meaning | Default |
|---|---|---|
| `--skills "Python,SQL"` | Any one of these is enough | Python,Java |
| `--experience 2` | Fewest years of experience | 4 |
| `--location Lahore` | Must match the location column | Remote |
| `--resumes folder` | Folder with your CSV files | data |
| `--save list.csv` | Also write the interview list to a new file | off |
| `--send` | Really send the emails | off |

The CSV files need these columns: `name`, `email`, `experience`, `skills`, `location`.
The people in `data/resumes.csv` are invented.

## Send the emails

Set these first, then add `--send`. For Gmail, use an app password, not your normal one.

| Setting | Example |
|---|---|
| `SMTP_USER` | you@gmail.com |
| `SMTP_PASSWORD` | your app password |
| `SMTP_SERVER` and `SMTP_PORT` | smtp.gmail.com and 587, used if you set nothing |

## How it works

1. `utils/resume_parser.py` reads the CSV files and drops repeated email addresses.
2. `utils/candidate_sourcing.py` keeps people with the right skill, experience and location.
3. `utils/interview_booking.py` gives each person a 45-minute time on a weekday from 10:00 to 16:00.
4. `utils/email_automation.py` writes and sends the invitations.

Run the tests with `pytest`.

## Not built yet

- Reading PDF or Word CVs
- Collecting feedback after interviews
- A web page. The design is linked in [Design Link](<Design Link>).

A person should check the list before anyone is invited or turned down.
[docs/white-paper.pdf](docs/white-paper.pdf) describes the idea and includes features that are not in this code.
