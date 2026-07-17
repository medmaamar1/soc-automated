# incidents

Contains components for the Incident Management and Analyst Interface features.

**Components:**
- IncidentCard.tsx: Displays incident details, explanations, recommended actions, and analyst feedback controls (thumbs up/down, comment box).
- IncidentListPage.tsx: Renders a list of IncidentCard components, representing the incident queue for analysts.

Features:
- Analyst can review incident details, explanations, and recommended actions.
- Feedback controls allow analysts to rate and comment on RAG-generated explanations.

Used in src/app/incidents/page.tsx.
