# Manual Test Report

Complete these checks in a local browser after installing dependencies and migrating the database. Record the date, tester, and observed result before final submission.

| Test | Steps | Expected result | Result |
|---|---|---|---|
| Registration | Register a reader | Account created and added to Reader group | Pending local execution |
| Journalist registration | Register a journalist | Account created and added to Journalist group | Pending local execution |
| Reader restriction | Attempt to open article submission | HTTP 403 | Pending local execution |
| Article submission | Submit as journalist | Article saved as unapproved draft | Pending local execution |
| Editor approval | Approve draft as editor | Article becomes approved; email and internal API call triggered | Pending local execution |
| Reader visibility | Open unapproved article as reader | Access denied | Pending local execution |
| Subscription API | Request subscribed articles as reader | Only approved subscribed content returned | Pending local execution |
| Newsletter | Create newsletter as journalist | Newsletter saved with selected articles | Pending local execution |

Automated tests are included in the Django test suite. Do not mark manual checks as passed until they have been performed.
