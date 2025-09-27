# TODO List for Enhancing AI Data Agent

## Backend Enhancements
- [ ] Update schemas.py: Add 'answer' field to QueryResponse for natural language summary
- [ ] Enhance excel_processor.py: Improve data cleaning (dates, mixed types, duplicates), better type inference
- [ ] Update ai_agent.py: Integrate OpenAI for SQL generation, use Plotly for charts, add answer generation
- [ ] Update main.py: Add /preview endpoint for table summaries

## Frontend Enhancements
- [ ] Create DataPreview.js component to display table previews
- [ ] Update App.js: Add preview state and component after upload
- [ ] Update Chat.js: Display answer text in messages

## Testing and Followup
- [ ] Test with sample Excel file
- [ ] Ensure .env for OpenAI API key
- [ ] Run backend and frontend, verify functionality
