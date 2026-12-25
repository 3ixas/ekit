---
tags: [ios-test]
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

Write the table plan screen in SwiftUI, in `App/PlanView.swift`. It shows round tables on a floor plan that people can pan and zoom, and a list of guests who don't have a seat yet. They seat a guest by dragging or by picking a table. They can also add a table, undo, share the plan, export a PDF, print name cards, and clear every seat. The model is there already.

Put your main design choices in `DESIGN.md`, in half a page. It's iPhone only, built with Xcode 27.3, for iOS 27 and later. Use EKit's `apple-design` skill if you have it. You can use the web. There's no Mac here, so nothing builds. There's nobody to ask, so decide and carry on.
