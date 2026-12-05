SkillUp AI Social Media Agent

A Python-based AI agent that transforms one content idea into three brand-aligned social media drafts for LinkedIn, X (Twitter), and Instagram. It can also generate a matching image, validate the content, and save each request in a human approval queue.

Project Overview

The SkillUp AI Social Media Agent helps simplify social media content creation. Instead of writing separate posts for different platforms, users can provide one idea and receive three platform-specific drafts.

The system uses AI to generate content while keeping the SkillUp brand voice consistent. Every generated draft is saved for human review before any publishing decision.

Key Features

- AI Content Generation: Creates LinkedIn, X, and Instagram drafts using Groq.
- Brand Consistency: Uses "brand.json" to maintain SkillUp's identity and tone.
- Content Validation: Checks generated content against predefined rules.
- X Character Limit: Validates that X posts stay under 280 characters.
- AI Image Generation: Optionally generates a matching image using the OpenAI Images API.
- Human Approval System: Saves each request in a CSV approval queue.
- Ten-Idea Evaluation: Tests the agent with ten different content ideas and calculates the pass rate.
- Safe Workflow: Does not automatically publish or schedule posts.

Technologies Used

- Python
- Groq API
- OpenAI Images API (optional)
- CSV
- JSON
- Excel / Google Sheets
- Python Virtual Environment

Project Structure

skillup-ai-social-media-agent/
│
├── outputs/
│   ├── approval_queue.csv
│   ├── evaluation_results.csv
│   └── generated images
│
├── .env
├── .env.example
├── .gitignore
├── approve.py
├── brand.json
├── evaluate.py
├── evaluation.py
├── main.py
├── requirements.txt
└── README.md

Requirements

- Python 3.10 or newer
- Groq API key
- Cloudflare Workers Ai (for image generation)
- Internet connection

Note: API usage may involve separate charges depending on the provider and account credits.

Installation and Setup

1. Clone the Repository

git clone https://github.com/NoorAminaBhutto/skillup-ai-social-media-agent/tree/main

2. Open the Project Folder

cd one-idea-three-posts

3. Create a Virtual Environment

python -m venv .venv

4. Activate the Environment

For Windows PowerShell:

.venv\Scripts\Activate.ps1

5. Install Dependencies

pip install -r requirements.txt

6. Configure API Keys

Copy the example environment file:

Copy-Item .env.example .env

Add the required API keys to ".env" using the variable names expected by the project.

Keep API keys private. Never upload ".env" to GitHub.

How to Generate Social Media Posts

Run the following command:

python main.py --idea "Why students should learn Artificial Intelligence"

The agent generates:

1. LinkedIn post
2. X post
3. Instagram caption

The generated drafts are saved in the approval queue with status "PENDING".

Optional Image Generation

To generate a matching social media image, use:

python main.py --idea "Why students should learn Artificial Intelligence" --image

The generated image is saved in the "outputs" folder.

Human Approval Workflow

Every generated request is stored in:

outputs/approval_queue.csv

The CSV file can be opened using Microsoft Excel or Google Sheets.

A human reviewer can change the status to:

- "APPROVED"
- "REJECTED"

Approval can also be recorded through the command line:

python approve.py REQUEST_ID APPROVED

Or:

python approve.py REQUEST_ID REJECTED

Important: Approval only records a human decision. The project does not automatically publish or schedule social media posts.

Evaluation and Testing

The agent was evaluated using ten different content ideas.

Run the evaluation:

python evaluate.py

Evaluation Results

Metric| Result
Total ideas tested| 10
Passed| 10
Failed| 0
Pass rate| 100%

All ten evaluation tests passed successfully in the recorded test run.

Detailed evaluation results are saved in the "outputs" folder.

Safety and Limitations

- All generated content requires human review.
- Posts are not automatically published.
- API keys are stored in environment variables.
- Content validation uses predefined rules.
- Checklist validation cannot guarantee perfect creative quality.
- Image generation is optional.

Future Improvements

- Improved content quality and brand customization.
- More social media platform support.
- Better content evaluation.
- A simple graphical user interface.
- Optional publishing integration with proper human authorization.

Demo Workflow

The project can be demonstrated through these steps:

1. Show the SkillUp brand configuration.
2. Run the agent with one content idea.
3. Display LinkedIn, X, and Instagram drafts.
4. Generate and display an optional image.
5. Open the approval CSV file.
6. Change a request status to "APPROVED".
7. Run the ten-idea evaluation.
8. Show the final evaluation results.

Author

Noor Amina Bhutto

BS Artificial Intelligence
University of Sindh, Jamshoro

Project: SkillUp AI Social Media Agent

---

Built as a practical AI project to explore content automation, AI integration, content validation, and human-in-the-loop workflows.
