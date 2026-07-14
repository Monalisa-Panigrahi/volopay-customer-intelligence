# Volopay Customer Intelligence Dashboard

A production-quality Streamlit prototype for the Volopay Growth Squad AI Tool-Building Challenge.

The application consolidates fragmented customer information from CRM, support, product usage, and internal notes into one actionable account view. It generates a customer summary, detects risks and opportunities, calculates account health, and recommends the Next Best Action for Sales, Growth, Customer Success, and Partnerships teams.

## Business Problem

Growing teams often store customer context across disconnected systems. Account owners lose time switching between CRM records, support tools, notes, and product analytics. This creates missed follow-ups, weak renewal preparation, slow issue escalation, and missed expansion opportunities.

This prototype solves that by creating a unified customer intelligence dashboard from multiple data sources.

## Features

- Loads customer information from four realistic CSV sources:
  - CRM account data
  - Support tickets
  - Product usage
  - Internal team notes and follow-ups
- Merges source data into one unified customer profile.
- Calculates a 0-100 health score.
- Detects risk signals such as declining usage, unresolved support issues, overdue follow-ups, and upcoming renewals.
- Detects opportunity signals such as high utilization, strong feature adoption, expansion intent, and large spend under management.
- Recommends the Next Best Action.
- Generates an AI-style summary using rule-based logic by default.
- Optionally uses OpenAI when `OPENAI_API_KEY` is configured.
- Provides KPI cards, customer selector, interactive Plotly charts, profile drill-downs, and expandable raw data tables.

## Architecture

```text
Streamlit UI
   -> Application orchestration
      -> Data loading and validation
      -> Customer profile merge
      -> Intelligence services
         -> Health scoring
         -> Risk detection
         -> Opportunity detection
         -> Next Best Action
         -> Summary generation
      -> Plotly dashboard charts
```

The project intentionally separates UI, data loading, processing, and intelligence logic. This keeps the prototype maintainable and makes it easier to replace CSV files with real integrations later, such as Zoho CRM, Zendesk, Slack, Gmail, or product analytics APIs.

## Folder Structure

```text
.
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── assets/
│   └── screenshot_descriptions.md
├── data/
│   ├── crm_accounts.csv
│   ├── support_tickets.csv
│   ├── product_usage.csv
│   └── team_notes.csv
└── src/
    ├── config/
    │   └── settings.py
    ├── data/
    │   ├── loaders.py
    │   └── validators.py
    ├── processing/
    │   ├── merger.py
    │   └── transformers.py
    ├── intelligence/
    │   ├── summarizer.py
    │   ├── risk_detector.py
    │   ├── opportunity_detector.py
    │   └── next_best_action.py
    └── ui/
        ├── components.py
        └── charts.py
```

## Setup

Create and activate a virtual environment if desired, then install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

## Environment Variables

The app works without any environment variables because it includes a deterministic rule-based summary generator.

To enable OpenAI-generated summaries, create a `.env` file based on `.env.example`:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

For Streamlit Community Cloud, add these values under:

```text
App settings -> Secrets
```

## Data Sources

The dummy data is stored in `data/` and uses consistent `customer_id` values across all files.

- `crm_accounts.csv`: company profile, region, ARR, owner, renewal date, lifecycle stage.
- `support_tickets.csv`: support issue type, priority, status, sentiment, and days open.
- `product_usage.csv`: active users, licensed users, logins, adoption score, spend under management, usage trend.
- `team_notes.csv`: internal notes, follow-up dates, source team, and customer intent.

## Scoring and Decision Logic

### Health Score

The health score starts from a baseline and adjusts based on:

- Seat utilization
- Feature adoption
- Usage trend
- Open support tickets
- High-priority tickets
- Negative support sentiment
- Overdue follow-ups
- Near-term renewals

This approach is chosen because it is transparent, explainable, and suitable for a business assessment. It can later be replaced or augmented with a trained model once real historical outcomes are available.

### Risk Detection

The app flags risks when it sees signals such as:

- Multiple open support tickets
- Critical or high-priority issues
- Negative support sentiment
- Declining usage
- Low utilization
- Overdue follow-ups
- Renewal within 60 days

### Opportunity Detection

The app highlights opportunities such as:

- High seat utilization
- Strong feature adoption
- Growing usage
- Large spend under management
- Expansion, partnership, or integration intent
- Low support burden

### Next Best Action

The Next Best Action engine prioritizes urgent customer needs first:

1. Resolve escalated or negative support issues.
2. Complete overdue follow-ups.
3. Recover low-health accounts.
4. Act on expansion or partnership intent.
5. Trigger value review for high-usage accounts.
6. Maintain proactive account management.

## Deployment on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Go to [Streamlit Community Cloud](https://streamlit.io/cloud).
3. Select the repository.
4. Set the main file path to:

```text
app.py
```

5. Add optional secrets if using OpenAI:

```toml
OPENAI_API_KEY = "your_api_key_here"
OPENAI_MODEL = "gpt-4o-mini"
```

6. Deploy the app.

The app is designed to run with the included CSV files, so no external database or paid API is required for review.

## Sample Input and Output

Sample input:

- CRM record for `Aster Foods`
- Product usage row showing active users, licensed users, monthly logins, adoption score, and usage trend
- Support ticket history
- Internal notes with intent and follow-up date

Sample output:

- Unified customer profile
- Health score and label
- AI-style summary
- Risk indicators
- Opportunity indicators
- Recommended Next Best Action
- Source-level raw data tables

## Future Improvements

With additional development time, the most valuable improvement would be real system integrations:

- Zoho CRM API for account and opportunity data
- Zendesk or Freshdesk API for support history
- Slack or Gmail ingestion for conversation context
- Product analytics warehouse connection
- Authentication and role-based access
- Historical trend tracking
- Feedback loop to measure whether recommended actions improved retention or expansion

## Production Notes

- All data loading functions validate required columns.
- The app handles missing files and schema errors with user-friendly messages.
- Business logic is modular and testable outside Streamlit.
- OpenAI integration is optional and safely falls back to rule-based summaries.
- The code uses type hints and clean module boundaries.
