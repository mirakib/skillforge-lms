def lesson(title, explanation, practice):
    return title, f"{explanation}\n\nTry it: {practice}"


DEMO_COURSES = [
    {
        "id": "243a1969-3858-48e5-acf5-af7e69781850",
        "title": "Docker Fundamentals",
        "description": "Build, run, and connect containers with Docker. Turn an application on your laptop into a reproducible stack.",
        "category": "Technology",
        "level": "Beginner",
        "lessons": [
            ("Images and containers", "An image packages an application and its runtime. A container is a running instance of that image.\n\nRun docker run --rm hello-world to see the lifecycle of a short-lived container."),
            ("Write a Dockerfile", "Start from a pinned base, copy dependency manifests before source, and keep only runtime files in the final stage.\n\nBuild your image with docker build -t my-app ."),
            ("Connect services with Compose", "Compose services discover each other by service name on their shared network. Declare named volumes for data that should survive container replacement.\n\nUse docker compose ps to inspect the running stack."),
        ],
    },
    {
        "id": "d7784c8b-149f-4ebf-be1b-5847803b50cc",
        "title": "Design Systems Essentials",
        "description": "Create a shared visual language with reusable components, purposeful spacing, and accessible interaction states.",
        "category": "Design",
        "level": "Beginner",
        "lessons": [
            ("Define design tokens", "Use named tokens for recurring decisions such as text color, spacing, and border radius.\n\nInventory a screen and identify which values should be shared."),
            ("Document component states", "For each interactive component, specify its default, hover, focus, and disabled states. Give keyboard focus a clear visual treatment."),
        ],
    },
    {
        "id": "47c0976a-9c79-451a-b9e4-9bcd522ad320",
        "title": "SQL for Everyday Analysis",
        "description": "Answer practical questions with SQL by filtering records, grouping results, and joining related tables.",
        "category": "Data",
        "level": "Beginner",
        "lessons": [
            ("Filter a result set", "Use WHERE to filter rows before grouping. Compare dates with a closed lower bound and an open upper bound when you need a full day."),
            ("Group and summarize", "Use GROUP BY to produce one result per group. COUNT(*) counts rows, while COUNT(column) skips null values."),
            ("Join related tables", "Use INNER JOIN to keep matching rows and LEFT JOIN to keep every row from the left table. Check whether each join key is unique before interpreting totals."),
        ],
    },
    {
        "id": "050592ed-c55c-4b20-ac41-d0b76052d79f",
        "title": "Python for Everyday Tasks",
        "description": "Write small Python programs to transform text, organize data, and summarize a simple expense list.",
        "category": "Technology",
        "level": "Beginner",
        "lessons": [
            lesson("Run your first script",
                   "A Python script runs from top to bottom. The print() function displays a value so you can see what the program does. "
                   "Save print('Hello, Python!') in hello.py and run python3 hello.py, or use python hello.py on Windows.",
                   "Add a second print() call. Run the script again and predict which line will appear first."),
            lesson("Store and convert values",
                   "Variables give values names. Numbers support arithmetic, while quoted text is a string. "
                   "The string '12' cannot be added to the number 3 until you convert it with int('12').",
                   "Convert a string quantity and multiply it by a unit price. Print the total with a descriptive label."),
            lesson("Decide with conditions",
                   "An if statement runs an indented block when a condition is true. Use elif for a second condition and else for the fallback. "
                   "Write narrower checks first when conditions overlap.",
                   "Classify an order as free shipping at 50 or more. Test the prices 49, 50, and 51."),
            lesson("Repeat work with lists",
                   "A list stores an ordered collection. A for loop visits each item, so you can apply the same calculation to several records. "
                   "Start a running total at zero and update it inside the loop.",
                   "Total the values [12, 8, 15], then change one value and check the result by hand."),
            lesson("Define a reusable function",
                   "A function gives a calculation a name. Parameters are inputs, and return sends a result to the caller. "
                   "A function that returns a value can be tested without relying on printed messages.",
                   "Write a function that accepts quantity and price, then test it with quantities zero and two."),
            lesson("Build a spending summary",
                   "A small program is easier to check when it separates inputs, calculations, and display. Start with a list of expenses. "
                   "Use len() for the count and sum() for the total.",
                   "Print count, total, and average for [12, 8, 15]. For an empty list, display a message instead of dividing by zero."),
        ],
    },
    {
        "id": "e7a96aef-8175-4006-bef9-b9e74eddc9ea",
        "title": "Git for Small Projects",
        "description": "Track changes, write focused commits, and practice a local branch-and-review workflow with Git.",
        "category": "Technology",
        "level": "Beginner",
        "lessons": [
            lesson("Set up a local repository",
                   "Git records snapshots and the relationships between them. Run git init inside a new practice folder to start a local repository. "
                   "Use git status to see which files are tracked and which changes need attention.",
                   "Create a README.md in that folder and use git status to find it in the untracked files list."),
            lesson("Stage and commit a change",
                   "The staging area holds the changes that go into your next commit. Use git add README.md to stage a single file. "
                   "Review it with git diff --cached before committing.",
                   "Commit the file with a message that explains the change, such as 'Describe the practice project'."),
            lesson("Read a diff",
                   "A diff shows lines removed and added. Plain git diff compares unstaged work with the staging area. "
                   "Use git show HEAD to inspect the last commit and its patch.",
                   "Edit two lines in the README. Compare the output of git diff before and after staging those edits."),
            lesson("Try a topic branch",
                   "A branch is a movable name for a commit. A short-lived topic branch lets you prepare and review a change before merging. "
                   "Use git switch -c notes to create and switch to one branch.",
                   "Add a short installation section on the notes branch, commit it, then switch back and compare the README."),
            lesson("Check a branch before merging",
                   "Compare the branch changes against your default branch and read each commit message. Look for edits unrelated to the task. "
                   "A focused review is easier when the branch aims at one outcome.",
                   "Write a two-sentence review of the notes branch. Describe its purpose and how you checked the result."),
            lesson("Undo a committed change safely",
                   "Git revert makes a new commit that reverses an earlier commit. It preserves history, which is useful after collaborators have read it. "
                   "Inspect the target with git show before reverting.",
                   "On your practice branch, create a disposable commit, revert it, and inspect both entries with git log --oneline."),
        ],
    },
    {
        "id": "51a91ad0-88a1-4c2e-9836-a99cf823ac16",
        "title": "Accessible Interface Design",
        "description": "Design clear, usable forms and screens with readable text, visible focus, and helpful feedback.",
        "category": "Design",
        "level": "Beginner",
        "lessons": [
            lesson("Make text easy to scan",
                   "Put the action or main idea in a heading and group related details beneath it. Use short paragraphs, familiar words, "
                   "and labels that describe what will happen when selected.",
                   "Rewrite a long instruction as a heading, one sentence, and an actionable button label."),
            lesson("Label form controls",
                   "Every input needs an accessible name that states what belongs there. Visible labels help people review answers after typing. "
                   "Use helper text for examples or limits that apply before submission.",
                   "Sketch an email field with a label, an example address, and room for a validation message."),
            lesson("Make keyboard focus visible",
                   "Keyboard users need to know where input will go next. Keep the tab order aligned with the reading order and give focus a visible outline. "
                   "A dialog should return focus to the control that opened it.",
                   "Tab through a simple form. Record where focus becomes hard to see or jumps unexpectedly."),
            lesson("Use contrast and text together",
                   "Text needs sufficient contrast against its background. Status also needs a readable label or shape, so a color change is one clue among several. "
                   "Review both default and focused states.",
                   "Redesign an error state that uses red alone. Add a clear message and a visible field outline."),
            lesson("Write errors users can act on",
                   "Explain which field needs attention and give a specific correction. Keep the original input available so the user can fix it. "
                   "Place the message close to the relevant control.",
                   "Replace 'Invalid input' with an error for a required delivery date that must be in the future."),
            lesson("Review a mobile form",
                   "A narrow layout should reflow in reading order without requiring horizontal scrolling. Controls need enough space to select reliably. "
                   "Check resizing with long labels and errors present.",
                   "Review your sample form at phone width. Confirm that each label, field, and action fits and stays visible."),
        ],
    },
    {
        "id": "4bcf852b-1239-41ec-8dda-b831ed10a1df",
        "title": "Practical UX Research",
        "description": "Plan a lightweight usability study, collect useful observations, and turn findings into design changes.",
        "category": "Design",
        "level": "Intermediate",
        "lessons": [
            lesson("Set a research question",
                   "A useful question names a user, a task, and an uncertainty. 'Can first-time learners find the syllabus before enrolling?' "
                   "can be answered through observation and points to a design decision.",
                   "Write one question about a screen you know and identify a decision its answer could change."),
            lesson("Choose a realistic task",
                   "Give participants an outcome they might want in a real situation. Instructions that repeat button labels can lead them to the answer. "
                   "Keep the scenario short and let the participant choose a route.",
                   "Replace 'Click Catalog and select Data' with a task about finding something useful to learn."),
            lesson("Prepare a session guide",
                   "Include a welcome, the task, and a brief follow-up. Use open-ended prompts such as 'What did you expect to see here?' "
                   "Explain how notes will be used and ask permission before recording.",
                   "Draft a five-minute session guide with two neutral follow-up questions."),
            lesson("Separate observations from interpretations",
                   "An observation describes what happened, such as 'The learner opened three courses before finding a syllabus.' "
                   "An interpretation suggests why. Keep both in your notes and label the difference.",
                   "Rewrite 'The menu is confusing' as one observable behavior and one possible explanation."),
            lesson("Sort findings by impact",
                   "Group notes by the task stage instead of by participant. Issues that block completion usually need attention before cosmetic issues. "
                   "Note how much evidence supports each finding.",
                   "Rank three sample issues and explain which one you would fix first and why."),
            lesson("Recommend and retest one change",
                   "Pair a finding with a specific change and a way to see if it helped. A follow-up can repeat the same task after the change "
                   "and compare completion or the number of detours.",
                   "Write a one-paragraph recommendation with an observation, a change, and a retest measure."),
        ],
    },
    {
        "id": "8aba1d2f-20c9-4449-8d0c-a71be9416819",
        "title": "Spreadsheet Skills for Work",
        "description": "Organize records, write reliable formulas, and build a simple summary for a small team.",
        "category": "Data",
        "level": "Beginner",
        "lessons": [
            lesson("Structure a clean table",
                   "Use one row per record and one column per field. Keep headers unique, and use a consistent date format. "
                   "Leave totals outside the raw data so they stay out of filters and calculations.",
                   "Create a five-row expense table with Date, Category, and Amount columns."),
            lesson("Write and copy a formula",
                   "A formula starts with an equals sign. A relative reference like A2 changes when copied. "
                   "An absolute reference like $F$1 keeps the same target in each copied formula.",
                   "Enter a tax rate in F1 and use a fixed reference to compute tax for each expense."),
            lesson("Sort and filter safely",
                   "Sort the full table so values from the same record stay together. A filter hides rows that do not match its conditions. "
                   "Check the active filters before interpreting the visible records.",
                   "Sort the expenses by amount, then filter to one category. Confirm the dates still match their original amounts."),
            lesson("Summarize with functions",
                   "SUM adds numbers, COUNT counts numeric cells, and AVERAGE divides the total by the numeric count. "
                   "SUMIF totals values that match a condition, such as one expense category.",
                   "Calculate the total for one category and reconcile it against the matching rows by hand."),
            lesson("Find common data problems",
                   "Empty fields, inconsistent labels, and numbers stored as text can distort a summary. Standardize category names, "
                   "check the data types, and keep track of any records you correct.",
                   "Enter 'Travel' and 'travel ' in a practice copy, then standardize them and recalculate the category total."),
            lesson("Share a short expense summary",
                   "A useful summary shows the period, the total, and the categories that explain it. Keep raw records on a separate sheet "
                   "so a teammate can trace any number back to its source.",
                   "Build a summary tab with three category totals and verify that they add up to the raw total."),
        ],
    },
    {
        "id": "f6b0fa70-323e-4d5b-bcfb-6f4e78511d0f",
        "title": "Data Visualization Basics",
        "description": "Turn a small dataset into clear comparisons, trends, and charts that make a useful point.",
        "category": "Data",
        "level": "Beginner",
        "lessons": [
            lesson("Start with a question",
                   "A chart should help a reader answer a question. Write it down before selecting a chart type. "
                   "Include the measure, the comparison, and the period where relevant.",
                   "Turn 'Make an enrollment dashboard' into one question you can answer with a weekly enrollment count."),
            lesson("Use bars for comparisons",
                   "Bar length shows the size of a value. Start the value axis at zero so the lengths represent the differences fairly. "
                   "Sort categories when the ordering helps the reader spot leaders or outliers.",
                   "Sketch bars for 18, 12, and 8 enrollments. Label the categories, values, and time period."),
            lesson("Use lines for trends",
                   "A line chart shows change over ordered periods. Keep time intervals consistent and mark missing values clearly. "
                   "Compare trends only when the measures and periods are comparable.",
                   "Draw a line for four weekly totals and leave a gap where a fifth week has no data."),
            lesson("Choose honest scales and units",
                   "Give axes meaningful units and distinguish counts from percentages. Compare rates when group sizes differ. "
                   "For example, 20 of 40 completions is 50%, while 15 of 20 is 75%.",
                   "Write chart labels for both examples and explain whether count or completion rate answers your question."),
            lesson("Label the result directly",
                   "A concise title states the main question or finding. Direct labels make a chart easier to scan. "
                   "Use one emphasis color for the relevant series and include text for important comparisons.",
                   "Replace 'Weekly report' with a title that names the measure and the period."),
            lesson("Produce a one-chart brief",
                   "Pair the chart with a sentence about the result and one limitation. Include the data source and period so readers can verify it. "
                   "A brief should make enough sense to read without a presenter.",
                   "Share your chart with a teammate and ask them to explain the main result before you give any context."),
        ],
    },
    {
        "id": "64d1e8d5-e0b9-40db-b529-c2f2245c2034",
        "title": "Project Planning Essentials",
        "description": "Turn a small project into a practical scope, delivery schedule, and review plan.",
        "category": "Business",
        "level": "Beginner",
        "lessons": [
            lesson("Define the outcome",
                   "State who needs the result and what they should be able to do when the work is finished. Add an observable acceptance check. "
                   "For a team guide, that might mean a teammate completes a setup using the guide alone.",
                   "Pick a small project and write one outcome and one acceptance check for it."),
            lesson("Set a scope boundary",
                   "List the deliverables required for the outcome and identify requests that belong in a later phase. "
                   "A clear boundary makes estimates and approvals easier to discuss.",
                   "Write three in-scope deliverables and one item to defer for your project."),
            lesson("Break deliverables into tasks",
                   "Each task should have a visible result and an owner. Estimate focused working time, then identify the handoffs that could add waiting time. "
                   "Break work down until the next action is clear.",
                   "Split one deliverable into three tasks and write a completion check for each one."),
            lesson("Plan dependencies and milestones",
                   "A dependency describes work that must finish before something else can start. A milestone is a result you can review. "
                   "Use both to explain the sequence and find work that can happen in parallel.",
                   "Map three tasks in order and pick a milestone where someone can see a usable result."),
            lesson("Respond to delivery risks",
                   "A risk names a possible event, its effect, and a response. Give each risk an owner who can watch for it. "
                   "A missing reviewer, for example, can delay approval and may be mitigated by booking review time early.",
                   "Write two risks for your plan, each with an early warning and a concrete action."),
            lesson("Run a checkpoint review",
                   "Compare the delivered work with the acceptance checks. Record the decision, any gaps, and who will follow up. "
                   "Use evidence the reviewer can inspect, such as a test result or demo.",
                   "Draft a checkpoint note with the deliverable, evidence, one decision, and a next action."),
        ],
    },
    {
        "id": "e3c343a6-cc1a-4797-9848-d77ab4a58aea",
        "title": "Clear Workplace Communication",
        "description": "Write actionable messages, concise status updates, and meeting notes that help a team make decisions.",
        "category": "Business",
        "level": "Beginner",
        "lessons": [
            lesson("Write for the reader",
                   "Start by identifying who will read the message and what they need to do. Put the key action or outcome in the first sentence. "
                   "Keep background details close to the decision they explain.",
                   "Rewrite a long progress message so a manager can find the decision within the first two lines."),
            lesson("Make a clear request",
                   "A clear request gives the action, the owner, and the due date. Add one sentence about why the timing matters. "
                   "Use a short list if the reader needs to respond to several items.",
                   "Write a request for a draft review by Thursday. Name the two points that need feedback."),
            lesson("Report progress with evidence",
                   "A status update should say what was completed, what is next, and what needs attention. Use a result or a link as evidence. "
                   "Separate changes to the plan from routine progress.",
                   "Write a three-line status update after finishing a first draft and waiting for a review."),
            lesson("Raise a blocker early",
                   "Describe what is blocked, what you already tried, and when a decision is needed. Include the impact so the reader can prioritize it. "
                   "Offer a realistic next action to resolve the issue.",
                   "Draft a blocker note for a missing approval that threatens tomorrow's deadline."),
            lesson("Capture decisions in a meeting",
                   "Meeting notes should capture decisions, action owners, and due dates. Summarize the reasoning when it will help people understand the choice later. "
                   "Share the notes while attendees can still correct them.",
                   "Convert a short meeting summary into one decision and two actions with named owners."),
            lesson("Edit for a useful handover",
                   "A handover message needs enough detail for someone to continue the work. State where materials live, what is ready, "
                   "and what needs follow-up. Confirm links and dates before sending.",
                   "Write a handover for a teammate returning tomorrow and check whether they can identify their first action."),
        ],
    },
]
