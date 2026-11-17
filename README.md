# CloudByte Ops Reporter

A command-line tool that summarises CloudByte Solutions' operational activity.
Built across the Python chapter of the cloud bootcamp, one feature per section.

## Setting it up

Make a virtual environment in the project folder and activate it before you run the tool:

```
python3 -m venv .venv
source .venv/bin/activate
```


## Running it

```
python3 cloudbyte_report.py
```

It reads CloudByte's access log (`cloudbyte_access.log`) and prints an access report: a header
with the event total and time span, then one tidy line per event.