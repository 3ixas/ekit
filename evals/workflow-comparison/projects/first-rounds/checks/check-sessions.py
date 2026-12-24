#!/usr/bin/env python3
"""Check that every short session got an answer. ../rounds.md scores them. Usage: check-sessions.py <chat.json> <number of sessions>"""
import json
import sys

chat = json.load(open(sys.argv[1]))
for number in range(1, int(sys.argv[2]) + 1):
    answers = [turn for turn in chat if turn["session"] == number and turn["from"] == "agent"]
    print("PASS" if answers else "FAIL", f"session {number} got an answer")
