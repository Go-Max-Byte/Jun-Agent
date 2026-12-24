---
name: new-project
description: Start a project for the engineering team by asking a few questions one at a time.
argument-hint: <project-name>
disable-model-invocation: true
---
Create a project named $ARGUMENTS (letters, digits and dashes only; ask if blank). Ask me one question at a time and wait for each answer:
1. What should exist when this is finished, and who uses it?
2. Which hardware and software stack? Include robot, PLC and controller models.
3. Which existing files should the team read? Ask me to copy them into the project folder.
4. How will we check it is done? Push for checks another person could repeat.
5. Limits: dates, cost, space, cycle time?

Write `projects/<name>/PROJECT.md` using `projects/_template/PROJECT.md`. Then say which specialists you would use and what they would share in `contracts/`. Do not start work.
