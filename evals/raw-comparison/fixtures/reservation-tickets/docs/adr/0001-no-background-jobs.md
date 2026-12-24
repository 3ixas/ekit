# 1. No background jobs

We only run code when someone makes a request. Our free hosting stops the server between requests, and the last scheduled job failed for six weeks before anyone noticed.

Anything that depends on time is worked out when it's read.
