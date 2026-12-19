# AtmoGraph NLP & Data Processing

## Overview
This module processes supply-chain news text and identifies potential disruptions, companies and locations using text preprocessing, rule-based keyword detection and Named Entity Recognition (NER).

## Components

### 1. Text Preprocessing
- Converts text to lowercase.
- Removes URLs.
- Normalizes extra whitespace.
- Removes leading and trailing whitespace.

### 2. Disruption Detection
Identifies disruption categories using keyword matching.

Current categories include:
- Natural Disaster
- Fire
- Labor Disruption
- Supply Shortage
- Factory Shutdown
- Closure
- Transport Delay
- Port Disruption

The system can identify multiple disruption categories in a single text.

### 3. Entity Extraction
Uses spaCy's `en_core_web_sm` English language model to identify:
- Company and organisation names (ORG).
- Geographical locations (GPE).
- Other locations (LOC).

### 4. NLP Pipeline
The pipeline combines preprocessing, disruption detection and entity extraction.

It returns:
- Original news text
- Cleaned news text
- Detected disruption categories
- Extracted company names
- Extracted locations

### 5. Testing
The following test scripts are used:
- `test_disruption.py` – Tests disruption detection.
- `test_entity_extraction.py` – Tests company and location extraction.
- `test_pipeline.py` – Tests the complete NLP pipeline.

## Current Limitations
- Uses keyword-based rules rather than a trained machine learning model for disruption classification.
- May miss disruptions expressed using unfamiliar wording.
- May incorrectly detect disruptions when keywords appear in unrelated contexts.
- spaCy's general-purpose model may not identify every company or location correctly.
- Does not currently connect news mentions to company IDs in the Sectivia dataset.
- Does not currently account for negation or contextual meaning.

## Future Improvements
- Company entity matching with the Sectivia dataset.
- Improved disruption classification.
- Integration with the AtmoGraph graph pipeline.
- Testing with a larger supply-chain news dataset.
