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
]
